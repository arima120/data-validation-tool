import io
import unittest
import pandas as pd
from openpyxl import load_workbook
from data_io import load, safe_excel

class Upload(io.BytesIO):
    def __init__(self, name, data):
        super().__init__(data)
        self.name = name
        self.size = len(data)

class DataIOTests(unittest.TestCase):
    def test_csv(self):
        df = load(Upload("demo.csv", b"id,name\n001,\n002,Beta\n"))
        self.assertEqual(df.id.tolist(), ["001", "002"])
        self.assertTrue(pd.isna(df.name.iloc[0]))

    def test_json(self):
        df = load(Upload("demo.json", b'[{"id":"001","name":null}]'))
        self.assertEqual(df.id.iloc[0], "001")
        self.assertTrue(pd.isna(df.name.iloc[0]))

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            load(Upload("demo.json", b'{"id":1}'))

    def test_excel(self):
        buf = io.BytesIO()
        pd.DataFrame({"id":["001"],"name":["Alpha"]}).to_excel(buf,index=False)
        df = load(Upload("demo.xlsx",buf.getvalue()))
        self.assertEqual(df.id.iloc[0],"001")

    def test_size_limit(self):
        f = Upload("demo.csv",b"id\n1")
        f.size = 5000001
        with self.assertRaises(ValueError):
            load(f)


    def test_excel_formula_headers(self):
        df = pd.DataFrame({"=1+1":["safe"], "+SUM(A1)":["safe"]})
        buf = io.BytesIO()
        safe_excel(df).to_excel(buf,index=False,engine="openpyxl")
        buf.seek(0)
        ws = load_workbook(buf).active
        for column in range(1,3):
            self.assertNotEqual(ws.cell(1,column).data_type,"f")
        self.assertEqual(ws.cell(1,1).value,"'=1+1")

    def test_excel_formula_cells(self):
        df = pd.DataFrame({"value":["=1+1","+1","-1","@SUM(A1)","  =1+1","normal"]})
        buf = io.BytesIO()
        safe_excel(df).to_excel(buf,index=False,engine="openpyxl")
        buf.seek(0)
        ws = load_workbook(buf).active
        for row in range(2,8):
            self.assertNotEqual(ws.cell(row,1).data_type,"f")
        self.assertEqual(ws.cell(7,1).value,"normal")
