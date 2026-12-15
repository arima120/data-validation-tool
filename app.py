import io
import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Data Validation Tool 2.0", layout="wide")
st.markdown("**Portfolio Toolkit** · [SOC Toolkit](https://cyber-incident-management-api-rbkq.onrender.com/) · [GitHub](https://github.com/arima120)")
st.title("Data Quality & Reconciliation")
st.caption("Data Validation Tool 2.0 · Dataset comparison")
st.warning("Educational prototype. Upload synthetic data only.")

from data_io import load, safe_excel

a,b = st.columns(2)
sf=a.file_uploader("Source dataset",type=["csv","xlsx","json"])
tf=b.file_uploader("Target dataset",type=["csv","xlsx","json"])
try:
    if bool(sf)!=bool(tf):
        st.info("Upload both datasets or remove both for the demo.")
        st.stop()
    source=load(sf) if sf else pd.DataFrame({"id":["1","2","3","5"],"region":["EU"]*4,"name":["Alpha","Beta","Gamma",None],"amount_cents":["100","200","300","500"]}).astype("string")
    target=load(tf) if tf else pd.DataFrame({"id":["1","2","4","5"],"region":["EU"]*4,"name":["Alpha","Beta","Delta",None],"amount_cents":["100","250","400","500"]}).astype("string")
except Exception as exc:
    st.error("Unable to read datasets: "+str(exc))
    st.stop()
common=[c for c in source.columns if c in target.columns]
keys=st.multiselect("Reconciliation keys",common,default=["id"] if "id" in common else common[:1])
overview,quality,details,rules=st.tabs(["Reconciliation","Data quality","Dataset preview","Validation rules"])
with details:
    x,y=st.columns(2)
    x.dataframe(source);y.dataframe(target)
with quality:
    rows=[]
    for label,df in [("Source",source),("Target",target)]:
        for c in df.columns:
            nonnull=df[c].dropna()
            numeric=int(pd.to_numeric(nonnull,errors="coerce").notna().sum())
            rows.append({"dataset":label,"column":c,"nulls":int(df[c].isna().sum()),"numeric_parseable":numeric,"non_null":len(nonnull)})
    profile=pd.DataFrame(rows)
    st.dataframe(profile,hide_index=True)
    st.write("Source-only columns:", sorted(set(source.columns)-set(target.columns)))
    st.write("Target-only columns:", sorted(set(target.columns)-set(source.columns)))
    st.caption("Values are normalized to text; numeric parseability is a diagnostic, not schema enforcement.")
with rules:
    st.subheader("Configure a data quality rule")
    dataset=st.radio("Dataset",["Source","Target"],horizontal=True)
    df=source if dataset=="Source" else target
    if len(df.columns)==0:
        st.info("No columns available.")
    else:
        column=st.selectbox("Column",list(df.columns))
        rule=st.selectbox("Rule",["Required value","Unique value","Numeric value","Numeric range","Allowed values"])
        values=df[column]
        missing=values.isna() | values.fillna("").str.strip().eq("")
        numeric=pd.to_numeric(values,errors="coerce")
        if rule=="Required value":
            failed=missing
        elif rule=="Unique value":
            failed=values.duplicated(keep=False) & ~missing
        elif rule=="Numeric value":
            failed=numeric.isna() & ~missing
        elif rule=="Numeric range":
            lo=st.number_input("Minimum",value=0.0)
            hi=st.number_input("Maximum",value=1000.0)
            failed=(numeric.isna() | ~numeric.between(lo,hi)) & ~missing
        else:
            allowed=st.text_input("Allowed values (comma separated)",value="EU,US")
            failed=~values.isin([v.strip() for v in allowed.split(",")]) & ~missing
        if rule=="Numeric range" and lo>hi:
            st.error("Minimum must not exceed maximum.")
        else:
            failed=failed.fillna(False)
            checked=len(df) if rule=="Required value" else int((~missing).sum())
            failures=int(failed.sum())
            for col,(label,n) in zip(st.columns(3),[("Checked",checked),("Passed",checked-failures),("Failed",failures)]):
                col.metric(label,n)
            st.caption("Blank values are skipped except for Required value. Duplicate counts include all repeated rows.")
            violations=df.loc[failed]
            st.dataframe(violations,hide_index=True)
            buffer=io.BytesIO()
            with pd.ExcelWriter(buffer,engine="openpyxl") as writer:
                safe_excel(violations).to_excel(writer,sheet_name="Violations",index=False)
            st.download_button("Download violations",buffer.getvalue(),"validation-violations.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
if not keys:
    st.info("Select at least one shared key.")
    st.stop()
with overview:
    invalid=False
    for label,df in [("Source",source),("Target",target)]:
        dup=df.duplicated(keys,keep=False)
        null=df[keys].isna().any(axis=1)
        st.write(f"{label}: {int(dup.sum())} duplicate-key rows · {int(null.sum())} null-key rows")
        if dup.any() or null.any():
            st.dataframe(df[dup|null])
            invalid=True
    if invalid:
        st.error("Resolve duplicate or null keys before reconciliation.")
        st.stop()
    cols=[c for c in common if c not in keys]
    merged=source[keys+cols].merge(target[keys+cols],on=keys,how="outer",suffixes=("_source","_target"),indicator=True,validate="one_to_one")
    # Compare paired values with explicit null equality.
    changed=pd.Series(False,index=merged.index)
    for c in cols:
        l,r=merged[c+"_source"],merged[c+"_target"]
        changed |= ~(l.eq(r).fillna(False)|(l.isna()&r.isna()))
    merged["result"]=merged["_merge"].map({"left_only":"missing","right_only":"unexpected","both":"matched"}).astype(str)
    merged.loc[(merged["_merge"]=="both")&changed,"result"]="changed"
    counts=merged["result"].value_counts().reindex(["matched","missing","unexpected","changed"],fill_value=0)
    for col,(label,n) in zip(st.columns(4),counts.items()):
        col.metric(label.title(),int(n))
    st.bar_chart(counts)
    st.caption("Only shared non-key columns are compared; schema differences are reported separately.")
    st.dataframe(merged.drop(columns="_merge"),hide_index=True)
    out=io.BytesIO()
    with pd.ExcelWriter(out,engine="openpyxl") as writer:
        safe_excel(merged.drop(columns="_merge")).to_excel(writer,sheet_name="Reconciliation",index=False)
        safe_excel(profile).to_excel(writer,sheet_name="Quality",index=False)
        counts.to_frame("count").to_excel(writer,sheet_name="Summary")
    st.download_button("Export Excel report",out.getvalue(),"data-quality-report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
