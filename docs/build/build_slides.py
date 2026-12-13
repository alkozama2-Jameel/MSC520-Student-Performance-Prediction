"""Build the 10-slide presentation (PPTX) from the executed results.

Usage: python docs/build/build_slides.py  ->  slides/Final_Presentation.pptx
PDF:   soffice --headless --convert-to pdf --outdir slides slides/Final_Presentation.pptx
"""
from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_access import (DS, FIG, LR, MLP, RF, ROOT, RULE, agreement, diff, importance, metrics,  # noqa: E402
                            paired, profile, repeated)

OUT = ROOT / "slides" / "Final_Presentation.pptx"
NAVY = RGBColor(0x0B, 0x2E, 0x4A)
INK = RGBColor(0x19, 0x19, 0x19)
MUTED = RGBColor(0x5A, 0x66, 0x70)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
ORANGE = RGBColor(0xF4, 0x72, 0x30)
AQUA = RGBColor(0x00, 0xB8, 0x94)
GREY = RGBColor(0x8A, 0x8A, 0x8A)
TINT = RGBColor(0xEE, 0xF3, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEAD, BODY = "Cambria", "Calibri"

P = profile()
mA, mB = metrics("por", "A_early"), metrics("por", "B_later")
xA, xB = metrics("mat", "A_early"), metrics("mat", "B_later")
pA, pB = paired("por", "A_early"), paired("por", "B_later")
rep = repeated("por")

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def text(slide, x, y, w, h, runs, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT, name=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    items = runs if isinstance(runs, list) else [runs]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        segs = item if isinstance(item, tuple) else (item,)
        for j, seg in enumerate(segs):
            r = p.add_run()
            r.text = seg
            r.font.size, r.font.name, r.font.color.rgb = Pt(size), font, color
            r.font.bold = bold or (len(segs) > 1 and j == 0)
    return tb


def bullets(slide, x, y, w, h, items, size=16, color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        segs = item if isinstance(item, tuple) else (item,)
        r0 = p.add_run()
        r0.text = "• "
        r0.font.size, r0.font.color.rgb = Pt(size), ORANGE
        for j, seg in enumerate(segs):
            r = p.add_run()
            r.text = seg
            r.font.size, r.font.name, r.font.color.rgb = Pt(size), BODY, color
            r.font.bold = len(segs) > 1 and j == 0
    return tb


def title(slide, t, sub=None):
    text(slide, 0.6, 0.35, 12.1, 0.8, t, size=32, color=NAVY, font=HEAD, bold=True, name="Title")
    if sub:
        text(slide, 0.6, 1.1, 12.1, 0.5, sub, size=15, color=MUTED, name="Subtitle")


def card(slide, x, y, w, h, fill=TINT):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.06
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def stat(slide, x, y, w, value, label, color=NAVY):
    text(slide, x, y, w, 0.9, value, size=40, color=color, font=HEAD, bold=True)
    text(slide, x, y + 0.85, w, 0.8, label, size=13, color=MUTED)


def footer(slide, n):
    text(slide, 0.6, 7.0, 9, 0.35, "MSC 520 – Artificial Intelligence | J. S. H. Albalawi", size=10, color=MUTED)
    text(slide, 11.8, 7.0, 0.9, 0.35, str(n), size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def picture(slide, name, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(FIG / name), Inches(x), Inches(y), **kw)


def style_chart(chart, colors):
    chart.font.size, chart.font.name = Pt(12), BODY
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.overlap = -10
    for s, c in zip(plot.series, colors):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = c
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = "0.00", False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(11)
    va = chart.value_axis
    va.maximum_scale, va.minimum_scale = 1.0, 0.0
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE3, 0xE3)
    va.tick_labels.font.size = Pt(11)
    va.format.line.fill.background()
    chart.category_axis.tick_labels.font.size = Pt(12)


# ---------------------------------------------------------------- 1 Title
s = prs.slides.add_slide(BLANK)
bg = s.background.fill
bg.solid()
bg.fore_color.rgb = NAVY
text(s, 0.8, 1.3, 11.7, 2.2, "Predicting Student Failure with AI: Random Forest vs Neural Network",
     size=40, color=WHITE, font=HEAD, bold=True)
text(s, 0.8, 3.4, 11.7, 0.6, "Early and later-stage identification of at-risk students on real school data",
     size=20, color=RGBColor(0xC9, 0xDB, 0xEE))
text(s, 0.8, 4.7, 11.7, 1.6, ["Jameel Salem Hamed Albalawi",
                              "MSC 520 – Artificial Intelligence  |  Dr. Mohammad A. Mezher",
                              "Fahad Bin Sultan University  |  Fall 2026"], size=16, color=WHITE)
notes(s, "Good morning. My project asks whether AI can identify students who will fail a course early enough to help them, "
         "and whether a Random Forest or a neural network does this better. Everything I show comes from code that is in my "
         "GitHub repository and can be re-run with one command.")

# ---------------------------------------------------------------- 2 Problem & objectives
s = prs.slides.add_slide(BLANK)
title(s, "Problem, research questions and success criteria")
card(s, 0.6, 1.5, 5.9, 5.2)
text(s, 0.9, 1.7, 5.4, 0.5, "The problem", size=20, color=NAVY, font=HEAD, bold=True)
bullets(s, 0.9, 2.3, 5.4, 4.2, [
    "Teachers often notice failing students only once grades are already low",
    "Task: predict Fail (final grade G3 < 10/20) – binary classification",
    "Positive class = Fail: a missed at-risk student is the costlier error",
    "Two prediction times: A = start of year (no grades); B = after periods 1–2 (G1, G2)",
], size=15)
text(s, 6.9, 1.5, 5.8, 0.5, "Research questions", size=20, color=NAVY, font=HEAD, bold=True)
bullets(s, 6.9, 2.1, 5.8, 2.8, [
    ("RQ1 ", "How well do RF and an ANN predict failure vs baselines?"),
    ("RQ2 ", "Which is better, more stable and cheaper – beyond noise?"),
    ("RQ3 ", "Which variables drive predictions?"),
    ("RQ4 ", "What fairness, privacy and ethical limits apply?"),
], size=15)
text(s, 6.9, 4.9, 5.8, 0.5, "Success criteria (fixed in advance)", size=16, color=NAVY, bold=True)
text(s, 6.9, 5.35, 5.8, 1.4, "F1 (Fail) above chance with 95 % CI; a 'winner' only if the paired CI excludes 0 and repeated "
     "splits agree; in Scenario B, models must beat the rule G2 < 10.", size=14, color=INK)
footer(s, 2)
notes(s, "I define failure as the positive class, because missing a student who needs help is worse than a false alarm. "
         "I separate two moments in time. Scenario A uses only background information and is the useful early-warning case; "
         "Scenario B adds the first two period grades, which are only available later. I fixed my success criteria before running "
         "anything, so I could not move the goalposts afterwards.")

# ---------------------------------------------------------------- 3 Related work
s = prs.slides.add_slide(BLANK)
title(s, "Related work and research gap")
cols = [
    ("Cortez & Silva (2008)", "Introduced this dataset. With G1/G2 ≈ 90 % accuracy; without grades 67–85 %. Trees ≥ NN; "
     "a naive 'last grade' rule was best for Math."),
    ("Yağcı (2022)", "1,854 Turkish students: RF and NN tied (74.6 % accuracy; AUC 0.860 vs 0.863)."),
    ("Grinsztajn et al. (2022); Shwartz-Ziv & Armon (2022)", "On medium tabular data, tree ensembles match or beat deep nets."),
    ("Baker & Hawn (2022); Gardner et al. (2019)", "Student models can be biased; dropping sensitive attributes is not enough."),
]
for i, (h, b) in enumerate(cols):
    x = 0.6 + i * 3.1
    card(s, x, 1.5, 2.9, 3.6)
    text(s, x + 0.2, 1.65, 2.5, 1.0, h, size=14, color=NAVY, bold=True)
    text(s, x + 0.2, 2.65, 2.5, 2.4, b, size=13)
card(s, 0.6, 5.35, 12.1, 1.45, fill=RGBColor(0xFD, 0xEB, 0xE1))
text(s, 0.85, 5.45, 11.6, 1.3, [("Gap addressed: ", "most studies report accuracy (84.6 % for a model that predicts nobody fails). "
     "This project reports F1/recall for failing students with confidence intervals on an untouched test set, separates "
     "early vs grade-based prediction, compares with a teacher rule and logistic regression, and audits subgroups. "
     "Contribution = rigorous re-evaluation, not a new algorithm.")], size=14)
footer(s, 3)
notes(s, "The original authors found that tree models generally beat neural networks and that once grades are known a simple rule "
         "is hard to beat. Benchmarks on tabular data say the same. My gap is methodological: imbalance-aware metrics, intervals, "
         "a fair baseline and a fairness audit. I do not claim a new algorithm.")

# ---------------------------------------------------------------- 4 Dataset
s = prs.slides.add_slide(BLANK)
title(s, "Dataset and preprocessing", "UCI Student Performance (Cortez, 2008), CC BY 4.0 – two Portuguese public schools, 2005–06")
cd = CategoryChartData()
cd.categories = ["Portuguese (primary)", "Mathematics (replication)"]
cd.add_series("Pass", (P["por"]["n_rows"] - P["por"]["fail_count"], P["mat"]["n_rows"] - P["mat"]["fail_count"]))
cd.add_series("Fail", (P["por"]["fail_count"], P["mat"]["fail_count"]))
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.7), Inches(6.0), Inches(4.9), cd).chart
style_chart(ch, [BLUE, ORANGE])
ch.plots[0].data_labels.number_format = "0"
ch.value_axis.maximum_scale = 600
ch.has_legend, ch.legend.position, ch.legend.include_in_layout = True, XL_LEGEND_POSITION.TOP, False
ch.has_title = True
ch.chart_title.text_frame.text = "Students by outcome (Fail = G3 < 10)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
bullets(s, 7.0, 1.8, 5.7, 5.0, [
    ("Size: ", f"{P['por']['n_rows']} Portuguese ({P['por']['fail_rate']:.1%} fail), {P['mat']['n_rows']} Math ({P['mat']['fail_rate']:.1%} fail); 33 attributes"),
    ("Quality: ", "no missing values, no duplicates; file SHA-256 pinned and checked"),
    ("Overlap: ", f"{P['overlap_por_mat']['matched_pairs']} students appear in both files → analysed separately, never merged"),
    ("Leakage: ", "G3 never a feature; G1/G2 only in Scenario B"),
    ("Pipeline: ", "one-hot encoding; scaling for MLP/LR only; fitted inside each CV fold"),
    ("Imbalance: ", "class_weight tuned for every model; no resampling"),
], size=15)
footer(s, 4)
notes(s, "Only about one in seven Portuguese students fails, so accuracy would be misleading. The two subject files share about 382 "
         "students, so I never merge them and I treat Math as a replication, not independent validation. All preprocessing is "
         "inside a scikit-learn pipeline, so nothing is learned from the test data.")

# ---------------------------------------------------------------- 5 Methodology
s = prs.slides.add_slide(BLANK)
title(s, "Experimental protocol – identical for every model")
steps = ["Validate data\n(SHA-256, schema)", "Stratified\n80/20 split\n(seed 42)", "5-fold CV\nrandomised search\n(F1 Fail)",
         "Refit best on\ntraining set", "Test once\n+ bootstrap CIs", "Explain, audit,\nrepeat ×10 splits"]
for i, st in enumerate(steps):
    x = 0.6 + i * 2.07
    shp = card(s, x, 1.7, 1.85, 1.7, fill=NAVY if i in (2, 4) else TINT)
    text(s, x + 0.08, 1.85, 1.7, 1.5, st, size=14, color=WHITE if i in (2, 4) else NAVY, bold=True, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 1.87), Inches(2.4), Inches(0.18), Inches(0.3))
        a.fill.solid()
        a.fill.fore_color.rgb = ORANGE
        a.line.fill.background()
bullets(s, 0.6, 3.8, 6.0, 3.0, [
    ("Primary metric: ", "F1 for the Fail class (+ recall)"),
    ("Also: ", "precision, balanced accuracy, ROC-AUC, PR-AUC, accuracy, confusion matrix, time"),
    ("Uncertainty: ", "2,000× bootstrap CIs; paired model differences; 10 re-tuned random splits"),
], size=15)
bullets(s, 6.9, 3.8, 5.8, 3.0, [
    ("Search budget: ", "RF 40, MLP 40, LR 20 candidates × 5 folds"),
    ("Test set: ", "130 Portuguese students (20 fail), untouched until the end"),
    ("Course link: ", "probabilistic output (Ch. 5), rule baseline as propositional knowledge (Ch. 3–4), hyperparameter search (Ch. 2)"),
], size=15)
footer(s, 5)
notes(s, "Every model goes through exactly the same steps with the same split, folds and search budget. The test set is used once. "
         "Because the test set is small, I report bootstrap intervals and I also repeat the whole procedure on ten new random splits.")

# ---------------------------------------------------------------- 6 Models
s = prs.slides.add_slide(BLANK)
title(s, "Models: two principal AI methods and four baselines")
mods = [
    ("Random Forest", BLUE, ["Bagged decision trees + random feature subsets", "p̂(x) = mean of tree leaf probabilities",
                             "Tuned: trees, depth, leaf size, max_features, class_weight",
                             "Selected (A): " + (lambda b: f"{b['n_estimators']} trees, depth {b['max_depth']}, "
                                                 f"leaf ≥ {b['min_samples_leaf']}, {b['class_weight']} weights")(
                                 __import__("json").loads(mA.loc[RF, "best_params"]))]),
    ("Neural network (MLP)", ORANGE, ["1–2 hidden layers (≤ 64 units), ReLU/tanh, sigmoid output",
                                      "Cross-entropy + L2, Adam, back-propagation, early stopping",
                                      "Class-weighted via sample weights (wrapper)",
                                      "Shallow by design: ~520 training rows"]),
    ("Baselines", GREY, ["Dummy (majority): 84.6 % accuracy, 0 recall", "Dummy (stratified): chance level",
                         "Rule: A → past failure ≥ 1; B → G2 < 10", "Logistic regression (L2): simple learned model"]),
]
for i, (h, c, items) in enumerate(mods):
    x = 0.6 + i * 4.1
    card(s, x, 1.5, 3.9, 5.2)
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.25), Inches(1.75), Inches(0.35), Inches(0.35))
    dot.fill.solid()
    dot.fill.fore_color.rgb = c
    dot.line.fill.background()
    text(s, x + 0.75, 1.65, 3.0, 0.6, h, size=19, color=NAVY, font=HEAD, bold=True)
    bullets(s, x + 0.2, 2.4, 3.55, 4.2, items, size=14)
footer(s, 6)
notes(s, "Random Forest averages many decision trees trained on bootstrap samples, which reduces variance. The MLP is a small "
         "feed-forward network trained by back-propagation with Adam. I kept it shallow because the dataset is small. Scikit-learn's "
         "MLP has no class_weight option, so I wrote a small wrapper so that both models get the same imbalance handling. "
         "The baselines tell us whether the AI adds anything at all.")

# ---------------------------------------------------------------- 7 Results
s = prs.slides.add_slide(BLANK)
title(s, "Results on the held-out test set (Portuguese)", "F1 for the Fail class; bootstrap 95 % CIs in the report")
names = [DS, RULE, LR, RF, MLP]
cd = CategoryChartData()
cd.categories = ["Dummy (strat.)", "Rule", "Log. reg.", "Random Forest", "MLP"]
cd.add_series("Scenario A – early (no grades)", [round(float(mA.loc[n, "f1_fail"]), 3) for n in names])
cd.add_series("Scenario B – with G1, G2", [round(float(mB.loc[n, "f1_fail"]), 3) for n in names])
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.6), Inches(7.6), Inches(5.2), cd).chart
style_chart(ch, [RGBColor(0x9E, 0xC5, 0xF0), BLUE])
ch.has_legend, ch.legend.position, ch.legend.include_in_layout = True, XL_LEGEND_POSITION.TOP, False
ch.value_axis.has_title = True
ch.value_axis.axis_title.text_frame.text = "Test F1 (Fail)"
stat(s, 8.6, 1.6, 4.2, f"{mA.loc[RF,'f1_fail']:.2f} / {mA.loc[MLP,'f1_fail']:.2f}", "Scenario A F1: RF / MLP (dummy " + f"{mA.loc[DS,'f1_fail']:.2f})")
stat(s, 8.6, 3.2, 4.2, f"{mA.loc[RF,'recall_fail']:.0%}", "of failing students found early (RF and MLP)", color=ORANGE)
stat(s, 8.6, 4.8, 4.2, f"{mB.loc[RULE,'f1_fail']:.2f}", f"F1 of the rule G2 < 10 (RF {mB.loc[RF,'f1_fail']:.2f}, MLP {mB.loc[MLP,'f1_fail']:.2f})")
footer(s, 7)
notes(s, f"Early prediction works better than chance but is weak: about half of failing students are found, and logistic regression "
         f"is as good as both models. With grades, F1 rises to {mB.loc[RF,'f1_fail']:.2f} for RF and {mB.loc[MLP,'f1_fail']:.2f} for the MLP, "
         f"but the one-line rule G2 below 10 already reaches {mB.loc[RULE,'f1_fail']:.2f}. So grades carry almost all the signal.")

# ---------------------------------------------------------------- 8 Comparison
s = prs.slides.add_slide(BLANK)
title(s, "RF vs MLP: no universal winner")
picture(s, "repeated_por_A_early.png", 0.6, 1.45, w=6.4)


def wins(sc):
    d = rep[rep["scenario"] == sc].pivot(index="split_seed", columns="model", values="f1_fail")
    return int((d[RF] > d[MLP]).sum()), int((d[RF] < d[MLP]).sum()), len(d)


def rs(sc, m, metric="f1_fail"):
    return rep[(rep["scenario"] == sc) & (rep["model"] == m)][metric].mean()


wa, la, n = wins("A_early")
wb, lb, _ = wins("B_later")
bullets(s, 7.3, 1.5, 5.5, 5.3, [
    ("Paired difference RF − MLP (F1): ", f"A {diff(pA, RF, MLP, 'f1_fail')}; B {diff(pB, RF, MLP, 'f1_fail')}"),
    ("In B, ", f"both find the same {int(mB.loc[RF,'tp'])}/20 failing students; MLP has {int(mB.loc[RF,'fp']-mB.loc[MLP,'fp'])} fewer false alarms"),
    ("Across 10 re-tuned splits: ", f"RF > MLP in {wa}/{n} (A) and {wb}/{n} (B); mean F1 RF {rs('A_early', RF):.2f} vs MLP {rs('A_early', MLP):.2f} (A)"),
    ("Ranking: ", f"RF ROC-AUC {mA.loc[RF,'roc_auc']:.2f} vs MLP {mA.loc[MLP,'roc_auc']:.2f} in A"),
    ("Cost: ", f"RF search {mA.loc[RF,'search_time_s']:.0f} s vs MLP {mA.loc[MLP,'search_time_s']:.0f} s; both < 20 ms to score 130 students"),
    ("Verdict: ", "MLP best on the held-out split; RF ahead on average over resplits and more stable (p ≈ 0.11); on Math RF, LR and rule competitive"),
], size=14)
footer(s, 8)
notes(s, "This is the key slide. On the main split the MLP looks better in Scenario B, but only by a few false alarms, and in "
         "Scenario A they are tied. When I repeat everything on ten new random splits, Random Forest wins eight times out of ten in "
         "both scenarios and varies less. That is a consistent tendency, but with ten splits it is not statistically conclusive, "
         "and logistic regression does as well as Random Forest. On Mathematics, Random Forest, logistic regression and the rule are "
         "competitive. So neither algorithm is universally better: the MLP wins this test split, Random Forest is the more stable.")

# ---------------------------------------------------------------- 9 Explainability, ethics, limitations
s = prs.slides.add_slide(BLANK)
title(s, "Explainability, ethics and limitations")
picture(s, "importance_por_A_early.png", 0.5, 1.4, w=7.0)
iA = importance("por", "A_early", RF)
text(s, 0.6, 5.0, 6.9, 1.8, [("Early drivers (RF): ", ", ".join(iA["feature"].head(4)) + ". "),
                             ("With grades: ", "G2 and G1 dominate both models. "),
                             ("Agreement RF vs MLP: ", f"weak (Spearman ρ = {agreement('por', 'A_early'):.2f}). Associations, not causes.")],
     size=13)
bullets(s, 7.8, 1.5, 5.0, 5.3, [
    ("Decision support only: ", "human review; never to exclude or label students"),
    ("Fairness: ", "subgroup recall/FPR by sex, address, school – groups too small to certify fairness"),
    ("Privacy: ", "minors' sensitive data; raw CSVs not in Git; no re-identification"),
    ("Validity: ", "2 Portuguese schools, 2005–06 → not transferable to Saudi context without local data"),
    ("Statistics: ", "20 failing test students → wide CIs"),
], size=14)
footer(s, 9)
notes(s, "Early on, past failures and the school attended matter most; with grades, G2 and G1 dominate. These are associations, "
         "not causes. Ethically, this can only be a decision-support tool with a teacher in the loop. My fairness check is "
         "under-powered, so I make no fairness claim, and the data come from Portugal in 2005, not from Saudi schools.")

# ---------------------------------------------------------------- 10 Conclusion
s = prs.slides.add_slide(BLANK)
bg = s.background.fill
bg.solid()
bg.fore_color.rgb = NAVY
text(s, 0.8, 0.5, 11.7, 0.8, "Conclusion and future work", size=32, color=WHITE, font=HEAD, bold=True)
bullets(s, 0.8, 1.5, 6.2, 5.0, [
    ("RQ1: ", "AI beats chance early, but finds only about half of failing students"),
    ("RQ2: ", "No universal winner: MLP best on the held-out split, RF more stable over 10 resplits; LR ≈ both"),
    ("RQ3: ", "past failures & school early; G2/G1 later"),
    ("RQ4: ", "human oversight, privacy and local validation are prerequisites"),
], size=16, color=WHITE)
bullets(s, 7.3, 1.5, 5.4, 5.0, [
    "Larger, local data with ethics approval",
    "Engagement data collected during the term",
    "Cost-sensitive thresholds and calibration",
    "Nested CV and a powered fairness audit",
    ("Code: ", "github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction"),
], size=16, color=WHITE)
footer(s, 10)
for shp in s.shapes:
    if shp.has_text_frame:
        for p in shp.text_frame.paragraphs:
            for r in p.runs:
                if r.font.color and r.font.color.rgb == MUTED:
                    r.font.color.rgb = RGBColor(0xC9, 0xDB, 0xEE)
notes(s, "To conclude: AI can help flag students early, but with this kind of data it finds about half of them, and a Random Forest "
         "is not universally better than a neural network or than a simple logistic regression: the winner depends on the split and the subject. The practical message is to use simple, "
         "transparent models with teachers in the loop, and to invest in better and local data. Thank you; I am happy to take questions.")

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print("saved", OUT)
