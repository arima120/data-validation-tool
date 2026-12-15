import unittest
from validator import compare, demo

class TestValidation(unittest.TestCase):
    def test_demo(self):
        self.assertEqual(demo(), {"missing":[3], "unexpected":[4], "changed":[2]})

    def test_equal(self):
        self.assertEqual(compare({1:("A",100)}, {1:("A",100)}), {"missing":[], "unexpected":[], "changed":[]})
