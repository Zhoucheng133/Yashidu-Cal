import unittest
from io import BytesIO

from fastapi import HTTPException
from openpyxl import load_workbook

from app import DEFAULTS, POINTS, Record, export, preview


class ReportTest(unittest.TestCase):
    def record(self, count=6, **changes):
        return Record(count=count, cells={**DEFAULTS, **changes})

    def test_sample(self):
        values = preview(self.record())["values"]
        for row, expected in {
            21: [3600, 4000, 3635, 4115, 3765, 3670],
            24: [2.05, 2.06, 2.03, 2.05, 2.04, 2.03],
            25: [22.6, 22.3, 22.4, 21.8, 21.7, 21.3],
            26: [1.67, 1.68, 1.66, 1.68, 1.68, 1.67],
            29: [94.9, 95.5, 94.3, 95.5, 95.5, 94.9],
        }.items():
            self.assertEqual([float(values[f"{col}{row}"]) for col in POINTS], expected)

    def test_original_summary(self):
        record = Record(sample=True, count=6, cells=DEFAULTS)
        values = preview(record)["values"]
        self.assertEqual((values["A39"], values["C39"]), (2, 2))
        self.assertEqual(values["C40"], "属93区，实测2点压实度均大于93%。")
        record.cells["F18"] = 4500
        self.assertEqual(preview(record)["values"]["A39"], 6)

    def test_rounding(self):
        values = preview(self.record(F17=9005, F18=4512.5, F19=887, F23=5133))["values"]
        self.assertEqual([values["F"+r] for r in ("17", "18", "19", "23")],
                         [9010, 4515, 885, 5135])
        for weight, mean in [(120.1, 20), (120.3, 20.2)]:
            values = preview(self.record(F31=120, F32=100, F33=0,
                                         G31=weight, G32=100, G33=0))["values"]
            self.assertEqual(float(values["F37"]), mean)

    def test_invalid(self):
        for changes in ({"F18": 8999}, {"G32": 27.19}, {"F28": 0}, {"G31": ""}):
            with self.assertRaises(HTTPException):
                export(self.record(**changes))

    def test_override(self):
        result = preview(self.record(2, F29=90))
        self.assertTrue(result["warnings"])
        self.assertEqual(result["values"]["F39"], 50)

    def test_file(self):
        data = export(self.record(2, C2="=1+1", C13=95)).body
        sheet = load_workbook(BytesIO(data))["打印"]
        self.assertFalse(any(cell.fill.patternType for row in sheet for cell in row))
        self.assertEqual(sheet["C2"].data_type, "s")
        self.assertEqual(sheet["F29"].value, "=ROUND(F26/F28*100,1)")
        self.assertFalse(sheet["J29"].value)
        self.assertTrue(sheet.sheet_properties.pageSetUpPr.fitToPage)
        # OOXML defaults both dimensions to one page when omitted.
        self.assertIn(sheet.page_setup.fitToHeight, (None, 1))
        self.assertIn(sheet.page_setup.fitToWidth, (None, 1))
        cached = load_workbook(BytesIO(data), data_only=True)["打印"]
        self.assertEqual(cached["F29"].value, 94.9)
        self.assertEqual(cached["F39"].value, 50)
        self.assertEqual(cached["A39"].value, 2)
