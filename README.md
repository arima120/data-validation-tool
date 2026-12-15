# Data Validation Tool 2.0

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit)](https://arima120-data-validation-demo.streamlit.app/)

Educational data quality and reconciliation prototype using Python, pandas, Streamlit and SQLite. Use synthetic data only.

## Features
- CSV, XLSX and JSON dataset comparison with selectable composite keys.
- Missing, unexpected, changed and matching records.
- Duplicate and null key detection.
- Column presence and numeric parseability diagnostics.
- Dataset previews, charts and Excel report export.
- Original SQLite command-line demonstration.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
python validator.py
python -m unittest -v
```

## Application preview
### Reconciliation
![Reconciliation](data-reconciliation.png)

### Data quality
![Quality](data-quality.png)

### Dataset preview
![Preview](data-preview.png)

## Limitations
In-memory comparison, maximum 5 MB per file, 20,000 rows and 100 columns. Values are normalized to text; numeric parseability is not strict type validation. Only shared non-key columns are compared. The web interface does not connect directly to databases. The original unit tests cover the SQLite comparison, not all new dashboard features. No employer data or code is used.

AI-assisted learning project. Part of the [portfolio toolkit](https://github.com/arima120).
