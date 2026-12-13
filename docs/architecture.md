# System Architecture and Pipeline Diagrams

All diagrams are Mermaid source (render on GitHub or at https://mermaid.live). They describe the code exactly as implemented in `src/`.

## 1. System architecture (modules and data flow)

```mermaid
flowchart LR
    CFG[config/experiment_config.json<br/>seed, split, CV, search budgets] --> MAIN
    RAW[(data/raw/*.csv<br/>UCI, SHA-256 pinned)] --> DL[data_loader.py<br/>checksum, schema & range validation,<br/>target fail = G3 &lt; 10]
    DL --> MAIN[main.py<br/>experiment orchestrator]
    MAIN --> PRE[preprocessing.py<br/>ColumnTransformer]
    MAIN --> M0[baseline.py<br/>Dummy x2, Rule, LogReg]
    MAIN --> M1[random_forest.py]
    MAIN --> M2[neural_network.py<br/>WeightedMLPClassifier]
    PRE --- M0 & M1 & M2
    MAIN --> EV[evaluation.py<br/>metrics, bootstrap CIs,<br/>paired bootstrap, timing]
    MAIN --> XAI[explainability.py<br/>permutation importance]
    MAIN --> FAIR[fairness.py<br/>subgroup slicing]
    MAIN --> OV[overlap.py<br/>por/mat student overlap]
    MAIN --> PL[plots.py]
    EV & XAI & FAIR & OV --> MET[(results/metrics/*.csv, *.json)]
    PL --> FIG[(results/figures/*.png)]
    MAIN --> LOG[(results/experiment_logs/)]
```

## 2. Machine-learning pipeline (one dataset x one scenario)

```mermaid
flowchart TD
    A[Load CSV + verify SHA-256 + validate schema] --> B[Build target: fail = 1 if G3 &lt; 10]
    B --> C{Scenario}
    C -- A early --> D1[Drop G1, G2, G3]
    C -- B later --> D2[Drop G3 only]
    D1 & D2 --> E[Stratified 80/20 split, seed 42]
    E --> TR[Training set 80%]
    E --> TE[Test set 20%<br/>locked until model selection ends]
    TR --> F[RandomizedSearchCV<br/>5-fold stratified CV, scoring = F1 Fail<br/>preprocessing re-fitted inside every fold]
    F --> G[Refit best configuration on full training set]
    G --> H[Score test set once: predict_proba, threshold 0.5]
    TE --> H
    H --> I[Metrics + 2000x bootstrap 95% CI]
    H --> J[Paired bootstrap RF vs MLP vs baselines]
    H --> K[Permutation importance on test set]
    H --> L[Subgroup fairness slicing]
    H --> M[Error analysis FN / FP profiles]
```

## 3. Preprocessing flowchart

```mermaid
flowchart LR
    X[Raw feature frame] --> S{column dtype}
    S -- numeric / ordinal<br/>age, Medu, ..., absences, G1, G2 --> N{model}
    N -- LogReg, MLP --> SC[StandardScaler<br/>fit on training fold only]
    N -- RF, Dummy --> PT[passthrough]
    S -- nominal / binary<br/>school, sex, Mjob, ... --> OH[OneHotEncoder<br/>drop='if_binary', handle_unknown='ignore']
    SC & PT & OH --> Z[Design matrix -> classifier]
```

No imputation is needed (no missing values), no resampling is used (class imbalance is handled by `class_weight`, which is a tuned hyperparameter for LogReg, RF and MLP alike), and no feature selection is performed (only 30–32 inputs).

## 4. Experimental design

```mermaid
flowchart TD
    D[(Portuguese n=649<br/>primary)] --> SA[Scenario A: early]
    D --> SB[Scenario B: later-stage]
    R[(Mathematics n=395<br/>replication, not merged)] --> RA[Scenario A]
    R --> RB[Scenario B]
    SA & SB & RA & RB --> P[Identical protocol:<br/>same split seed, folds, search budget,<br/>metrics, threshold]
    P --> MODELS[6 models: Dummy majority, Dummy stratified,<br/>Rule, Logistic Regression, Random Forest, MLP]
    SA & SB --> REP[Repeated-split study:<br/>10 new seeds, full re-tuning n_iter=10]
```

## 5. Model comparison workflow

```mermaid
flowchart LR
    T[Test predictions of all models<br/>on the same students] --> M1[Point metrics:<br/>F1 Fail, recall, precision,<br/>balanced accuracy, ROC-AUC, PR-AUC]
    T --> M2[Bootstrap 95% CIs per model]
    T --> M3[Paired bootstrap differences<br/>RF - MLP, RF - Rule, ...]
    CV[5-fold CV scores of selected configs] --> M4[Generalisation gap:<br/>CV train vs CV validation vs test]
    RS[Repeated splits x10] --> M5[Between-split variability]
    M1 & M2 & M3 & M4 & M5 --> V[Evidence-based verdict<br/>no winner assumed a priori]
```
