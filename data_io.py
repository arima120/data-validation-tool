import json
import pandas as pd

def load(file):
    if file.size > 5_000_000:
        raise ValueError("Maximum file size: 5 MB")
    ext = file.name.lower().rsplit(".", 1)[-1]
    if ext == "csv":
        df = pd.read_csv(file, dtype=str, keep_default_na=False).replace("", pd.NA)
    elif ext == "xlsx":
        df = pd.read_excel(file, dtype=str, keep_default_na=False).replace("", pd.NA)
    else:
        raw = json.load(file)
        if not isinstance(raw, list) or not all(isinstance(x, dict) for x in raw):
            raise ValueError("JSON must contain an array of objects")
        df = pd.DataFrame(raw).astype("string").replace("", pd.NA)
    if len(df) > 20000 or len(df.columns) > 100:
        raise ValueError("Limit: 20,000 rows and 100 columns")
    return df.astype("string")

def safe_excel(df):
    result = df.copy()
    result.columns = [
        "'" + column if isinstance(column, str) and column.lstrip().startswith(("=", "+", "-", "@")) else column
        for column in result.columns
    ]
    return result.map(
        lambda value: "'" + value
        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@"))
        else value
    )

