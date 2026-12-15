import csv
import io
import json
import streamlit as st
from validator import compare

st.set_page_config(page_title="Data Validation Tool", page_icon="📊")
st.title("Data Validation Tool")
st.caption("Compare records by ID · Synthetic data quality demo")

def load_csv(file):
    rows = csv.DictReader(io.StringIO(file.getvalue().decode("utf-8-sig")))
    result = {}
    for row in rows:
        key = int(row["id"])
        if key in result:
            raise ValueError(f"Duplicate ID: {key}")
        result[key] = (row["name"], int(row["amount_cents"]))
    return result

left, right = st.columns(2)
source_file = left.file_uploader("Source CSV", type=["csv"])
target_file = right.file_uploader("Target CSV", type=["csv"])
st.caption("CSV columns: id, name, amount_cents. Use synthetic data only.")
try:
    if bool(source_file) != bool(target_file):
        st.info("Upload both files or remove both to use the demo.")
        st.stop()
    source = load_csv(source_file) if source_file else {1:("Alpha",100),2:("Beta",200),3:("Gamma",300)}
    target = load_csv(target_file) if target_file else {1:("Alpha",100),2:("Beta",250),4:("Delta",400)}
    left.dataframe([{"id":k,"name":v[0],"amount_cents":v[1]} for k,v in source.items()])
    right.dataframe([{"id":k,"name":v[0],"amount_cents":v[1]} for k,v in target.items()])
    report = compare(source, target)
    for column, (key, values) in zip(st.columns(3), report.items()):
        column.metric(key.title(), len(values))
    st.json(report)
    st.download_button("Export report", json.dumps(report, indent=2), "report.json", "application/json")
except (ValueError, KeyError, UnicodeError) as exc:
    st.error(f"Invalid CSV: {exc}")
