# Data Validation Tool

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://arima120-data-validation-demo.streamlit.app/)

Try the interactive application in your browser. Use synthetic data only.

![Python](https://img.shields.io/badge/Python-3.11-blue) ![SQL](https://img.shields.io/badge/Database-SQLite-lightblue)

A data quality prototype for comparing records between two SQL databases by primary key. Detects missing, unexpected and changed records.

## Run
```bash
python validator.py
python -m unittest -v
```

The demo creates two in-memory SQLite databases with synthetic records. Expected output: missing ID 3, unexpected ID 4 and changed ID 2. Amounts use integer cents to avoid floating-point rounding issues.

## Limitations
Fixed schema and in-memory comparison; PostgreSQL integration and large-scale streaming are future extensions. No employer data or code is used.

AI-assisted learning project.

## Interactive web demo

```bash
python -m pip install -r requirements-ui.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. The interface runs locally; it is not a hosted service.

## Application preview

![Screenshot of data validation tool](data-validation-tool.png)
