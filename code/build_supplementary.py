# -*- coding: utf-8 -*-
"""Build Supplementary Tables S1-S3 from the original GBD 2023 CSV extracts.

S1 - SDI levels and changes, 1990 and 2023.
S2 - Age-specific CKD mortality rates (per 100,000) by age group, 1990 vs 2023.
S3 - Age-specific CKD prevalence rates (per 100,000) by age group, 1990 vs 2023.
"""
import csv, os
from collections import defaultdict

ROOT = r"D:/学习/亚洲5国CKD"
HERE = os.path.dirname(os.path.abspath(__file__))
AGE_FILES = [
    os.path.join(ROOT, "主数据-年龄分组", "中国及台湾CKD-年龄组-cause.csv"),
    os.path.join(ROOT, "主数据-年龄分组", "印度和乌兹别克斯坦CKD年龄分组cause.csv"),
    os.path.join(ROOT, "主数据-年龄分组", "日本和印度尼西亚CKD年龄组cause.csv"),
]
LOCS = ["Japan", "China", "Indonesia", "Uzbekistan", "India"]
SDI = {"Japan": (0.796, 0.876), "China": (0.465, 0.728),
       "Indonesia": (0.460, 0.666), "Uzbekistan": (0.509, 0.632),
       "India": (0.342, 0.607)}
AGES = ["20-24 years","25-29 years","30-34 years","35-39 years","40-44 years",
        "45-49 years","50-54 years","55-59 years","60-64 years","65-69 years",
        "70-74 years","75-79 years","80-84 years","85-89 years","90-94 years","95+ years"]

def fnum(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def extract(measure):
    out = defaultdict(dict)
    for fp in AGE_FILES:
        with open(fp, encoding="utf-8-sig", errors="replace") as fh:
            for row in csv.DictReader(fh):
                if row["location_name"] not in LOCS: continue
                if row["cause_name"] != "Chronic kidney disease": continue
                if row["sex_name"] != "Both": continue
                if measure == "Deaths":
                    if row["measure_name"] != "Deaths": continue
                else:
                    if not row["measure_name"].startswith("Prevalence"): continue
                if row["metric_name"] != "Rate": continue
                v = fnum(row["val"])
                if v is None: continue
                out[(row["location_name"], int(row["year"]))][row["age_name"]] = v
    return out

def fmt(v):
    if v is None: return "n/a"
    return f"{v:,.2f}"

# S1
S1 = [["Location", "SDI 1990", "SDI 2023", "Change"]]
for loc, (a, b) in SDI.items():
    S1.append([loc, f"{a:.3f}", f"{b:.3f}", f"+{b-a:.3f}"])

# S2, S3
def age_table(measure):
    d = extract(measure)
    rows = [["Age group"] + [f"{l} 1990" for l in LOCS] + [f"{l} 2023" for l in LOCS]]
    for age in AGES:
        row = [age]
        for yr in (1990, 2023):
            for loc in LOCS:
                row.append(fmt(d.get((loc, yr), {}).get(age)))
        rows.append(row)
    return rows

S2 = age_table("Deaths")
S3 = age_table("Prevalence")

CAPS = {
 "S1": "Table S1. Sociodemographic Index (SDI) by country, 1990 and 2023.",
 "S2": "Table S2. Age-specific CKD mortality rates (per 100,000, both sexes) by age group, 1990 and 2023, from GBD 2023.",
 "S3": "Table S3. Age-specific CKD prevalence rates (per 100,000, both sexes) by age group, 1990 and 2023, from GBD 2023.",
}
TABLES = {"S1": S1, "S2": S2, "S3": S3}

# HTML
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
parts = ["""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Supplementary Tables</title>
<style>body{font-family:'Times New Roman',Times,serif;font-size:11pt;line-height:1.5;max-width:1200px;margin:30px auto;padding:0 20px;color:#111}
h1{font-size:15pt;text-align:center}p.cap{font-size:10.5pt;font-weight:bold;margin:14px 0 4px}
table{border-collapse:collapse;width:100%;margin-bottom:16px;font-size:8.5pt}
th,td{border:1px solid #999;padding:3px 5px;text-align:right}th{background:#eef1f5}td:first-child,th:first-child{text-align:left}</style></head><body>
<h1>Supplementary Tables</h1><p>From metabolic risk relay to prolonged morbidity: a dual transition in chronic kidney disease burden across five Asian countries, 1990-2023</p>"""]
for key in ["S1", "S2", "S3"]:
    parts.append(f'<p class="cap">{esc(CAPS[key])}</p>')
    rows = TABLES[key]
    parts.append("<table>" + "".join(
        "<tr>" + "".join(f'<{"th" if i==0 else "td"}>{esc(c)}</{"th" if i==0 else "td"}>' for c in row) + "</tr>"
        for i, row in enumerate(rows)) + "</table>")
parts.append("</body></html>")
open(os.path.join(HERE, "supplementary_tables.html"), "w", encoding="utf-8").write("\n".join(parts))

# DOCX
try:
    from docx import Document
    from docx.shared import Pt
    from docx.oxml.ns import qn
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(9)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    doc.add_heading("Supplementary Tables", level=1)
    for key in ["S1", "S2", "S3"]:
        p = doc.add_paragraph(); r = p.add_run(CAPS[key]); r.bold = True; r.font.size = Pt(9.5)
        rows = TABLES[key]
        t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
        for i, row in enumerate(rows):
            for j, cell in enumerate(row):
                t.cell(i, j).text = str(cell)
                for pr in t.cell(i, j).paragraphs:
                    for rr in pr.runs:
                        rr.font.size = Pt(7.5); rr.bold = (i == 0)
    out = os.path.join(HERE, "supplementary_tables.docx")
    doc.save(out)
    print("saved", out)
except Exception as e:
    print("DOCX skipped:", e)

for key in ["S1", "S2", "S3"]:
    print(key, len(TABLES[key]), "rows x", len(TABLES[key][0]), "cols")
