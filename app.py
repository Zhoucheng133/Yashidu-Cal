import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path

import xlsxwriter
from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
TEMPLATE = json.loads((ROOT / "template.json").read_text())
POINTS = "FHJLNP"
TEXT = set("C2 L2 P2 C4 K4 C5 K5 C6 K6 C7 K7 C9 K9 C10 K10 D13 F13 M13".split())
NUMBERS = {"D12", "I12", "P12", "C13"}
for col in POINTS:
    TEXT.update(f"{col}{r}" for r in (14, 15, 27))
    NUMBERS.update(f"{col}{r}" for r in (16, 17, 18, 19, 23, 28, 29))
NUMBERS.update(f"{col}{r}" for col in "FGHIJKLMNOPQ" for r in range(30, 34))
DEFAULTS = {key: val for row in TEMPLATE["rows"] for key, _, _, val in row
            if key in TEXT | NUMBERS and not key.endswith("29")}
DEFAULTS.update(D12=5, C13=93)
app = FastAPI(title="灌砂法压实度试验")


class Record(BaseModel):
    sample: bool = False
    count: int = Field(ge=1, le=6)
    cells: dict[str, str | float | None] = Field(max_length=160)


def rounded(value, digits=0):
    return value.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def calculate(record):
    values = {k: v for row in TEMPLATE["rows"] for k, _, _, v in row if k[0] < "F" or not 14 <= int(k[1:]) <= 37}
    formulas, warnings = {}, []
    for key in TEXT | NUMBERS:
        if int(key[1:]) >= 14 and ord(key[0]) >= ord("F") + record.count * 2:
            continue
        raw = record.cells.get(key)
        if key in TEXT:
            value = str(raw or "").strip()
            if len(value) > 60 or any(ord(ch) < 32 for ch in value):
                raise ValueError(f"{key} 文本过长或含特殊字符")
            values[key] = value
            continue
        if key.endswith("29") and raw in (None, ""):
            continue
        try:
            number = Decimal(str(raw))
            if not number.is_finite() or not 0 <= number <= 999999 or number.as_tuple().exponent < -12:
                raise InvalidOperation
        except InvalidOperation:
            raise ValueError(f"{key} 请填写有效的非负数") from None
        row = int(key[1:])
        if row in (18, 19, 23):
            number = rounded(number / 5) * 5
        elif row == 17:
            number = rounded(number / 10) * 10
        else:
            number = rounded(number, 0 if row == 30 else 1 if row == 29 else 2)
        if key in ("C13", "D12") and number > 100:
            raise ValueError(f"{key} 百分比不能超过 100")
        if not number and (key in ("I12", "C13") or row in (16, 17, 23, 28)):
            raise ValueError(f"{key} 必须大于零")
        values[key] = number

    def result(key, formula, value):
        formulas[key] = "=" + formula
        values[key] = value

    passed = 0
    for index, c in enumerate(POINTS[:record.count], 1):
        d = chr(ord(c) + 1)
        for x in (c, d):
            water = values[x+"31"] - values[x+"32"]
            dry = values[x+"32"] - values[x+"33"]
            if water < 0 or dry <= 0:
                raise ValueError(f"测点 {index} 的 {x} 列应满足 盒+湿料重 ≥ 盒+干料重 > 盒重")
            result(x+"34", f"ROUND({x}31-{x}32,2)", water)
            result(x+"35", f"ROUND({x}32-{x}33,2)", dry)
            result(x+"36", f"ROUND({x}34/{x}35*100,1)", rounded(water / dry * 100, 1))
        mean = (values[c+"36"] + values[d+"36"]) / 2
        # The two readings have one decimal each, so ties are exact multiples of 0.05.
        total = f"ROUND(SUM({c}36:{d}36)*10,0)"
        result(c+"37", f"IF(MOD({total},4)=1,({total}-1)/20,ROUND({total}/20,1))",
               mean.quantize(Decimal(".1"), rounding=ROUND_HALF_EVEN))
        sand = values[c+"17"] - values[c+"18"] - values[c+"19"]
        if sand <= 0:
            raise ValueError(f"测点 {index} 填满试洞所需砂质量必须大于零")
        result(c+"21", f"{c}17-{c}18-{c}19", sand)
        wet = rounded(values[c+"23"] / sand * values[c+"16"], 2)
        result(c+"24", f"ROUND({c}23/{c}21*{c}16,2)", wet)
        result(c+"25", c+"37", values[c+"37"])
        dry = rounded(wet / (1 + values[c+"25"]/100), 2)
        result(c+"26", f"ROUND({c}24/(1+0.01*{c}25),2)", dry)
        k = rounded(dry / values[c+"28"] * 100, 1)
        if c+"29" in values:
            if k != values[c+"29"]:
                warnings.append(f"测点 {index} 按手填压实度统计，公式值为 {k}%")
        else:
            result(c+"29", f"ROUND({c}26/{c}28*100,1)", k)
        passed += values[c+"29"] >= values["C13"]
    # The original sheet has six data columns but a manually entered two-point summary.
    if record.sample and record.count == len(POINTS) and record.cells == DEFAULTS:
        for row in TEMPLATE["rows"][38:40]:
            for key, _, _, value in row:
                values[key] = value
        return values, formulas, warnings

    result("A39", "COUNT(F29:Q29)", record.count)
    result("C39", 'COUNTIF(F29:Q29,">="&ROUND(C13*100,2))', passed)
    result("F39", "ROUND(C39/A39*100,1)", rounded(Decimal(passed)*100/record.count, 1))
    result("C40", '="压实度标准 "&ROUND(C13*100,2)&"%，实测 "&A39&" 点，合格 "&C39&" 点。"',
           f'压实度标准 {float(values["C13"]):g}%，实测 {record.count} 点，合格 {passed} 点。')
    return values, formulas, warnings


def checked(record):
    try:
        return calculate(record)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.get("/api/template")
def template():
    return {**TEMPLATE, "cells": DEFAULTS}


@app.post("/api/preview")
def preview(record: Record):
    values, _, warnings = checked(record)
    return {"values": values, "warnings": warnings}


@app.post("/api/export")
def export(record: Record):
    values, formulas, _ = checked(record)
    stream = BytesIO()
    with xlsxwriter.Workbook(stream, {"in_memory": True, "strings_to_formulas": False,
                                      "strings_to_urls": False}) as book:
        sheet = book.add_worksheet("打印")
        sheet.set_paper(9)
        sheet.set_portrait()
        sheet.fit_to_pages(1, 1)
        sheet.center_horizontally()
        sheet.set_margins(.3, .3, .35, .35)
        sheet.print_area("A1:Q40")
        sheet.hide_gridlines(2)
        sheet.set_tab_color("#16866a")
        for i, width in enumerate(TEMPLATE["widths"]):
            sheet.set_column(i, i, width * 1.24)
        formats = {}
        for r, row in enumerate(TEMPLATE["rows"], 1):
            sheet.set_row(r-1, TEMPLATE["heights"][r-1])
            for key, width, height, _ in row:
                col = ord(key[0])-65
                value = values.get(key, "")
                style = dict(font_name="宋体", font_size=20 if r == 1 else 10,
                             bold=r == 1, align="right" if r == 3 else "left" if r == 2 or key == "C40" else "center",
                             valign="vcenter", border=int(r not in (1, 2, 3, 8, 11)),
                             text_wrap=key in ("A19", "A21", "A30", "E24", "E26"),
                             shrink=True)
                if key in ("D12", "C13"):
                    value /= 100
                    style["num_format"] = '0.##%' if value*100 % 1 else '0%'
                elif col >= 5 and r in (16, 24, 26, 28, 31, 32, 33, 34, 35):
                    style["num_format"] = "0.00"
                elif col >= 5 and r in (25, 29, 36, 37, 39):
                    style["num_format"] = "0.0"
                signature = tuple(style.items())
                if signature not in formats:
                    formats[signature] = book.add_format(style)
                fmt = formats[signature]
                if width * height > 1:
                    sheet.merge_range(r-1, col, r+height-2, col+width-1, "", fmt)
                if key in formulas:
                    sheet.write_formula(key, formulas[key], fmt, float(value) if isinstance(value, Decimal) else value)
                elif isinstance(value, str):
                    sheet.write_string(key, value, fmt)
                else:
                    sheet.write(key, value, fmt)
    return Response(stream.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": 'attachment; filename="compaction.xlsx"'})


app.mount("/", StaticFiles(directory=ROOT / "web/dist", html=True, check_dir=False))
