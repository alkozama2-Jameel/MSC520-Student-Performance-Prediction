"""Build the technical report (DOCX) from the executed results.

Usage: python docs/build/build_report.py   ->  report/Final_Technical_Report.docx
Convert to PDF with LibreOffice:
    soffice --headless --convert-to pdf --outdir report report/Final_Technical_Report.docx
Every number in tables and most numbers in the prose are read from results/.
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_access import (DM, DS, FIG, LR, MLP, ORDER, RF, ROOT, RULE, agreement, ci, diff,  # noqa: E402
                            env, errors, excludes_zero, f3, fairness, importance, metrics, paired,
                            profile, repeated)

OUT = ROOT / "report" / "Final_Technical_Report.docx"
FONT = "Calibri"

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2.3))

styles = doc.styles
styles["Normal"].font.name = FONT
styles["Normal"].font.size = Pt(11)
styles["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
styles["Normal"].paragraph_format.space_after = Pt(5)
styles["Normal"].paragraph_format.line_spacing = 1.12
for lvl, size in ((1, 14), (2, 12)):
    st = styles[f"Heading {lvl}"]
    st.font.name, st.font.size, st.font.bold = FONT, Pt(size), True
    st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    st.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
    st.element.rPr.rFonts.set(qn("w:hAnsiTheme"), "")
    st.paragraph_format.space_before = Pt(10 if lvl == 1 else 7)
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.keep_with_next = True

fig_no = [0]
tab_no = [0]


def para(text: str = "", bold_lead: str | None = None, italic=False, align=None, size=None):
    p = doc.add_paragraph()
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
    r = p.add_run(text)
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        if isinstance(it, tuple):
            r = p.add_run(it[0])
            r.bold = True
            p.add_run(it[1])
        else:
            p.add_run(it)
        p.paragraph_format.space_after = Pt(2)


def h1(t):
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def figure(name: str, caption: str, width_cm: float = 15.5):
    fig_no[0] += 1
    doc.add_picture(str(FIG / name), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    p = doc.add_paragraph()
    r = p.add_run(f"Figure {fig_no[0]}. ")
    r.bold = True
    r.font.size = Pt(9.5)
    r2 = p.add_run(caption)
    r2.font.size = Pt(9.5)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return fig_no[0]


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def table(header, rows, caption, widths=None, font=8.5):
    tab_no[0] += 1
    p = doc.add_paragraph()
    r = p.add_run(f"Table {tab_no[0]}. ")
    r.bold = True
    r.font.size = Pt(9.5)
    r2 = p.add_run(caption)
    r2.font.size = Pt(9.5)
    p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        run = c.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(font)
        shade(c, "DCE6F1")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(font)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return tab_no[0]


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ----------------------------------------------------------------- data
P = profile()
mA, mB = metrics("por", "A_early"), metrics("por", "B_later")
xA, xB = metrics("mat", "A_early"), metrics("mat", "B_later")
pA, pB = paired("por", "A_early"), paired("por", "B_later")
qA, qB = paired("mat", "A_early"), paired("mat", "B_later")
rep = repeated("por")
E = env()
ov = P["overlap_por_mat"]


def rep_stats(sc, model, metric="f1_fail"):
    s = rep[(rep["scenario"] == sc) & (rep["model"] == model)][metric]
    return s.mean(), s.std(), s.min(), s.max()


def rep_pair(sc, a, b, metric="f1_fail"):
    from scipy.stats import binomtest
    d = rep[rep["scenario"] == sc].pivot(index="split_seed", columns="model", values=metric)
    delta = d[a] - d[b]
    wins = int((delta > 0).sum())
    n = int((delta != 0).sum())
    return delta.mean(), delta.std(), wins, n, binomtest(wins, n, 0.5).pvalue


def rep_wins(sc, a, b, metric="f1_fail"):
    d = rep[rep["scenario"] == sc].pivot(index="split_seed", columns="model", values=metric)
    return int((d[a] > d[b]).sum()), int((d[a] < d[b]).sum()), len(d)


# ================================================================ TITLE PAGE
for _ in range(3):
    doc.add_paragraph()
para("Fahad Bin Sultan University", align=WD_ALIGN_PARAGRAPH.CENTER, size=14).runs[0].bold = True
para("College of Computing – Master of Computer Science", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
para("MSC 520 – Artificial Intelligence – Fall 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
doc.add_paragraph()
t = para("AI-Based Student Academic Performance Prediction: A Comparative Evaluation of "
         "Random Forest and Artificial Neural Networks for Early and Later-Stage "
         "Identification of At-Risk Students", align=WD_ALIGN_PARAGRAPH.CENTER, size=18)
t.runs[0].bold = True
doc.add_paragraph()
para("Individual Technical Report", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
doc.add_paragraph()
for line in ("Student: Jameel Salem Hamed Albalawi",
             "Instructor: Dr. Mohammad A. Mezher", "Submission date: December 2026",
             "Repository: github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction (branch development-v2 / tag v2.0.0)"):
    para(line, align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
doc.add_paragraph()
para("Declaration: This is individual work. Generative-AI assistance was used and is disclosed in "
     "Appendix C and in AI_DISCLOSURE.md. All reported results were produced by the code in the "
     "repository.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
page_break()

# ================================================================ ABSTRACT
h1("Abstract")
para(
    "Identifying students at risk of failing early enough to intervene is a practical problem for schools. "
    "This project builds a reproducible machine-learning pipeline that predicts whether a secondary-school "
    "student will fail a subject (final grade below 10/20) using the public UCI Student Performance dataset, "
    f"with the Portuguese-language course (n = {P['por']['n_rows']}, {P['por']['fail_rate']:.1%} failing) as the "
    f"primary experiment and Mathematics (n = {P['mat']['n_rows']}, {P['mat']['fail_rate']:.1%} failing) as a replication. "
    "A Random Forest (RF) and a multilayer perceptron (MLP) are compared with two dummy classifiers, a one-rule "
    "teacher heuristic and logistic regression, under an identical protocol: a stratified 80/20 split, "
    "five-fold cross-validated randomised hyperparameter search on the training data only, F1 for the Fail class as "
    "the primary metric, bootstrap confidence intervals, paired model comparisons and a ten-seed repeated-split study. "
    f"In early prediction without grades (Scenario A), RF and MLP reached test F1 of {f3(mA.loc[RF,'f1_fail'])} and "
    f"{f3(mA.loc[MLP,'f1_fail'])} (stratified dummy {f3(mA.loc[DS,'f1_fail'])}); they clearly beat chance but were "
    "statistically indistinguishable from each other and from logistic regression, and roughly half of the failing "
    "students were still missed. "
    f"With first- and second-period grades (Scenario B), F1 rose to {f3(mB.loc[RF,'f1_fail'])} (RF) and "
    f"{f3(mB.loc[MLP,'f1_fail'])} (MLP), but the simple rule \"G2 < 10\" already achieved {f3(mB.loc[RULE,'f1_fail'])}. "
    "On the held-out Portuguese test split the MLP had the highest F1 in both scenarios, although its margin over RF was "
    "within bootstrap uncertainty in Scenario A; over ten re-tuned random splits, by contrast, RF had the higher F1 in 8 of 10 "
    "splits and was more stable, and on the Mathematics replication RF, logistic regression and the rule were at least as "
    "good as the MLP. Neither algorithm is universally superior. Permutation importance identified past failures and school "
    "as the main early signals and G2/G1 as dominant later; a sensitivity run without absences checked a possible "
    "temporal-leakage source. The system is positioned strictly as a decision-support prototype. Fairness "
    "slicing, privacy, licensing and validity limits are discussed.")
para("Random forest; neural network; educational data mining; at-risk students; early warning; "
     "class imbalance; explainable AI; fairness.", bold_lead="Keywords: ")

# ================================================================ 1 INTRODUCTION
h1("1. Introduction")
para(
    "Academic failure has costs for students (repeated years, disengagement, drop-out) and for schools. Teachers "
    "usually recognise struggling students once grades are already low, when there is little time left to help. "
    "Educational data mining (EDM) studies whether routinely collected data can flag risk earlier "
    "(Romero & Ventura, 2020). Prediction of student performance is one of the most frequently studied EDM tasks, "
    "yet systematic reviews report heterogeneous targets, weak baselines, a reliance on accuracy, and limited "
    "attention to reproducibility and bias (Hellas et al., 2018; Albreiki et al., 2021).")
para(
    "From the perspective of the course, the task is a supervised learning problem for a rational agent that must act "
    "under uncertainty (Russell & Norvig, 2021): the model outputs a probability of failure (Chapter 5, uncertainty), "
    "and a decision threshold turns it into an alert. The one-rule baseline used here is a propositional rule "
    "(Chapter 3, knowledge representation) of the kind a knowledge engineer would elicit from a teacher (Chapter 4); "
    "comparing it with learned models makes explicit what data-driven learning adds over hand-written knowledge. "
    "Search (Chapter 2) appears in the form of hyperparameter search over a configuration space. Bayesian networks "
    "(Chapter 6) were considered but not used, because the objective is predictive comparison of RF and ANN rather "
    "than modelling a causal dependency structure, for which the observational data would not be sufficient.")

# ================================================================ 2 PROBLEM / RQ / OBJECTIVES
h1("2. Problem Statement, Research Questions and Objectives")
para(
    "Given the information available about a student at a defined point in the school year, predict whether the "
    "student's final grade G3 will be below the pass mark of 10 on the Portuguese 0–20 scale. Failure is the "
    "positive class because a missed at-risk student (false negative) forfeits the chance of support, whereas a false "
    "alarm costs a teacher's time. Two prediction times are distinguished: Scenario A (early) uses only demographic, "
    "family and school attributes; Scenario B (later-stage) also uses the first- and second-period grades G1 and G2, "
    "which exist before G3 is awarded. G3 itself is never an input.")
bullets([
    ("RQ1. ", "How effectively can RF and an ANN (MLP) predict failure on real school data compared with meaningful baselines?"),
    ("RQ2. ", "Which algorithm shows better predictive performance, generalisation, computational efficiency and stability under one consistent protocol, and is the difference larger than sampling uncertainty?"),
    ("RQ3. ", "Which variables contribute most to the predictions, and do the two models agree?"),
    ("RQ4. ", "What fairness, privacy, ethical and validity limitations arise?"),
])
para("Objectives: (O1) build a reproducible, leakage-safe pipeline; (O2) implement and tune RF and MLP; "
     "(O3) establish dummy, rule and logistic-regression baselines; (O4) evaluate with imbalance-aware metrics and "
     "uncertainty estimates; (O5) compare accuracy, stability and cost; (O6) explain predictions; (O7) audit subgroup "
     "error rates and document ethical limits.")
para("Success criteria were fixed before running the experiments: (S1) each principal model's test F1 (Fail) "
     "exceeds the stratified dummy, with the 95 % CI lower bound above the dummy's point estimate; (S2) one model is "
     "called better only if the paired-bootstrap CI of the difference excludes zero and the repeated-split study agrees; "
     "(S3) in Scenario B, learned models are called useful only if they beat the rule G2 < 10; (S4) every reported "
     "number is traceable to an output file.")
para("Scope and assumptions: one public dataset from two Portuguese schools (2005–06); binary target; "
     "CPU-only, small models; no deployment. The contribution is a rigorous, reproducible re-evaluation, not a new "
     "algorithm, and no further novelty is claimed.")

# ================================================================ 3 RELATED WORK
h1("3. Related Work")
para(
    "Cortez and Silva (2008) introduced the dataset and compared decision trees, RF, neural networks and support "
    "vector machines with a naive predictor, using 20 runs of 10-fold cross-validation. For binary pass/fail they "
    "reported accuracies around 90 % when G1 and G2 were available and 67–85 % without grades; tree-based models "
    "generally outperformed neural networks, and for Mathematics with both period grades the naive predictor was best. "
    "Their evaluation relied on accuracy and did not report failure-class recall or F1, a held-out test set, or "
    "subgroup performance. Yağcı (2022) compared RF, neural networks and four other learners on 1,854 Turkish university "
    "students using midterm grades and found RF and the neural network tied (74.6 % accuracy, AUC 0.860 vs 0.863). "
    "Reviews (Hellas et al., 2018; Albreiki et al., 2021; Romero & Ventura, 2020) confirm that prior grades dominate, that "
    "class imbalance is common and that reporting is often not reproducible.")
para(
    "Beyond education, large benchmarks show that tree ensembles remain at least as strong as deep networks on "
    "medium-sized tabular data, partly because networks are sensitive to uninformative features "
    "(Grinsztajn et al., 2022; Shwartz-Ziv & Armon, 2022). This gives a prior expectation, not a conclusion: it is tested "
    "here. Methodologically, the project follows guidance on leakage (Kaufman et al., 2012), on precision-recall "
    "analysis under imbalance (Saito & Rehmsmeier, 2015), on the bias of impurity-based RF importance "
    "(Strobl et al., 2007) and model-agnostic permutation importance (Fisher et al., 2019), and on fairness slicing "
    "of student models (Gardner et al., 2019; Baker & Hawn, 2022). A comparison matrix of the reviewed studies is in "
    "docs/literature_review.md.")
para(
    "Research gap. Few studies on this dataset (i) treat failure as the positive class and report F1/recall with "
    "confidence intervals on an untouched test set, (ii) separate early from grade-based prediction under one "
    "protocol, (iii) benchmark against a transparent teacher rule and logistic regression, and (iv) audit subgroup "
    "error rates. This project addresses that combination.")

# ================================================================ 4 DATA
h1("4. Dataset and Preprocessing")
para(
    f"The UCI Student Performance dataset (Cortez, 2008; DOI 10.24432/C5TG7T; CC BY 4.0) contains questionnaire and "
    f"school-report data from two public secondary schools in Portugal (2005–06). Each subject file has 33 attributes: "
    f"16 numeric/ordinal (e.g., age, parents' education, study time, past failures, absences, G1, G2, G3) and 17 "
    f"binary/nominal (e.g., school, sex, address, parents' jobs, extra support, higher-education aspiration). "
    f"Validation confirmed no missing values and no duplicate rows. The Portuguese file has {P['por']['fail_count']} "
    f"failing students out of {P['por']['n_rows']} ({P['por']['fail_rate']:.1%}); Mathematics has "
    f"{P['mat']['fail_count']}/{P['mat']['n_rows']} ({P['mat']['fail_rate']:.1%}). "
    f"{P['por']['g3_zero_count']} Portuguese and {P['mat']['g3_zero_count']} Mathematics students have G3 = 0, "
    "most plausibly students who did not sit the final assessment; they are kept because an early-warning system "
    "must detect exactly such cases.")
figure("class_distribution.png", "Target class distribution by subject (Pass: G3 ≥ 10; Fail: G3 < 10).", 11)
para(
    f"Overlap. The files share no student identifier. Matching on the 13 demographic attributes used by the data "
    f"authors' merge script yields {ov['matched_pairs']} matched pairs, consistent with the note in the dataset documentation (student.txt) that 382 students belong to both files. "
    f"The pass/fail outcome agrees for only {ov['matched_fail_agreement']:.0%} of matched pairs, so the two outcomes "
    "are related but distinct. The files are never merged; the Mathematics run is a replication on a different outcome "
    "for largely the same students, not an independent external validation.")
para(
    "Target and leakage. fail = 1 if G3 < 10. G3 and anything derived from it are excluded by code (with an assertion), "
    "and the exclusion is covered by automated tests. G1 and G2 correlate strongly with G3 (Appendix A plots G2 against G3), which is why they are confined to Scenario B and why Scenario B answers a different, later question.")
para(
    "Preprocessing. Nominal and binary columns are one-hot encoded (binary columns to a single indicator); numeric "
    "columns are standardised for logistic regression and the MLP and left unscaled for RF, whose splits are invariant "
    "to monotone transforms. All transformations live inside a scikit-learn Pipeline, so they are re-fitted inside "
    "each cross-validation fold and on the training split only. No imputation, feature selection or resampling is "
    "needed or used; imbalance is handled through class weighting, which is tuned rather than imposed.")

# ================================================================ 5 METHODS
h1("5. Methodology and Models")
h2("5.1 Baselines")
para(
    "Four baselines make the comparison meaningful. A majority-class dummy shows the accuracy trap (it scores "
    f"{mA.loc[DM,'accuracy']:.1%} accuracy on the Portuguese test set while finding no failing student). A stratified dummy, which "
    "predicts at the class prior, gives chance-level F1. A one-rule baseline encodes what a teacher could do without "
    "any model: in Scenario A, \"at least one past class failure → at risk\"; in Scenario B, \"G2 < 10 → at risk\" "
    "(analogous to the naive predictor of Cortez & Silva, 2008). L2-regularised logistic regression is the standard "
    "simple learned model; if RF and MLP cannot beat it, their extra complexity is not justified.")
h2("5.2 Random Forest")
para(
    "A random forest (Breiman, 2001) averages B decision trees, each grown on a bootstrap sample of the training data, "
    "with only a random subset of m features considered at each split. For input x, the predicted failure probability is "
    "p̂(x) = (1/B) Σ_b p_b(x), where p_b is the class proportion in the leaf reached in tree b. Bagging reduces variance; "
    "random feature selection de-correlates trees, which reduces variance further. Trees split by minimising Gini impurity "
    "G = 1 − Σ_k p_k². RF handles mixed feature types and non-linear interactions with little preprocessing, but large "
    "forests are harder to interpret and can over-fit small minority classes when leaves are very small. The search "
    "space covered n_estimators ∈ {100, 200, 300, 500}, max_depth ∈ {None, 4, 6, 8, 12, 16}, min_samples_split ∈ [2, 20], "
    "min_samples_leaf ∈ [1, 10], max_features ∈ {sqrt, log2, 0.3, 0.5} and class_weight ∈ {None, balanced, balanced_subsample}.")
h2("5.3 Artificial Neural Network (Multilayer Perceptron)")
para(
    "The MLP maps the standardised input vector x through hidden layers h^(l) = φ(W^(l) h^(l−1) + b^(l)), with "
    "φ ∈ {ReLU, tanh}, to an output unit ŷ = σ(wᵀh^(L) + b) giving the failure probability. Training minimises the "
    "(optionally class-weighted) binary cross-entropy L = −Σ_i w_i [y_i log ŷ_i + (1−y_i) log(1−ŷ_i)] + α‖W‖² by "
    "back-propagation of gradients (Rumelhart et al., 1986) with the Adam optimiser (Kingma & Ba, 2015). Early stopping "
    "on a 15 % internal validation split (patience 20 epochs, maximum 500) and the L2 penalty α control over-fitting. "
    "With about 520 training rows, architectures were deliberately shallow: hidden layers ∈ {(8), (16), (32), (64), "
    "(16, 8), (32, 16), (64, 32)}, α ∈ [10⁻⁵, 1] (log-uniform), learning rate ∈ [10⁻⁴, 10⁻²], batch size ∈ {16, 32, 64}. "
    "Because scikit-learn's MLPClassifier has no class_weight option, a small wrapper converts class_weight ∈ {None, "
    "balanced} into per-sample weights so that RF, MLP and logistic regression receive the same imbalance options.")
h2("5.4 Evaluation metrics")
para(
    "With TP, FP, FN, TN counted for the Fail class: precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2·precision·recall/"
    "(precision+recall); specificity = TN/(TN+FP); balanced accuracy = (recall + specificity)/2; macro-F1 averages F1 "
    "over both classes. ROC-AUC is the probability that a random failing student receives a higher score than a random "
    "passing one; PR-AUC (average precision) summarises the precision-recall curve and, unlike ROC-AUC, reflects the low "
    "prevalence (Saito & Rehmsmeier, 2015). F1 for the Fail class is the primary metric because it rewards finding "
    "failing students (recall) while penalising indiscriminate alerts (precision); recall is reported alongside because "
    "a missed student is the costlier error. Accuracy is reported only to show why it misleads.")

# ================================================================ 6 SYSTEM DESIGN / IMPLEMENTATION
h1("6. System Design and Implementation")
para(
    "The system is a Python package (src/) with one module per responsibility: config (JSON experiment configuration), "
    "data_loader (SHA-256 verification, schema and range validation, target construction, leakage guard), preprocessing, "
    "baseline, random_forest, neural_network, evaluation (metrics, bootstrap, timing), explainability, fairness, overlap, "
    "plots and main (orchestration and logging). A single command, python -m src.main, reproduces every table and figure; "
    "outputs are written as CSV/JSON to results/metrics, PNG to results/figures and a timestamped log plus an environment "
    "snapshot to results/experiment_logs. Eleven pytest tests check data integrity, the absence of G3 (and of G1/G2 in "
    "Scenario A), that scaling statistics come from training data only, model interfaces and metric calculations. "
    "Table 1 summarises the pipeline; editable Mermaid sources for the architecture, preprocessing, experimental-design and "
    "comparison diagrams are in docs/architecture.md.")
# pipeline diagram as a simple table-like figure (text), to avoid external renderers
table(["Stage", "What happens", "Leakage control"], [
    ["1 Load", "Read CSV, verify SHA-256, validate 33-column schema and value ranges", "File version pinned"],
    ["2 Target", "fail = 1 if G3 < 10; drop G3 (and G1, G2 in Scenario A)", "Assertion + tests"],
    ["3 Split", "Stratified 80/20, seed 42 (Portuguese: 519 train / 130 test)", "Test set locked"],
    ["4 Tune", "RandomizedSearchCV, 5-fold stratified CV, scoring F1 (Fail)", "Preprocessing re-fitted per fold"],
    ["5 Refit", "Best configuration refitted on the whole training split", "No test data used"],
    ["6 Test", "Predict once at threshold 0.5; metrics + 2,000 bootstrap CIs", "Single use of test set"],
    ["7 Analyse", "Paired bootstrap, permutation importance, subgroup slicing, error profiles", "Same test students for all models"],
    ["8 Stability", "Repeat steps 3–6 with 10 new seeds, full re-tuning", "Independent of the main split"],
], "End-to-end pipeline implemented in src/main.py (identical for every model, dataset and scenario).",
    widths=[2.0, 9.0, 5.0])
para(
    f"Execution environment: Python {E['python']}, scikit-learn {E['scikit-learn']}, pandas {E['pandas']}, NumPy "
    f"{E['numpy']}, on Linux with {E['cpu_count']} CPU cores and no GPU. All random processes use seed 42 (seeds 100–109 "
    "for the repeated-split study).")

# ================================================================ 7 EXPERIMENTAL DESIGN
h1("7. Experimental Design")
para(
    "Each of the four experiments (two datasets × two scenarios) uses the same protocol. The training split is used for a "
    "randomised hyperparameter search (logistic regression 20 candidates, RF 40, MLP 40) with five-fold stratified "
    "cross-validation scored by F1 (Fail); the best configuration is refitted on the whole training split and applied "
    "once to the test split. Uncertainty is quantified in three complementary ways: (i) percentile bootstrap 95 % "
    "confidence intervals over 2,000 resamples of the test students (Efron & Tibshirani, 1993); (ii) paired bootstrap "
    "intervals for differences between two models evaluated on the same resampled students; and (iii) a repeated-split "
    "study in which the whole procedure (split, search with 10 candidates per model, refit, test) is repeated for ten new "
    "seeds on the Portuguese data. Training cost is measured as wall-clock search time (4 cores) and refit time; "
    "inference cost as the median time to score the test set over 20 repetitions. Explanations use permutation importance "
    "on the test set (30 repeats, scored by PR-AUC), permuting each original column as a unit so that RF and MLP are "
    "explained by the same method. Fairness is assessed by slicing test-set recall and false-positive rate by sex, "
    "address (urban/rural) and school, with Wilson 95 % intervals.")


# ================================================================ 8 RESULTS
SHORT = {DM: "Dummy-maj.", DS: "Dummy-strat.", RULE: "Rule", LR: "LogReg", RF: "RF", MLP: "MLP"}


def result_rows(m):
    rows = []
    for name in ORDER:
        r = m.loc[name]
        rows.append([SHORT[name], f"{r['f1_fail']:.3f} [{r['f1_fail_ci_low']:.2f}, {r['f1_fail_ci_high']:.2f}]",
                     f3(r["recall_fail"]), f3(r["precision_fail"]), f3(r["balanced_accuracy"]),
                     f3(r["roc_auc"]), f3(r["pr_auc"]), f3(r["accuracy"]),
                     f"{r['cv_f1_mean']:.3f} ± {r['cv_f1_std']:.3f}",
                     f"{int(r['tp'])}/{int(r['fn'])}/{int(r['fp'])}"])
    return rows


HDR = ["Model", "F1 Fail [95% CI]", "Recall", "Precision", "Bal. acc.", "ROC-AUC", "PR-AUC", "Accuracy",
       "CV F1 (mean ± sd)", "TP/FN/FP"]
W = [1.9, 2.9, 1.3, 1.4, 1.3, 1.4, 1.3, 1.4, 2.1, 1.6]

h1("8. Results and Baseline Comparison")
h2("8.1 Primary experiment: Portuguese, Scenario A (early prediction)")
table(HDR, result_rows(mA),
      f"Test-set results, Portuguese, Scenario A (no grades). RF = Random Forest; MLP = neural network; LogReg = logistic regression. Test set: {int(mA.loc[DM,'tp']+mA.loc[DM,'fn'])} failing / "
      f"{int(mA.loc[DM,'tn']+mA.loc[DM,'fp'])} passing students. CV = 5-fold cross-validation on the training split.",
      widths=W, font=7.5)
para(
    f"Without grades, all learned models clearly exceed chance: RF {ci(mA, RF, 'f1_fail')} and MLP "
    f"{ci(mA, MLP, 'f1_fail')} against {f3(mA.loc[DS,'f1_fail'])} for the stratified dummy, satisfying criterion S1. "
    f"However, they detect only {mA.loc[RF,'recall_fail']:.0%} (RF) and {mA.loc[MLP,'recall_fail']:.0%} (MLP) of failing "
    f"students, with precision near {mA.loc[RF,'precision_fail']:.2f}, and logistic regression is equally good "
    f"(F1 {f3(mA.loc[LR,'f1_fail'])}). The paired difference RF − MLP in F1 is {diff(pA, RF, MLP, 'f1_fail')}, i.e. no "
    f"detectable difference. RF ranks students best (ROC-AUC {ci(mA, RF, 'roc_auc')}; PR-AUC {f3(mA.loc[RF,'pr_auc'])} vs "
    f"{f3(mA.loc[MLP,'pr_auc'])} for MLP), and its PR-AUC advantage over the rule baseline is reliable "
    f"({diff(pA, RF, RULE, 'pr_auc')}), whereas its F1 advantage over the rule is not ({diff(pA, RF, RULE, 'f1_fail')}).")
figure("f1_comparison_por_A_early.png", "Test F1 for the Fail class with 95 % bootstrap CIs, Portuguese, Scenario A.", 12.5)

h2("8.2 Primary experiment: Portuguese, Scenario B (later-stage prediction)")
table(HDR, result_rows(mB), "Test-set results, Portuguese, Scenario B (with G1 and G2).", widths=W, font=7.5)
para(
    f"Adding G1 and G2 transforms the task: the rule \"G2 < 10\" alone reaches F1 {ci(mB, RULE, 'f1_fail')} with recall "
    f"{f3(mB.loc[RULE,'recall_fail'])}. The MLP obtains the highest test F1 ({ci(mB, MLP, 'f1_fail')}) and RF "
    f"{ci(mB, RF, 'f1_fail')}. The paired difference RF − MLP is {diff(pB, RF, MLP, 'f1_fail')}: on this test split the "
    f"MLP is better, but the two models find exactly the same {int(mB.loc[RF,'tp'])} failing students and differ only by "
    f"{int(mB.loc[RF,'fp'] - mB.loc[MLP,'fp'])} false alarms ({int(mB.loc[RF,'fp'])} vs {int(mB.loc[MLP,'fp'])}). Neither learned "
    f"model beats the rule on F1 (RF − rule {diff(pB, RF, RULE, 'f1_fail')}; MLP − rule {diff(pB, MLP, RULE, 'f1_fail')}), so "
    "criterion S3 is not met for F1 at the default threshold; both do rank students better than the rule "
    f"(PR-AUC RF − rule {diff(pB, RF, RULE, 'pr_auc')}), which matters if a school wants to choose its own alert threshold. "
    f"RF shows the clearest over-fitting: its mean CV training F1 is {f3(mB.loc[RF,'cv_train_f1_mean'])} against "
    f"{f3(mB.loc[RF,'cv_f1_mean'])} on validation folds and {f3(mB.loc[RF,'f1_fail'])} on the test set.")
figure("roc_pr_por_B_later.png", "ROC and precision-recall curves on the test set, Portuguese, Scenario B.", 15)
figure("scenario_comparison_por.png", "Early (A) versus later-stage (B) prediction: test F1 (Fail) per model, Portuguese.", 14)

h2("8.3 Stability across random splits")
ra = {m: rep_stats("A_early", m) for m in (RULE, LR, RF, MLP)}
rb = {m: rep_stats("B_later", m) for m in (RULE, LR, RF, MLP)}
table(["Model", "Scenario A: F1 mean ± sd (min–max)", "Scenario B: F1 mean ± sd (min–max)",
       "A: ROC-AUC mean", "B: ROC-AUC mean"],
      [[SHORT[m], f"{ra[m][0]:.3f} ± {ra[m][1]:.3f} ({ra[m][2]:.2f}–{ra[m][3]:.2f})",
        f"{rb[m][0]:.3f} ± {rb[m][1]:.3f} ({rb[m][2]:.2f}–{rb[m][3]:.2f})",
        f"{rep_stats('A_early', m, 'roc_auc')[0]:.3f}", f"{rep_stats('B_later', m, 'roc_auc')[0]:.3f}"]
       for m in (RULE, LR, RF, MLP)],
      "Repeated-split study, Portuguese: ten new stratified 80/20 splits (seeds 100–109), each with complete re-tuning.",
      widths=[3.2, 4.4, 4.4, 2.0, 2.0], font=8)
dA = rep_pair("A_early", RF, MLP)
dB = rep_pair("B_later", RF, MLP)
dAl = rep_pair("A_early", RF, LR)
para(
    f"Across ten independent splits with complete re-tuning, RF had higher test F1 than the MLP in {dA[2]} of {dA[3]} splits in "
    f"Scenario A (mean paired difference {dA[0]:+.3f}, sd {dA[1]:.3f}) and {dB[2]} of {dB[3]} in Scenario B ({dB[0]:+.3f}, sd "
    f"{dB[1]:.3f}); a two-sided sign test gives p = {dA[4]:.2f} in each scenario, so the tendency is consistent but not "
    f"statistically conclusive with ten splits. RF was also more stable (F1 sd {ra[RF][1]:.3f} vs {ra[MLP][1]:.3f} in A; "
    f"{rb[RF][1]:.3f} vs {rb[MLP][1]:.3f} in B) and had higher mean ROC-AUC. Logistic regression was close to RF "
    f"(RF − LR mean F1 difference {dAl[0]:+.3f} in A). In Scenario A the rule baseline's mean F1 ({ra[RULE][0]:.3f}) was "
    f"similar to RF's ({ra[RF][0]:.3f}), but RF found more failing students on average (recall "
    f"{rep_stats('A_early', RF, 'recall_fail')[0]:.2f} vs {rep_stats('A_early', RULE, 'recall_fail')[0]:.2f}) and ranked them far "
    f"better (ROC-AUC {rep_stats('A_early', RF, 'roc_auc')[0]:.2f} vs {rep_stats('A_early', RULE, 'roc_auc')[0]:.2f}). Two caveats "
    "apply: the repeated study used a smaller search budget (10 candidates per model), which may penalise the MLP's larger "
    "search space more than RF's; and the single-split Scenario B result (MLP ahead) illustrates how much one 130-student "
    "test set can mislead.")
figure("repeated_por_A_early.png", "Test F1 (Fail) over ten random splits with re-tuning, Portuguese, Scenario A.", 12.5)

h2("8.4 Replication: Mathematics")
table(["Model", "A: F1 Fail [95% CI]", "A: Recall", "A: ROC-AUC", "B: F1 Fail [95% CI]", "B: Recall", "B: ROC-AUC"],
      [[SHORT[m], f"{xA.loc[m,'f1_fail']:.3f} [{xA.loc[m,'f1_fail_ci_low']:.2f}, {xA.loc[m,'f1_fail_ci_high']:.2f}]",
        f3(xA.loc[m, "recall_fail"]), f3(xA.loc[m, "roc_auc"]),
        f"{xB.loc[m,'f1_fail']:.3f} [{xB.loc[m,'f1_fail_ci_low']:.2f}, {xB.loc[m,'f1_fail_ci_high']:.2f}]",
        f3(xB.loc[m, "recall_fail"]), f3(xB.loc[m, "roc_auc"])] for m in ORDER],
      f"Replication on Mathematics (n = {P['mat']['n_rows']}; test set {int(xA.loc[DM,'tp']+xA.loc[DM,'fn'])} failing / "
      f"{int(xA.loc[DM,'tn']+xA.loc[DM,'fp'])} passing), identical protocol.", widths=[3.2, 2.9, 1.4, 1.6, 2.9, 1.4, 1.6], font=8)
para(
    f"The replication reproduces the qualitative pattern. Early prediction is weak but above chance (RF "
    f"{f3(xA.loc[RF,'f1_fail'])}, MLP {f3(xA.loc[MLP,'f1_fail'])}, LR {f3(xA.loc[LR,'f1_fail'])}, stratified dummy "
    f"{f3(xA.loc[DS,'f1_fail'])}); RF − MLP F1 = {diff(qA, RF, MLP, 'f1_fail')}. With grades, the rule G2 < 10 reaches "
    f"{f3(xB.loc[RULE,'f1_fail'])}, RF {f3(xB.loc[RF,'f1_fail'])} and MLP {f3(xB.loc[MLP,'f1_fail'])} "
    f"(RF − MLP {diff(qB, RF, MLP, 'f1_fail')}). As in the original study, the naive grade rule is as good as the learned "
    "models for Mathematics once G2 is known.")

SENS = ROOT / "results" / "metrics" / "sensitivity_A_early_no_absences_summary.json"
if SENS.exists():
    import json as _json
    sv = _json.loads(SENS.read_text())
    h2("8.5 Sensitivity check: early prediction without absences")
    para(
        "The absence count comes from the school report of the same year as G3, so at a true start-of-year prediction time "
        "it would not yet be known; Scenario A as defined above is therefore better described as \"early, before any grades\" "
        "than \"start of year\". To measure the effect, Scenario A was re-run with the identical protocol but without absences "
        "(src/sensitivity_absences.py). Test F1 (Fail) changed as follows: "
        + "; ".join(f"{dsn} – RF {mm.loc[RF,'f1_fail']:.3f} → {sv[ds][RF]['f1_fail']:.3f}, MLP {mm.loc[MLP,'f1_fail']:.3f} → "
                    f"{sv[ds][MLP]['f1_fail']:.3f}, ROC-AUC RF {mm.loc[RF,'roc_auc']:.3f} → {sv[ds][RF]['roc_auc']:.3f}"
                    for ds, dsn, mm in (("por", "Portuguese", mA), ("mat", "Mathematics", xA)))
        + ". For RF and logistic regression the changes stay within the original bootstrap intervals (on Portuguese RF even "
        "improved), so their early-prediction results do not depend on absences. The MLP on Mathematics deteriorated sharply "
        f"(ROC-AUC {xA.loc[MLP,'roc_auc']:.3f} → {sv['mat'][MLP]['roc_auc']:.3f}) although its selected configuration had the "
        "highest CV F1; because RF and logistic regression were barely affected, this more likely reflects the MLP's "
        "sensitivity to the configuration chosen on a small training set than information carried by absences, but one run "
        "cannot separate the two. The held-out ranking of RF and MLP also flips on Portuguese without absences, reinforcing "
        "that neither is universally better. A deployable early-warning model should use only absences recorded up to the "
        "prediction date.")
    h2("8.6 Computational cost")
else:
    h2("8.5 Computational cost")
table(["Model", "Search time (s)", "Refit time (s)", "Inference, 130 students (ms)"],
      [[m, f"{mA.loc[m,'search_time_s']:.1f}", f"{mA.loc[m,'refit_time_s']:.3f}", f"{mA.loc[m,'inference_time_ms']:.1f}"]
       for m in (LR, RF, MLP)],
      "Computational cost, Portuguese, Scenario A (4 CPU cores; timings vary by machine).", widths=[4, 3, 3, 4], font=8.5)
para(
    f"All models are cheap at this scale. RF is the most expensive to tune ({mA.loc[RF,'search_time_s']:.0f} s for 200 "
    f"fits) and to score ({mA.loc[RF,'inference_time_ms']:.0f} ms, because of {300} trees), the MLP is about "
    f"{mA.loc[RF,'search_time_s']/mA.loc[MLP,'search_time_s']:.1f}× faster to tune, and logistic regression is fastest. "
    "None of these costs would constrain a school-level deployment.")

# ================================================================ 9 EXPLAINABILITY
h1("9. Explainability")
iA_rf, iA_nn = importance("por", "A_early", RF), importance("por", "A_early", MLP)
iB_rf, iB_nn = importance("por", "B_later", RF), importance("por", "B_later", MLP)
figure("importance_por_A_early.png", "Permutation importance (mean drop in PR-AUC, ± sd over 30 repeats), Portuguese, Scenario A.", 15.5)
para(
    f"In Scenario A, RF relies mostly on {', '.join(iA_rf['feature'].head(4))} (past failures, school attended, "
    f"aspiration to higher education, guardian), while the MLP's top features are {', '.join(iA_nn['feature'].head(4))}. "
    f"The rank agreement between the two models across all features is weak (Spearman ρ = {agreement('por','A_early'):.2f}), "
    "and the MLP's importances are small and noisy, consistent with a model that spreads weight across many weak signals. "
    f"In Scenario B both models are dominated by G2 and G1 (RF: {iB_rf.loc[0,'importance_mean']:.2f} and "
    f"{iB_rf.loc[1,'importance_mean']:.2f}; MLP: {iB_nn.loc[0,'importance_mean']:.2f} and {iB_nn.loc[1,'importance_mean']:.2f} "
    "drop in PR-AUC), and every other feature contributes almost nothing, which explains why the single-rule baseline "
    "is so competitive. These are associations learned from observational data, not causes: for example, the "
    "importance of \"school\" reflects differences between two schools' populations and grading, and must not be read as "
    "an effect of the school. Importances computed on 20 failing test students are uncertain (see the error bars), and "
    "correlated features (e.g., parents' education and jobs; workday and weekend alcohol use) can share or mask importance. "
    "Impurity-based RF importances are saved for reference but not interpreted, because they are biased and computed on "
    "training data (Strobl et al., 2007).")

# ================================================================ 10 DISCUSSION & ERROR ANALYSIS
h1("10. Discussion and Error Analysis")
eA = errors("por", "A_early").set_index(["model", "outcome"])
para(
    "RQ1. Early prediction from background variables is possible but weak: the best models find about half of failing "
    "students while raising roughly two false alarms per true alert. With period grades, about 85–90 % of failing students "
    "are found, but this information arrives late in the year and a one-line rule captures most of it. "
    "RQ2. The evidence does not support a universal winner. On the held-out Portuguese test split the MLP has the highest "
    "F1 in both scenarios (negligibly in A; in B by five fewer false alarms, with identical failing students found). Across "
    "ten re-tuned resplits RF is ahead in most splits, by about 0.08 F1 on average, with lower variance and better ranking, "
    "which suggests the MLP's single-split advantage is split-specific; this tendency is not conclusive at conventional "
    "significance (sign test p ≈ 0.11). On Mathematics, RF, logistic regression and the rule are at least as good as the "
    "MLP. A defensible summary is that RF is the more stable of the two, the MLP can match or exceed it on a given split, "
    "and logistic regression is as good as either. This agrees with Cortez and Silva (2008) and with tabular benchmarks (Grinsztajn et al., 2022): on a few hundred "
    "students and about 30 coarse features, information content rather than model flexibility limits performance. RF "
    "over-fits its training folds visibly (CV training F1 near 1.0 in Scenario B) yet still generalises at least as well, "
    "as expected for an averaging ensemble; the MLP is cheaper to tune but harder to interpret and less stable in both "
    "scores and explanations.")
para(
    f"Error analysis (Portuguese, Scenario A). The {int(eA.loc[(RF,'FN'),'n'])} failing students missed by RF had on "
    f"average {eA.loc[(RF,'FN'),'mean_failures']:.1f} past failures, against {eA.loc[(RF,'TP'),'mean_failures']:.1f} for "
    f"those it caught; {eA.loc[(RF,'FN'),'share_G3_zero']:.0%} of the missed students ended with G3 = 0. In other words, the "
    "model mainly recognises students who have failed before and misses first-time failers and sudden drop-outs, whose "
    "background looks like that of passing students. False alarms were students with past failures "
    f"(mean {eA.loc[(RF,'FP'),'mean_failures']:.1f}) who passed narrowly (mean G3 {eA.loc[(RF,'FP'),'mean_G3']:.1f}); "
    "for an intervention programme these are arguably acceptable alerts. The consequences are asymmetric: a false "
    "negative withholds support from a student who needed it; a false positive costs staff time and risks stigmatising "
    "a student if alerts are handled carelessly. A school could lower the decision threshold to raise recall at the cost "
    "of precision; the precision-recall curves in Section 8.2 and Appendix A show the available trade-offs, and the choice is a policy decision.")
para(
    "Cross-validation versus test. CV F1 for the selected RF in Scenario A was higher than its test F1, as expected: "
    "selecting the best of 40 configurations on the same folds is optimistically biased, and a 130-student test set "
    "carries ±0.15 uncertainty in F1. Reporting the untouched test set with intervals, plus the repeated-split study, is "
    "therefore more honest than reporting the CV maximum.")

# ================================================================ 11 ETHICS
h1("11. Ethical Considerations")
fA = fairness("por", "A_early")
fsex = fA[(fA["model"] == RF) & (fA["attribute"] == "sex")].set_index("group")
fadd = fA[(fA["model"] == RF) & (fA["attribute"] == "address")].set_index("group")
fsch = fA[(fA["model"] == RF) & (fA["attribute"] == "school")].set_index("group")
para(
    "Purpose and human oversight. The system is an academic decision-support prototype. Its output should prompt a "
    "conversation and supportive measures, reviewed by a teacher or counsellor; it must not be used to stream, exclude, "
    "penalise or label students, or for any automated consequential decision.")
para(
    f"Fairness. Test-set slicing by sex for RF in Scenario A gives recall {fsex.loc['F','recall_tpr']:.2f} "
    f"(n_fail = {int(fsex.loc['F','n_fail'])}) for female and {fsex.loc['M','recall_tpr']:.2f} (n_fail = "
    f"{int(fsex.loc['M','n_fail'])}) for male students, with false-positive rates {fsex.loc['F','fpr']:.2f} and "
    f"{fsex.loc['M','fpr']:.2f}. Larger gaps appear by address and school: recall {fadd.loc['R','recall_tpr']:.2f} for rural vs "
    f"{fadd.loc['U','recall_tpr']:.2f} for urban students (n_fail = {int(fadd.loc['R','n_fail'])} and {int(fadd.loc['U','n_fail'])}), and "
    f"{fsch.loc['GP','recall_tpr']:.2f} at school GP vs {fsch.loc['MS','recall_tpr']:.2f} at MS, where the false-positive rate is also "
    f"higher ({fsch.loc['MS','fpr']:.2f} vs {fsch.loc['GP','fpr']:.2f}), i.e. MS students are flagged far more often in both directions. "
    "These gaps are worrying in direction (rural failing students are missed more often) but, with so few failing students per group, "
    "the Wilson intervals overlap and are very wide (results in "
    "results/metrics/fairness_*.csv), so no claim of fairness or unfairness can be made; the analysis demonstrates the "
    "procedure rather than certifying the model. The model also uses sensitive attributes (sex, age, alcohol use, "
    "relationships, family status, health). Removing them would not guarantee fairness, because proxies remain "
    "(Baker & Hawn, 2022); any real use would require a larger, local dataset and a pre-registered fairness audit "
    "(e.g., equal opportunity across groups; Gardner et al., 2019).")
para(
    "Privacy and data protection. The data describe minors and include sensitive attributes. They are anonymised but "
    "quasi-identifiable in combination (school, sex, age, address, parents' jobs), so the raw files are not committed "
    "to the repository, re-identification and linkage are prohibited, and a deployment would require consent, a lawful "
    "basis under the applicable law (for Saudi Arabia, the Personal Data Protection Law), data minimisation and access "
    "control. Licensing: the data are CC BY 4.0 and are attributed; the code is MIT-licensed.")
para(
    "Misuse and transparency. Risk scores can become self-fulfilling if they lower expectations. Teachers should see "
    "why a student is flagged (e.g., past failures, absences) and the model's error rates. Validity: the data come from "
    "two Portuguese schools in 2005–06; conclusions do not transfer to Saudi schools or universities without local "
    "re-training and validation.")

# ================================================================ 12 LIMITATIONS
h1("12. Limitations")
bullets([
    "Small samples: 130 (Portuguese) and 79 (Mathematics) test students, with 20 and 26 failures, give wide intervals; differences below about 0.1 in F1 cannot be resolved.",
    "Single context: two schools, one country, one school year, self-reported questionnaire data; no temporal or external validation. The Mathematics replication shares about 370 students with the primary data and is not independent.",
    "Coarse features: ordinal survey items and no behavioural or engagement data limit early prediction; the ceiling is set by information, not by the algorithm.",
    "Temporal availability: absences are recorded over the same school year as G3; a sensitivity run without them is reported in Section 8.5.",
    "Fixed 0.5 threshold and F1-based tuning; probability calibration was not optimised, and other cost trade-offs could change the ranking.",
    "Search budgets were modest (40 candidates) and the MLP family was restricted to shallow networks by design.",
    "Fairness analysis is under-powered and limited to three attributes; intersectional groups were not analysed.",
    "Data were obtained from byte-identical public mirrors because the UCI server was unreachable from the execution environment; the SHA-256 must be confirmed against the official download.",
])

# ================================================================ 13 CONCLUSION
h1("13. Conclusion and Future Work")
para(
    "A reproducible, leakage-safe pipeline was built and executed to compare Random Forest and a multilayer perceptron for "
    "predicting student failure. Both models clearly beat chance; in early prediction they rank students much better than a "
    "transparent rule, and once period grades are known the simple rule G2 < 10 is about as good on F1. Neither algorithm "
    "is universally better: the MLP achieved the highest held-out F1 on the Portuguese test split, whereas RF was ahead in "
    "8 of 10 re-tuned resplits, more stable and better at ranking, and on Mathematics RF, logistic regression and the rule "
    "were competitive. All differences are small relative to sampling noise, and both models are limited by the information "
    "in the data. For practice, the most useful "
    "contribution is early (Scenario A) screening, where models add information beyond a simple rule, provided it is used "
    "with human oversight. Future work: larger and local data (e.g., the Open University Learning Analytics dataset; "
    "Kuzilek et al., 2017, or institutional data with ethics approval), engagement features collected during the term, "
    "cost-sensitive threshold selection and calibration, nested cross-validation, and a properly powered fairness audit.")

# ================================================================ REFERENCES
page_break()
h1("References")
refs = (ROOT / "docs" / "literature_review.md").read_text(encoding="utf-8").split("## 4. References (APA 7)")[1]
refs = refs.split("> Note")[0]
for line in [ln.strip() for ln in refs.splitlines() if ln.strip()]:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-1.0)
    p.paragraph_format.space_after = Pt(4)
    parts = line.split("*")
    for i, part in enumerate(parts):
        r = p.add_run(part)
        r.italic = i % 2 == 1
        r.font.size = Pt(10)

# ================================================================ APPENDICES
page_break()
h1("Appendix A. Additional figures")
figure("g2_vs_g3_por.png", "Second-period grade G2 versus final grade G3 (Portuguese; jittered).", 9)
figure("confusion_por_A_early.png", "Confusion matrices on the test set, Portuguese, Scenario A.", 16)
figure("roc_pr_por_A_early.png", "ROC and precision-recall curves, Portuguese, Scenario A.", 15)
figure("confusion_por_B_later.png", "Confusion matrices on the test set, Portuguese, Scenario B.", 16)
figure("repeated_por_B_later.png", "Test F1 (Fail) over ten random splits, Portuguese, Scenario B.", 12.5)
figure("cv_folds_por_A_early.png", "Five-fold CV F1 of the selected configurations, Portuguese, Scenario A.", 12.5)
figure("importance_por_B_later.png", "Permutation importance, Portuguese, Scenario B.", 15.5)
figure("compute_time_por_A.png", "Computational cost, Portuguese, Scenario A.", 15)

h1("Appendix B. Selected hyperparameters")
rows = []
for ds, sc, m in (("por", "A_early", mA), ("por", "B_later", mB), ("mat", "A_early", xA), ("mat", "B_later", xB)):
    for name in (LR, RF, MLP):
        rows.append([f"{ds} / {sc}", name, m.loc[name, "best_params"].replace('"', "")])
table(["Experiment", "Model", "Selected configuration (5-fold CV, F1 Fail)"], rows,
      "Hyperparameters selected by randomised search (seed 42).", widths=[2.6, 3.4, 10.5], font=7.5)

h1("Appendix C. Generative-AI and external-material declaration")
para(
    "Generative AI was used in this project. Version 1.0.0 (November 2026) was prepared with help from ChatGPT for "
    "experimental design, code, report and slides, as stated in that release. Version 2.0.0 (December 2026) was developed "
    "with Claude (Anthropic, Opus 5.5 model, via Claude Code), which analysed the requirements, verified references, wrote "
    "and executed the code, produced the figures and drafted this report and the slides. All results come from executing "
    "the repository code; no result, reference or commit was fabricated. The student reviewed the methodology decisions "
    "(dataset, scenarios, repository policy) and is responsible for verifying and being able to explain all content. "
    "External material: UCI Student Performance data (CC BY 4.0); scikit-learn, NumPy, pandas, SciPy, Matplotlib, joblib, "
    "pytest; no pretrained models; no external code copied. Details: AI_DISCLOSURE.md.")

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print("saved", OUT)
