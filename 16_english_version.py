# -*- coding: utf-8 -*-
"""Build the English version of the 1226 K=4 revised manuscript.

Source : NatureCommunications论文中文底稿_1226K4主模型修订版.docx (verified deliverable, untouched)
Output : NatureCommunications论文英文版_1226K4主模型修订版.docx

Paragraph text comes from en_text.EN; citation superscripts are not retyped but copied
from the Chinese paragraph run by run ({S} slots), so reference numbers and positions
cannot drift. Every number is audited against the Chinese source paragraph and every
CJK character must be gone before the build is accepted.
"""
import copy
import os
from collections import Counter
import re
import sys
import unicodedata

import docx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
SRC = os.path.join(BASE, "NatureCommunications论文中文底稿_1226K4主模型修订版.docx")
DST = os.path.join(BASE, "NatureCommunications论文英文版_1226K4主模型修订版.docx")

sys.path.insert(0, HERE)
from en_text import EN, CORE  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")
CIRCLED = "\u2460\u2461\u2462\u2463\u2464\u2465\u2466\u2467\u2468"  # (1)..(9)
NUM = re.compile(r"\d+(?:[.,]\d+)*")
# documented unit conversions where the literal digit string legitimately changes:
# (Chinese token removed, English token added) -- "3.23 亿" is rendered "323 million"
NUM_WHITELIST = {
    ("3.23", "323"),
}


def norm_circled(t):
    # circled section markers are separate items; pad so "②9" does not fuse into "29"
    for i, ch in enumerate(CIRCLED, 1):
        t = t.replace(ch, " %d " % i)
    return t


def nums_pair(zh, en):
    """Numeric token multisets after documented unit conversions are subtracted."""
    a = Counter(NUM.findall(norm_circled(zh)))
    b = Counter(NUM.findall(en))
    for z, e in NUM_WHITELIST:
        if a[z] and b[e]:
            a[z] -= 1
            b[e] -= 1
    a = Counter({k: v for k, v in a.items() if v > 0})
    b = Counter({k: v for k, v in b.items() if v > 0})
    return a, b


def para_raw(p):
    return "".join(("" if r.font.superscript else r.text) for r in p.runs)


def sups_of(p):
    return [r.text for r in p.runs if r.font.superscript]


def rewrite(p, text, sups):
    parts = text.split("{S}")
    assert len(parts) == len(sups) + 1, (len(parts) - 1, len(sups), text[:60])
    base_rpr = None
    for r in p.runs:
        if not r.font.superscript and r._element.rPr is not None:
            base_rpr = copy.deepcopy(r._element.rPr)
            break
    for r in list(p.runs):
        r._element.getparent().remove(r._element)

    def add(txt, sup=False):
        run = p.add_run(txt)
        if base_rpr is not None:
            if run._element.rPr is not None:
                run._element.remove(run._element.rPr)
            run._element.insert(0, copy.deepcopy(base_rpr))
        if sup:
            run.font.superscript = True

    for i, part in enumerate(parts):
        if part:
            add(part)
        if i < len(sups):
            add(sups[i], sup=True)


def build():
    d = docx.Document(SRC)
    cjk_idx = [i for i, p in enumerate(d.paragraphs) if CJK.search(p.text)]
    missing = [i for i in cjk_idx if i not in EN]
    extra = [k for k in EN if k not in cjk_idx]
    if missing or extra:
        raise SystemExit("translation map mismatch: missing=%s extra=%s" % (missing, extra))

    num_fail = []
    for i in cjk_idx:
        p = d.paragraphs[i]
        zh = para_raw(p)
        en = EN[i].replace("{S}", "")
        ca, cb = nums_pair(zh, en)
        if ca != cb:
            diff = []
            for k in sorted(set(ca) | set(cb)):
                if ca[k] != cb[k]:
                    diff.append((k, ca[k], cb[k]))
            num_fail.append((i, diff))
        rewrite(p, EN[i], sups_of(p))

    for k, v in CORE.items():
        setattr(d.core_properties, k, v)
    d.save(DST)
    print("saved", DST)
    return num_fail


def verify():
    import fitz
    a = docx.Document(SRC)
    b = docx.Document(DST)
    ok = True

    def chk(cond, msg):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            ok = False

    chk(len(a.paragraphs) == len(b.paragraphs), "paragraph count %d == %d" % (len(a.paragraphs), len(b.paragraphs)))
    chk(len(a.tables) == len(b.tables) and len(a.inline_shapes) == len(b.inline_shapes),
        "tables/pictures %d/%d == %d/%d" % (len(a.tables), len(a.inline_shapes), len(b.tables), len(b.inline_shapes)))

    # text-level checks
    all_zh = "\n".join(p.text for p in a.paragraphs) + "\n" + "\n".join(c.text for t in a.tables for r in t.rows for c in r.cells)
    all_en = "\n".join(p.text for p in b.paragraphs) + "\n" + "\n".join(c.text for t in b.tables for r in t.rows for c in r.cells)
    chk(not CJK.search(all_en), "no CJK characters remain in English document")
    chk("{{" not in all_en and "【" not in all_en and "占位" not in all_en, "no placeholder markers remain")

    # superscript sequences unchanged, paragraph by paragraph
    sup_ok = True
    num_bad = []
    for i, (pa, pb) in enumerate(zip(a.paragraphs, b.paragraphs)):
        if sups_of(pa) != sups_of(pb):
            sup_ok = False
            print("  sup mismatch para", i, sups_of(pa), sups_of(pb))
        if i in EN:
            ca, cb = nums_pair(para_raw(pa), para_raw(pb))
            if ca != cb:
                num_bad.append(i)
    chk(sup_ok, "all citation superscript runs identical (text & order) in all paragraphs")
    chk(not num_bad, "numeric tokens identical in every translated paragraph (%s)" % num_bad)

    # critical wording (numbers frozen at the Chinese verified values)
    must = [
        "0.58 (95% CI 0.39\u20130.85", "OR 0.87, 95% CI 0.56\u20131.35", "0.87 (0.56\u20131.35, P=0.531)", "P=0.531",
        "\u22120.309 per year", "\u22120.176 per year", "0.895 per year", "2.709 per year",
        "temporal loadings 0, 2 and 4 years; all slopes are changes per year",
        "final selected main model", "primary contrast in the selected four-class model",
        "exploratory numerical estimate", "near-singular", "2.3\u00d710\u207b\u2078",
        "very-low slowly decreasing", "good versus poor",
        "Item S3", "item S9", "K=4 main model",
    ]
    low = all_en.replace("\n", " ")
    for s in must:
        chk(s in low, "required wording present: %r" % s)

    for s in ["per 2 years", "per 2 year", "/2 year", "every 2 years",
              "pre-specified main model", "pre-specified primary", "pre-specified primary contrast"]:
        chk(s not in low, "forbidden wording absent: %r" % s)
    chk(re.search(r"(?<![\d.])0\.57(?!\d)", low) is None, "standalone 0.57 absent")
    # direction wording: only 'good/best vs poor/worst' with 0.58 protective OR
    chk("Compared with the worst residential environmental quality stratum, the best stratum" in low
        and "best stratum compared with the worst" not in low
        and "worst stratum had an unadjusted" not in low,
        "direction wording is best/good versus worst/poor (not reversed)")

    # table cells identical to Chinese source
    same_cells = all(ca.text == cb.text for ta, tb in zip(a.tables, b.tables)
                     for ra, rb in zip(ta.rows, tb.rows) for ca, cb in zip(ra.cells, rb.cells))
    chk(same_cells, "all table cell texts identical to the verified Chinese version")

    # captions, legends, references identical
    not_translated_ok = all(
        (pa.text == pb.text) for i, (pa, pb) in enumerate(zip(a.paragraphs, b.paragraphs)) if i not in EN
    )
    chk(not_translated_ok, "all non-CJK paragraphs (legends, notes, references, back matter) untouched")

    return ok


if __name__ == "__main__":
    fail = build()
    if fail:
        print("NUMERIC DIFFS (zh token, zh count, en count):")
        for i, d in fail:
            print("  para", i, d)
    ok = verify()
    print("OVERALL:", "PASS" if (ok and not fail) else "FAIL")
    sys.exit(0 if (ok and not fail) else 1)
