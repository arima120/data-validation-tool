import unittest
from streamlit.testing.v1 import AppTest

class DashboardTests(unittest.TestCase):
    def reconciliation_metrics(self, app):
        metrics = {m.label: m.value for m in app.metric}
        return {key: metrics[key] for key in ("Matched", "Missing", "Unexpected", "Changed") if key in metrics}

    def test_demo(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(self.reconciliation_metrics(app),
                         {"Matched":"2","Missing":"1","Unexpected":"1","Changed":"1"})

    def test_composite_key(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        app.multiselect[0].set_value(["id","region"]).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(self.reconciliation_metrics(app),
                         {"Matched":"2","Missing":"1","Unexpected":"1","Changed":"1"})

    def test_no_key(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        app.multiselect[0].set_value([]).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(self.reconciliation_metrics(app), {})
