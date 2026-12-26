# -*- coding: utf-8 -*-
"""Figure builders (Nature Communications format). Usage: python 10_figures.py [1|2|3|4|5|all]"""
import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch
import style as S

HERE = os.path.dirname(os.path.abspath(__file__))
S.setup()


def load(name):
    with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


# --------------------------------------------------------------------------
def fig1():
    # Numbers are read from upstream/flow.csv (sequential S0-S6 flow)
    flow = pd.read_csv(os.path.join(HERE, "upstream", "flow.csv"), encoding="utf-8-sig")
    N, DROP = {}, {}
    for _, r in flow.iterrows():
        step = str(r["步骤"]).strip().split()[0]
        N[step] = int(r["人数"])
        DROP[step] = r["较上一步减少"]

    fig = plt.figure(figsize=(S.W2, 154 * S.MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 180)
    ax.set_ylim(0, 154)
    ax.axis("off")

    def box(x0, y0, x1, y1, lines, fs=5.9, bold_first=False, fc="white", ec="#333333",
            lw=0.6, align="center"):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, zorder=2))
        n = len(lines)
        for i, t in enumerate(lines):
            yy = y1 - (y1 - y0) * (i + 0.5) / n
            xx = (x0 + x1) / 2 if align == "center" else x0 + 2.5
            ax.text(xx, yy, t, ha=align, va="center", fontsize=fs,
                    fontweight=("bold" if (bold_first and i == 0) else "normal"),
                    color=S.BLACK, zorder=3, linespacing=1.30)

    def arrow(x, y0, y1, lw=0.8):
        ax.add_patch(FancyArrowPatch((x, y0), (x, y1), arrowstyle="-|>", mutation_scale=6,
                                     lw=lw, color="#333333", shrinkA=0, shrinkB=0, zorder=1))

    # ---------------- panel a: design timeline ----------------
    ax.text(0.5, 153.2, "a", fontsize=8, fontweight="bold", va="top")
    heads = ["2011 Wave 1 (baseline)", "2013 Wave 2", "2015 Wave 3"]
    bodies = [["Environmental quality score", "Sleep duration", "CES-D-10"],
              ["CES-D-10"], ["CES-D-10"]]
    xs = [(6, 58), (68, 110), (120, 174)]
    for (x0, x1), h, b in zip(xs, heads, bodies):
        box(x0, 124, x1, 148, [h] + b, fs=6.1, bold_first=True,
            fc="#EAF1F6" if h.startswith("2011") else "white")
    for xa, xb in [(58, 68), (110, 120)]:
        ax.add_patch(FancyArrowPatch((xa + 0.8, 136), (xb - 0.8, 136), arrowstyle="-|>",
                                     mutation_scale=6, lw=0.8, color="#333333",
                                     shrinkA=0, shrinkB=0, zorder=1))
    ax.text(63, 138.5, "2 years", ha="center", fontsize=5.5, style="italic")
    ax.text(115, 138.5, "2 years", ha="center", fontsize=5.5, style="italic")

    # ---------------- panel b: sequential participant flow ----------------
    ax.text(0.5, 121.5, "b", fontsize=8, fontweight="bold", va="top")

    def side(y0, y1, lines, fs=5.4):
        ax.add_patch(Rectangle((106, y0), 70, y1 - y0, fc="#F7F7F7", ec="#666666", lw=0.5,
                               ls=(0, (2.5, 1.5)), zorder=2))
        n = len(lines)
        for i, t in enumerate(lines):
            yy = y1 - (y1 - y0) * (i + 0.5) / n
            ax.text(108.2, yy, t, ha="left", va="center", fontsize=fs, color=S.BLACK, zorder=3)
        ax.plot([98, 106], [(y0 + y1) / 2] * 2, ls=(0, (2.5, 1.5)), lw=0.5, color="#666666", zorder=1)

    # S0
    box(8, 106, 98, 116, ["S0  CHARLS 2011 baseline respondents",
                          "n = {:,}".format(N["S0"])], fs=6.0)
    arrow(53, 106, 98.2)
    side(99.0, 105.2, ["S0\u2192S1  Excluded: sleep duration missing",
                       "or outside (0, 14] h,  n = {:,}".format(int(DROP["S1"]))])
    # S1
    box(8, 88, 98, 98, ["S1  Sleep duration valid, (0, 14] h",
                        "n = {:,}".format(N["S1"])], fs=6.0)
    arrow(53, 88, 80.2)
    side(81.0, 87.2, ["S1\u2192S2  Excluded: CES-D-10 not complete",
                       "(10 items),  n = {:,}".format(int(DROP["S2"]))])
    # S2
    box(8, 70, 98, 80, ["S2  CES-D-10 all 10 items complete",
                        "n = {:,}".format(N["S2"])], fs=6.0)
    arrow(53, 70, 62.2)
    side(63.0, 69.2, ["S2\u2192S3  Excluded: not short sleep or",
                       "baseline CES-D-10 \u226510,  n = {:,}".format(int(DROP["S3"]))])
    # S3
    box(8, 52, 98, 62, ["S3  Short sleep (<6 h) and CES-D-10 <10 at baseline",
                        "High-risk cohort,  n = {:,}".format(N["S3"])], fs=6.0,
        fc="#EAF1F6")

    # follow-up waves
    ax.plot([53, 53], [52, 48.2], color="#333333", lw=0.8, zorder=1)
    ax.plot([30, 76], [48, 48], color="#333333", lw=0.8, zorder=1)
    arrow(30, 48, 46.2)
    arrow(76, 48, 46.2)
    box(8, 36, 52, 46, ["S4  2013 follow-up", "n = {:,}".format(N["S4"])], fs=5.8)
    box(54, 36, 98, 46, ["S5  2015 follow-up", "n = {:,}".format(N["S5"])], fs=5.8)
    arrow(30, 36, 32.2)
    arrow(76, 36, 32.2)
    box(8, 22, 98, 32, ["S6  Both follow-ups available (complete-case sample)",
                        "n = {:,}".format(N["S6"])], fs=5.9)
    side(21.5, 33.5, ["Latent-class growth model (FIML):  n = 1,910",
                      "Environmental-score models:  n = 1,855",
                      "poor 487 / middle 439 / good 929"])

    ax.text(0.5, 19.0,
            "Screening proceeded sequentially in steps S0\u2013S6; each exclusion count is taken among participants\n"
            "surviving the previous step (S0\u2192S1 1,525; S1\u2192S2 893; S2\u2192S3 13,268). The 1,193 participants with both\n"
            "follow-ups form the descriptive complete-case sample; the latent-class growth model used all 1,910\n"
            "participants through full-information maximum likelihood (FIML).",
            fontsize=5.5, va="top", color="#333333", linespacing=1.45)
    p1, p2 = S.save(fig, "Figure1")
    return p1, p2


# --------------------------------------------------------------------------
def fmt_p(p):
    if p is None:
        return "\u2014"
    return "<0.001" if p < 0.001 else "%.3f" % p


def forest_rows(ax, rows, xlim, xlabel, logx=True, fs=6.0, ylim=None):
    """rows: list of dict(label, est, lo, hi, p, color, marker). Top row first."""
    n = len(rows)
    ys = np.arange(n)[::-1]
    for y, r in zip(ys, rows):
        c = r.get("color", S.BLUE)
        mk = r.get("marker", "s")
        if r.get("note"):
            continue
        if r.get("ref"):
            ax.plot([r["est"]], [y], marker="o", ms=3.2, mfc="white", mec="#444444", mew=0.6, ls="none")
            continue
        ax.plot([r["lo"], r["hi"]], [y, y], color=c, lw=0.9, solid_capstyle="butt", zorder=2)
        ax.plot([r["est"]], [y], marker=mk, ms=3.4, color=c, mec="white", mew=0.3, ls="none", zorder=3)
    ax.axvline(1.0, color="#444444", lw=0.6, ls=(0, (3, 2)), zorder=1)
    if logx:
        ax.set_xscale("log")
    ax.set_xlim(*xlim)
    ax.set_ylim(*(ylim if ylim else (-0.7, n - 0.3)))
    ax.set_yticks(ys)
    ax.set_yticklabels([r.get("label", "") for r in rows], fontsize=fs)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.set_xlabel(xlabel, labelpad=1.5)
    ax.spines["left"].set_visible(False)
    ticks = [0.8, 1.0, 1.25, 1.5, 2.0, 2.5]
    ax.set_xticks([t for t in ticks if xlim[0] <= t <= xlim[1]])
    ax.set_xticklabels([("%g" % t) for t in ticks if xlim[0] <= t <= xlim[1]])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    return ys


def forest_text(ax, rows, ys, fs=6.0, notes=None, bot=-3.2):
    ax.set_xlim(0, 1)
    ax.set_ylim(bot, len(rows) + 0.15)
    ax.axis("off")
    ax.text(0.02, len(rows) - 0.22, "OR (95% CI)", fontsize=fs, fontweight="bold", va="center")
    ax.text(0.66, len(rows) - 0.22, "P", fontsize=fs, fontweight="bold", va="center")
    ax.axhline(len(rows) - 0.52, color="#333333", lw=0.5)
    for y, r in zip(ys, rows):
        if r.get("note"):
            ax.text(0.02, y, r["note"], fontsize=fs, va="center", style="italic")
            continue
        if r.get("ref"):
            ax.text(0.02, y, "Reference", fontsize=fs, va="center", color="#555555")
            continue
        ax.text(0.02, y, "%.2f (%.2f\u2013%.2f)" % (r["est"], r["lo"], r["hi"]), fontsize=fs, va="center")
        ax.text(0.66, y, r["p"], fontsize=fs, va="center")
    if notes:
        for k, line in enumerate(notes):
            ax.text(0.02, -1.05 - 0.72 * k, line, fontsize=5.7, va="center", color="#333333")


def fig2():
    cr = load("results_cross")
    # Guard against any future mismatch between the fitted reference level and the labels
    for outcome in ("short", "dep"):
        cat = cr[outcome]["M3_cat"]
        assert cat["_reference"] == "good", cat.get("_reference")
        assert cat["_contrasts"] == {"env_diff_vs_good": "poor vs good",
                                     "env_mid_vs_good": "middle vs good"}, cat.get("_contrasts")
    G, B = "#BDBDBD", S.BLUE

    def build(block, panel_rows):
        rows = []
        for lab, key, col in panel_rows[:3]:
            r = block[key]["env10"]
            rows.append(dict(label="%s (n = %s)" % (lab, "{:,}".format(block[key]["_n"])),
                             est=r["OR"], lo=r["lo"], hi=r["hi"], p=fmt_p(r["p"]), color=col))
        extra = panel_rows[3]
        if extra is not None:
            lab, key, col = extra
            r = block[key]["env10"]
            rows.append(dict(label="%s (n = %s)" % (lab, "{:,}".format(block[key]["_n"])),
                             est=r["OR"], lo=r["lo"], hi=r["hi"], p=fmt_p(r["p"]), color=col))
        cat = block["M3_cat"]
        n3 = cat["_n"]
        rows.append(dict(label="", note="Categorical exposure (Model 3, reference = good)"))
        mm, mp = cat["env_mid_vs_good"], cat["env_diff_vs_good"]
        rows.append(dict(label="Model 3 \u00b7 middle vs good (n = %s)" % "{:,}".format(n3),
                         est=mm["OR"], lo=mm["lo"], hi=mm["hi"], p=fmt_p(mm["p"]), color=B))
        rows.append(dict(label="Model 3 \u00b7 poor vs good (n = %s)" % "{:,}".format(n3),
                         est=mp["OR"], lo=mp["lo"], hi=mp["hi"], p=fmt_p(mp["p"]), color=B))
        tr = block["M3_trend"]
        rows.append(dict(label="Model 3 \u00b7 ordinal trend, poor \u2192 middle \u2192 good (n = %s)" % "{:,}".format(n3),
                         est=tr["OR"], lo=tr["lo"], hi=tr["hi"], p=fmt_p(tr["p"]), color=B, marker="D"))
        return rows

    short_rows = build(cr["short"],
                       [("Model 1 \u00b7 per 10 points", "M1", G),
                        ("Model 2 \u00b7 per 10 points", "M2", B),
                        ("Model 3 \u00b7 per 10 points", "M3", B),
                        None])
    dep_rows = build(cr["dep"],
                     [("Model 1 \u00b7 per 10 points", "M1", G),
                      ("Model 2 \u00b7 per 10 points", "M2", B),
                      ("Model 3 \u00b7 per 10 points", "M3", B),
                      ("Model 3b \u00b7 per 10 points (+ short sleep)", "M3b", B)])

    it = cr["interaction"]
    notes = ["Crude prevalence  poor %.1f%%   middle %.1f%%   good %.1f%%"
             % (cr["dep_prev"]["差"]["pct"], cr["dep_prev"]["中"]["pct"], cr["dep_prev"]["好"]["pct"]),
             "Exploratory interaction (Model 3 + short sleep): product term OR %.3f (%.3f\u2013%.3f),"
             % (it["prod"]["OR"], it["prod"]["lo"], it["prod"]["hi"]),
             "P = %.3f; likelihood-ratio \u03c7\u00b2(1) = %.3f, P = %.3f"
             % (it["prod"]["p"], it["lrt"]["stat"], it["lrt"]["p"])]

    fig = plt.figure(figsize=(S.W2, 106 * S.MM))
    cfg = [(0.655, 0.250, short_rows, "a", "Short sleep (<6 h)", cr["short_prev"],
            ["Crude prevalence  poor %.1f%%   middle %.1f%%   good %.1f%%"
             % (cr["short_prev"]["差"]["pct"], cr["short_prev"]["中"]["pct"], cr["short_prev"]["好"]["pct"])]),
           (0.135, 0.330, dep_rows, "b", "Depressive symptoms (CES-D-10 \u226510)", cr["dep_prev"], notes)]
    for base, h, rows, letter, title, prev, nts in cfg:
        ylim = (-3.2, len(rows) + 0.15)
        axf = fig.add_axes([0.365, base, 0.240, h])
        axt = fig.add_axes([0.620, base, 0.365, h])
        ys = forest_rows(axf, rows, (0.80, 2.35), "Odds ratio (95% CI)" if letter == "b" else "",
                         fs=5.9, ylim=ylim)
        forest_text(axt, rows, ys, notes=nts, fs=5.9, bot=-3.2)
        axf.set_title(title, fontsize=6.8, pad=4, loc="left")
        fig.text(0.005, base + h + 0.045, letter, fontsize=8, fontweight="bold")
    p1, p2 = S.save(fig, "Figure2")
    return p1, p2


def fig3():
    lc = load("results_lcga")
    tp = pd.read_csv(os.path.join(HERE, "traj_main_posterior.csv"), encoding="utf-8-sig")
    years = [2011, 2013, 2015]
    shares = [p["share"] * 100 for p in lc["profile"]]
    names = [p["label"] for p in lc["profile"]]
    disp = ["Moderate-\ndecreasing", "Very-low\ndecreasing", "High-\nrising", "High-steep\nrising"]

    fig = plt.figure(figsize=(S.W2, 68 * S.MM))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.28, 1.00, 0.92], wspace=0.48,
                          left=0.065, right=0.985, top=0.90, bottom=0.16)
    axa = fig.add_subplot(gs[0, 0])
    axb = fig.add_subplot(gs[0, 1])
    axc = fig.add_subplot(gs[0, 2])

    # ---- a: model-implied trajectories (K = 4, free pi) ----
    label_y = [4.55, 1.35, 8.55, 16.95]
    for g in range(4):
        pts = lc["profile"][g]["points"]
        mu = [p["mu"] for p in pts]
        lo = [p["lo"] for p in pts]
        hi = [p["hi"] for p in pts]
        axa.fill_between(years, lo, hi, color=S.CLS[g], alpha=0.16, lw=0)
        axa.plot(years, mu, color=S.CLS[g], lw=1.15, marker="o", ms=3.2, mec="white", mew=0.5)
        axa.annotate("%s\n%.1f%%" % (disp[g], shares[g]), xy=(2015.06, label_y[g]),
                     xytext=(2, 0), textcoords="offset points", fontsize=5.2,
                     color=S.CLS_TEXT[g], va="center", ha="left", linespacing=1.15)
    axa.axhline(10, color="#444444", lw=0.7, ls=(0, (3, 2)))
    axa.text(2010.95, 10.75, "Clinical threshold (CES-D-10 = 10)", fontsize=5.2, color="#444444",
             bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.3))
    axa.set_xticks(years)
    axa.set_xticklabels(["2011", "2013", "2015"])
    axa.set_xlim(2010.6, 2019.6)
    axa.set_ylim(0, 20)
    axa.set_ylabel("CES-D-10 score")
    axa.set_xlabel("Wave")
    axa.set_title("Modelled trajectories (K = 4)", fontsize=6.8, loc="left")
    S.panel(axa, "a", dx=-0.16, dy=1.03)

    # ---- b: individual observed trajectories ----
    for g in range(1, 5):
        s = tp[tp.traj_class == g]
        if len(s) > 240:
            s = s.sample(240, random_state=6 + g)
        for _, row in s.iterrows():
            axb.plot(years, [row.cesd11, row.cesd13, row.cesd15], color=S.CLS[g - 1],
                     lw=0.3, alpha=0.15, zorder=1)
    for g in range(4):
        pts = lc["profile"][g]["points"]
        axb.plot(years, [p["mu"] for p in pts], color=S.CLS[g], lw=1.2, zorder=3)
    axb.axhline(10, color="#444444", lw=0.7, ls=(0, (3, 2)))
    axb.set_xticks(years)
    axb.set_xticklabels(["2011", "2013", "2015"])
    axb.set_xlim(2010.8, 2015.2)
    axb.set_ylim(0, 30)
    axb.set_ylabel("CES-D-10 score")
    axb.set_xlabel("Wave")
    axb.set_title("Individual trajectories", fontsize=6.8, loc="left")
    S.panel(axb, "b", dx=-0.14, dy=1.03)

    # ---- c: posterior probability of the assigned class ----
    data = [tp.loc[tp.traj_class == g, "traj_prob"].to_numpy() for g in (1, 2, 3, 4)]
    xpos = np.arange(1, 5)
    bp = axc.boxplot(data, positions=xpos, widths=0.58, patch_artist=True, showfliers=False)
    for patch, c in zip(bp["boxes"], S.CLS):
        patch.set_facecolor(c)
        patch.set_alpha(0.55)
        patch.set_edgecolor("#333333")
        patch.set_linewidth(0.5)
    for k in ("medians",):
        for line in bp[k]:
            line.set_color("#333333")
            line.set_linewidth(0.7)
    for k in ("caps", "whiskers"):
        for line in bp[k]:
            line.set_color("#333333")
            line.set_linewidth(0.5)
    for g, d in enumerate(data):
        axc.plot(g + 1, d.mean(), marker="D", ms=3.0, color="white", mec="#333333", mew=0.5, zorder=5)
        axc.text(g + 1, 1.06, "%.2f" % d.mean(), ha="center", fontsize=5.4)
    axc.set_xticks(xpos)
    axc.set_xticklabels(["Mod.", "V-low", "High", "Steep"], fontsize=5.4)
    axc.set_ylim(0.25, 1.14)
    axc.set_ylabel("Posterior probability")
    axc.set_xlabel("Assigned class")
    axc.set_title("Classification certainty", fontsize=6.8, loc="left")
    S.panel(axc, "c", dx=-0.24, dy=1.03)
    p1, p2 = S.save(fig, "Figure3")
    return p1, p2


def fig4():
    lc = load("results_lcga")
    m2 = load("results_main2")
    cross = {(g, c): v for g, d in lc["cross_env_class"].items() for c, v in d.items()}
    groups = ["差", "中", "好"]
    glab = {"差": "Poor", "中": "Middle", "好": "Good"}
    tot = {g: sum(cross[(g, str(c))] for c in (1, 2, 3, 4)) for g in groups}

    fig = plt.figure(figsize=(S.W2, 140 * S.MM))
    axa = fig.add_axes([0.075, 0.655, 0.50, 0.265])
    axb = fig.add_axes([0.450, 0.100, 0.240, 0.415])
    axt = fig.add_axes([0.700, 0.100, 0.290, 0.415])

    # ---- a: stacked composition (4 classes) ----
    bottom = np.zeros(3)
    x = np.arange(3)
    for ci in range(4):
        vals = np.array([cross[(g, str(ci + 1))] / tot[g] * 100 for g in groups])
        axa.bar(x, vals, bottom=bottom, width=0.58, color=S.CLS[ci], edgecolor="white", lw=0.6,
                label=S.CLS_LAB[ci])
        for xi, g in enumerate(groups):
            axa.text(xi, bottom[xi] + vals[xi] / 2, "%.1f%%" % vals[xi],
                     ha="center", va="center", fontsize=4.9,
                     color="#3A2500" if ci == 2 else "white")
        bottom += vals
    axa.set_xticks(x)
    axa.set_xticklabels(["%s\n(n = %d)" % (glab[g], tot[g]) for g in groups])
    axa.set_ylim(0, 100)
    axa.set_ylabel("Trajectory class membership (%)")
    axa.set_xlabel("Baseline environmental quality")
    axa.legend(loc="upper center", bbox_to_anchor=(0.45, 1.19), ncol=4, frameon=False,
               handlelength=1.0, columnspacing=1.0, handletextpad=0.4, fontsize=5.3)
    S.panel(axa, "a", dx=-0.10, dy=1.04)

    # ---- b forest: high-steep rising (class 4) vs moderate-decreasing (class 1) ----
    m = m2["main"]
    sc = m2["sens"]["S_corr"]
    onc = load("results_onestep")
    rows = []
    for lab, key, n in [("Model 1 (crude)", "M1", 1855), ("Model 2 (+ demographics)", "M2", 1853),
                        ("Model 3 (+ behaviours)", "M3", 1852)]:
        r = m[key]["params"]["env_good_class4"]
        rows.append(dict(label="%s, n = %s" % (lab, "{:,}".format(n)), est=r["OR"], lo=r["lo"], hi=r["hi"], p=fmt_p(r["p"]), color=S.BLUE))
    rows.append(dict(label="", note="Middle vs poor, Model 3"))
    r = m["M3"]["params"]["env_mid_class4"]
    rows.append(dict(label="Model 3, n = 1,852", est=r["OR"], lo=r["lo"], hi=r["hi"],
                     p=fmt_p(r["p"]), color=S.BLUE))
    rows.append(dict(label="", note="Dose-response, Model 3"))
    for lab, key, mk in [("Trend (per grade)", "env_trend_class4", "M3_trend"),
                         ("Per 10 points", "env10_class4", "M3_cont")]:
        r = m[mk]["params"][key]
        rows.append(dict(label=lab, est=r["OR"], lo=r["lo"], hi=r["hi"], p=fmt_p(r["p"]),
                         color=S.BLUE, marker="D"))
    rows.append(dict(label="", note="Alternative estimators (good vs poor)"))
    r = onc["M3"]["params"]["env_good_class4"]
    rows.append(dict(label="One-step joint model (exploratory), n = 1,841", est=r["OR"], lo=r["lo"], hi=r["hi"],
                     p=fmt_p(r["p"]), color=S.ORANGE))
    r = sc["env_good_class4"]
    rows.append(dict(label="Posterior-corrected, n = 1,852", est=r["OR"], lo=r["lo"], hi=r["hi"],
                     p="%.3f" % r["p"], color=S.ORANGE))

    ylim = (-2.0, len(rows) + 0.15)
    ys = forest_rows(axb, rows, (0.40, 1.60), "Odds ratio for high-steep rising vs moderate-decreasing",
                     fs=5.9, ylim=ylim)
    forest_text(axt, rows, ys, fs=5.9, bot=-2.0)
    axb.set_title("Odds of the high-steep rising class", fontsize=6.8, loc="left", pad=8)
    S.panel(axb, "b", dx=-0.92, dy=1.04)
    p1, p2 = S.save(fig, "Figure4")
    return p1, p2


def fig5():
    m2 = load("results_main2")
    mn = load("results_inter")      # main (no-anxiety) specification, n = 1,852
    sc = load("results_sens_cohorts")
    s = m2["sens"]
    main_ = m2["main"]["M3"]["params"]["env_good_class4"]

    # ---------------- panel a: exploratory interactions ----------------
    rows_a = []
    nprod = mn["inter_sex"]["res"]["params"]["env10_female_class4"]
    rows_a.append(dict(label="Env score \u00d7 female (product term)", est=nprod["OR"], lo=nprod["lo"],
                       hi=nprod["hi"], p=fmt_p(nprod["p"]), color=S.BLUE))
    rows_a.append(dict(label="", note="Likelihood-ratio P = %.3f" % mn["inter_sex"]["lrt"]["p"]))
    ns = mn["inter_sleep"]["res"]["params"]["env10_sleep_class4"]
    rows_a.append(dict(label="Env score \u00d7 sleep hours (product term)", est=ns["OR"], lo=ns["lo"],
                       hi=ns["hi"], p=fmt_p(ns["p"]), color=S.BLUE))
    rows_a.append(dict(label="", note="Likelihood-ratio P = %.3f" % mn["inter_sleep"]["lrt"]["p"]))
    rows_a.append(dict(label="", note="Stratified env score, per 10 points (Model 3)"))
    for lab in ["male", "female"]:
        r = mn["strat_sex"][lab]["params"]["env10_class4"]
        rows_a.append(dict(label="%s (n = %s)" % (lab.capitalize(), "{:,}".format(mn["strat_sex"][lab]["n"])),
                           est=r["OR"], lo=r["lo"], hi=r["hi"],
                           p=fmt_p(r["p"]), color=S.BLUE, marker="D"))

    # ---------------- panel b: sensitivity analyses ----------------
    rows_b = [dict(label="Main analysis (Model 3)", est=main_["OR"], lo=main_["lo"], hi=main_["hi"],
                   p=fmt_p(main_["p"]), color=S.BLUE)]

    def r1(v):
        return dict(est=v["OR"], lo=v["lo"], hi=v["hi"], p=fmt_p(v["p"]), color=S.ORANGE)

    def lab5(txt, n):
        return "%s (n = %s)" % (txt, "{:,}".format(int(n)))

    rows_b.append(dict(label=lab5("S1  CES-D-10 \u226512 cutoff", sc["S1_cut12"]["n_analysed"]),
                       **r1(sc["S1_cut12"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S2  9-item CES-D \u226510", sc["S2_c9_10"]["n_analysed"]),
                       **r1(sc["S2_c9_10"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S3  9-item CES-D \u22659", sc["S3_c9_9"]["n_analysed"]),
                       **r1(sc["S3_c9_9"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S4a  + PM2.5", s["S4a_pm25"]["n"]),
                       **r1(s["S4a_pm25"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S4b  + indoor temperature", s["S4b_temp"]["n"]),
                       **r1(s["S4b_temp"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S5  + baseline CES-D-10", s["S5_basecesd"]["n"]),
                       **r1(s["S5_basecesd"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S6  Rural residents", s["S6_rural"]["n"]),
                       **r1(s["S6_rural"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S6  Urban residents", s["S6_urban"]["n"]),
                       **r1(s["S6_urban"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S6  Men", s["S6_male"]["n"]),
                       **r1(s["S6_male"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S6  Women", s["S6_female"]["n"]),
                       **r1(s["S6_female"]["params"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S7  Multiple imputation", s["S7_MI"]["n"]),
                       **r1(s["S7_MI"]["env_good_class4"])))
    rows_b.append(dict(label=lab5("S8  Inverse-probability weighting", s["S8_IPW"]["n"]),
                       **r1(s["S8_IPW"]["params"]["env_good_class4"])))
    rows_b.append(dict(label="S9  Sleep-aid users excluded", note="not estimable (not asked in 2011)"))

    fig = plt.figure(figsize=(S.W2, 172 * S.MM))
    axa_f = fig.add_axes([0.335, 0.795, 0.255, 0.155])
    axa_t = fig.add_axes([0.595, 0.795, 0.385, 0.155])
    axb_f = fig.add_axes([0.335, 0.165, 0.255, 0.560])
    axb_t = fig.add_axes([0.595, 0.165, 0.385, 0.560])

    ylim_a = (-1.4, len(rows_a) + 0.15)
    ys = forest_rows(axa_f, rows_a, (0.80, 1.25), "", fs=5.9, ylim=ylim_a)
    forest_text(axa_t, rows_a, ys, fs=5.9, bot=-1.4)
    axa_f.set_title("Exploratory interactions and sex-stratified estimates", fontsize=6.8,
                    loc="left", pad=5)
    S.panel(axa_f, "a", dx=-1.28, dy=1.05)

    ylim_b = (-2.2, len(rows_b) + 0.15)
    ys = forest_rows(axb_f, rows_b, (0.40, 1.60), "Odds ratio for the high-steep rising class (95% CI)",
                     fs=5.9, ylim=ylim_b)
    forest_text(axb_t, rows_b, ys, fs=5.9, bot=-2.2)
    axb_f.set_title("Twelve completed sensitivity analyses; S9 not estimable", fontsize=6.5, loc="left", pad=5)
    S.panel(axb_f, "b", dx=-1.28, dy=1.03)

    # continuous CES-D note
    cont = s["S3_cont_cesd15"]
    fig.text(0.045, 0.070,
             "Post hoc continuous-outcome analysis, CES-D-10 at 2015 (\u03b2 per 10 points; not one of the nine pre-specified analyses):\n"
             "Model 1 \u03b2 = %.2f (%.2f to %.2f), P %s;    Model 3 \u03b2 = %.2f (%.2f to %.2f), P = %.3f."
             % (cont["M1"]["b"], cont["M1"]["lo"], cont["M1"]["hi"],
                ("< 0.001" if cont["M1"]["p"] < 0.001 else "= %.3f" % cont["M1"]["p"]),
                cont["M3"]["b"], cont["M3"]["lo"], cont["M3"]["hi"], cont["M3"]["p"]),
             fontsize=5.8, va="top", color="#333333", linespacing=1.6)
    p1, p2 = S.save(fig, "Figure5")
    return p1, p2


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    fns = {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5}
    for k, f in fns.items():
        if which in (k, "all"):
            print(f())
