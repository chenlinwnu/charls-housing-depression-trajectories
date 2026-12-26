# -*- coding: utf-8 -*-
"""Assemble an Excel workbook of the 2026-12-26 LCGA model-selection evidence pack.
Read-only aggregation of the CSV/JSON outputs; no estimation is performed here.
"""
import os
import json
import datetime
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "LCGA模型选择证据包_1226.xlsx")

notes = pd.DataFrame([
    ["项目", "2026-12-26 LCGA 模型选择证据包（自由混合比例，K=1–5；Mplus 8.3 复核）"],
    ["状态", "Mplus 8.3 复核完成；推荐 K=4 作为主模型（待 PI 批准）；K=3 不成立；K=5 不宜采用"],
    ["Mplus", "已安装 Mplus 8.3（D:\\Program Files\\Mplus\\Mplus.exe）；K=1–5 以 TYPE=MIXTURE、ESTIMATOR=MLR、自由比例运行，含 TECH11/TECH14；输出与 Python 逐项一致（ΔLL≤0.0004、π 差≤1e−5、指派全同）"],
    ["正式检验", "2v1、3v2：adjusted LMR 与 BLRT P<0.0001；4v3：adjusted LMR P=0.0083、VLMR P=0.0073、BLRT P<0.0001（B=1,000，有效 979/1,000）；5v4：adjusted LMR P=0.7264（不显著）、BLRT P=0.0076（B=2,000，有效 1,973/2,000，但 1,113 个抽样被 Mplus 标记局部极大警告）"],
    ["Python 补充 BLRT", "B=500/层，参数化自助，非正式 TECH14；四层均 0/500（p=0.002，分辨率下限）；仅作补充"],
    ["数据", "input_y1910.csv（n=1,910；2011/2013/2015 非缺失 1,910/1,460/1,405；FIML）"],
    ["模型", "三点线性增长 t=0/2/4；类内 i/s 方差固定 0；类内残差方差跨时点相等、类间自由；残差协方差 0；π 自由；ML/EM"],
    ["阶段结论", "Mplus 8.3 逐项复现 Python 自由 π 解。K=3 被信息准则与正式检验否定；K=4 稳定、可复现、无边界（最小类 8.9%，n=146），正式检验支持 K=4 优于 K=3；K=5 名义 BIC 最低但 adjusted LMR 不显著、解不稳（最小类 3.7%，n=69）、BLRT 带局部极大警告。推荐 K=4。"],
    ["禁止用途", "本工作簿不是定稿，不得直接据此修改正式 Table 2/3、Figure 3–5 或摘要/Results/Discussion；环境表仅为描述性预览，未做检验，未用于选类。按 K=4 全量重跑下游须待 PI 批准后再执行"],
    ["生成时间", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
    ["对应报告", "5-Nature Communication/LCGA_Mplus复核与模型选择结论_1226.md（最终结论）；历史：LCGA_Mplus模型选择报告_1226.md（Mplus 前）"],
], columns=["项目", "内容"])

rec = json.load(open(os.path.join(HERE, "recommendation.json"), encoding="utf-8"))
rec_rows = [
    ("状态", rec["status"]),
    ("推荐候选 K（非冻结）", rec["recommended_candidate_k"]),
    ("置信度", rec["confidence"]),
    ("推荐说明", rec["recommendation_text"]),
]
for key, label in [("supporting_evidence", "支持证据"), ("counter_evidence", "反证"),
                   ("why_not_k5", "不推荐 K=5 的理由"), ("why_not_k3", "不推荐 K=3 的理由"),
                   ("unresolved_evidence", "未解决证据"), ("what_would_change_recommendation", "何种结果会改变建议"),
                   ("risks", "风险")]:
    for i, item in enumerate(rec[key], 1):
        rec_rows.append((f"{label} {i}", item))
rec_rows.append(("环境是否用于选类", rec["not_used"]))
rec_df = pd.DataFrame(rec_rows, columns=["项目", "内容"])

sheets = [
    ("00_说明", notes),
    ("01_并列证据_K3_K4_K5", pd.read_csv(os.path.join(HERE, "candidate_evidence.csv"), encoding="utf-8-sig")),
    ("02_拟合汇总_K1_K5", pd.read_csv(os.path.join(HERE, "fit_summary_K1_K5_full.csv"), encoding="utf-8-sig")),
    ("03_稳定性", pd.read_csv(os.path.join(HERE, "stability_summary.csv"), encoding="utf-8-sig")),
    ("04_类别形态_K1_K5", pd.read_csv(os.path.join(HERE, "class_morphology_K1_K5.csv"), encoding="utf-8-sig")),
    ("05_环境预览_未选定", pd.read_csv(os.path.join(HERE, "candidate_preview_env.csv"), encoding="utf-8-sig")),
    ("06_LMR_BLRT逐层", pd.read_csv(os.path.join(HERE, "lmr_blrt_status_summary.csv"), encoding="utf-8-sig")),
    ("07_候选建议与风险", rec_df),
    ("08_Mplus拟合_K1_K5", pd.read_csv(os.path.join(HERE, "mplus_fit_summary.csv"), encoding="utf-8-sig")),
    ("09_Mplus_TECH11_TECH14", pd.read_csv(os.path.join(HERE, "mplus_lmr_blrt_summary.csv"), encoding="utf-8-sig")),
    ("10_Mplus与Python比较", pd.read_csv(os.path.join(HERE, "mplus_vs_python.csv"), encoding="utf-8-sig")),
    ("11_Mplus全部运行", pd.read_csv(os.path.join(HERE, "mplus_all_runs_summary.csv"), encoding="utf-8-sig")),
]

with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    for name, df in sheets:
        df.to_excel(xw, sheet_name=name, index=False)

wb = load_workbook(OUT)
head_fill = PatternFill("solid", fgColor="1F4E79")
head_font = Font(name="微软雅黑", color="FFFFFF", bold=True, size=10)
body_font = Font(name="微软雅黑", size=10)
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
for ws in wb.worksheets:
    for c in ws[1]:
        c.fill = head_fill
        c.font = head_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for c in row:
            c.font = body_font
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = border
    for j in range(1, ws.max_column + 1):
        col = get_column_letter(j)
        vals = [len(str(ws.cell(r, j).value or "")) for r in range(1, min(ws.max_row, 60) + 1)]
        w = min(max(max(vals, default=8) + 2, 10), 70)
        if ws.title == "00_说明" and j == 2:
            w = 100
        if ws.title == "07_候选建议与风险" and j == 2:
            w = 100
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions if ws.max_row > 2 else None
wb.save(OUT)
print("wrote", OUT)
