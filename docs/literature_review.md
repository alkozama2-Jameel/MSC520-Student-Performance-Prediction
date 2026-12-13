# Literature Review Matrix and Verified References

Verification status: every reference below was checked on 13 Dec 2026 against a publisher, indexing or repository page (authors, year, title, venue, volume/pages, DOI). "Findings" are summarised only where the source was read; the student must still read each paper before citing it.

## 1. Comparison matrix (empirical studies)

| # | Study | Objective | Data | Methods | Metrics | Main findings | Limitations | Relevance here |
|---|---|---|---|---|---|---|---|---|
| 1 | Cortez & Silva (2008) | Predict secondary-school grades | The same UCI data: 395 Math + 649 Portuguese students, 2 Portuguese schools, 2005-06 | DT, RF, NN, SVM, naive baseline (NV) | PCC (accuracy), RMSE; 20×10-fold CV | With G1/G2 accuracy ≈ 90 %; without grades 67-85 %. Tree models generally beat NN/SVM; for Math with G1+G2 the naive "last grade" rule was best | Accuracy only (no F1/recall for failing class); no held-out test set; no fairness analysis | Origin of data, target and scenario design; motivates our Rule baseline and F1/recall focus |
| 2 | Yağcı (2022) | Predict final-exam grade category | 1,854 Turkish university students; midterm grade, faculty, department | RF, NN, SVM, LR, NB, k-NN | Accuracy, AUC; 10-fold CV | RF and NN tied at 74.6 % accuracy (AUC 0.860 vs 0.863) | One course, one university; 3 inputs; midterm grade available late | Shows RF ≈ NN on tabular education data; uses late-stage grade (our Scenario B analogue) |
| 3 | Albreiki, Zaki & Alashwal (2021) | Systematic review of ML for student performance (2009-2021) | 78 studies | Review | — | ML widely used for at-risk identification; previous grades are dominant predictors; data imbalance and generalisability are recurring problems | Review, not experiment | Positions the gap: imbalance-aware evaluation and early prediction |
| 4 | Hellas et al. (2018) | Systematic review of academic-performance prediction | 357 articles | Review | — | Large heterogeneity in targets, features and evaluation; calls for transparent, replicable reporting | Review | Justifies our emphasis on reproducibility and clear target definition |
| 5 | Romero & Ventura (2020) | Survey of EDM and learning analytics | Literature | Survey | — | Prediction of performance/drop-out is the most common EDM task | Survey | Frames the problem within EDM |
| 6 | Grinsztajn, Oyallon & Varoquaux (2022) | Why tree models beat deep learning on tabular data | 45 benchmark tabular datasets | Tree ensembles vs NN | Normalised accuracy/R² | Tree ensembles remain state-of-the-art on medium-sized tabular data; NNs are hurt by uninformative features | Benchmarks, not education | Theoretical expectation for RF vs MLP (to be *tested*, not assumed) |
| 7 | Shwartz-Ziv & Armon (2022) | Compare deep tabular models with XGBoost | 11 datasets | DL vs gradient boosting | Accuracy/log-loss | Gradient-boosted trees outperform recent deep models on most datasets and need less tuning | No education data | Same as above |
| 8 | Gardner, Brooks & Baker (2019) | Evaluate fairness of student models | MOOC data | Slicing analysis (ABROCA) | AUC per group | Models can show different performance across gender groups even when overall AUC is good | MOOC context | Basis for our subgroup slicing |
| 9 | Baker & Hawn (2022) | Review algorithmic bias in education | Literature | Review | — | Bias documented across sex, race, nationality, etc.; "unawareness" (dropping attributes) is insufficient | Mostly US data | Ethics section |

## 2. Methodological references

| Reference | Used for |
|---|---|
| Breiman (2001) | Random Forest algorithm; out-of-bag ideas; permutation importance origin |
| Rumelhart, Hinton & Williams (1986) | Back-propagation for MLP training |
| Kingma & Ba (2015) | Adam optimiser used by the MLP |
| Kaufman et al. (2012) | Definition and avoidance of leakage (G3-derived features; preprocessing inside CV) |
| Saito & Rehmsmeier (2015) | Why PR curves/PR-AUC are reported under imbalance |
| Strobl et al. (2007) | Bias of impurity-based RF importance → we use permutation importance as primary |
| Fisher, Rudin & Dominici (2019) | Model-agnostic permutation importance ("model reliance") |
| Efron & Tibshirani (1993) | Bootstrap confidence intervals |
| Pedregosa et al. (2011) | scikit-learn implementation |
| Russell & Norvig (2021) | Course textbook: rational agents, learning from examples, uncertainty |
| Kuzilek, Hlosta & Zdrahal (2017) | Alternative (larger) dataset considered and rejected for scope (future work) |

## 3. Identified gap (defensible, not overstated)

Most studies on this dataset report **accuracy** under cross-validation, which is misleading at 15 % prevalence (a majority-class model scores 84.6 %). Fewer studies (i) define failure as the positive class and optimise/report F1 and recall for it, (ii) keep an untouched test set with confidence intervals, (iii) separate early prediction from prediction with period grades under one protocol, (iv) compare against a transparent teacher-style rule, and (v) audit subgroup error rates. This project's contribution is **methodological and practical** (a rigorous, reproducible re-evaluation), not a new algorithm; no novelty beyond this is claimed.

## 4. References (APA 7)

Albreiki, B., Zaki, N., & Alashwal, H. (2021). A systematic literature review of student' performance prediction using machine learning techniques. *Education Sciences, 11*(9), 552. https://doi.org/10.3390/educsci11090552

Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education, 32*, 1052–1092. https://doi.org/10.1007/s40593-021-00285-9

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324

Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T

Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. In A. Brito & J. Teixeira (Eds.), *Proceedings of the 5th Future Business Technology Conference (FUBUTEC 2008)* (pp. 5–12). EUROSIS-ETI.

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC.

Fisher, A., Rudin, C., & Dominici, F. (2019). All models are wrong, but many are useful: Learning a variable's importance by studying an entire class of prediction models simultaneously. *Journal of Machine Learning Research, 20*(177), 1–81.

Gardner, J., Brooks, C., & Baker, R. (2019). Evaluating the fairness of predictive student models through slicing analysis. In *Proceedings of the 9th International Conference on Learning Analytics & Knowledge* (pp. 225–234). ACM. https://doi.org/10.1145/3303772.3303791

Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? In *Advances in Neural Information Processing Systems 35 (NeurIPS 2022) Datasets and Benchmarks Track*.

Hellas, A., Ihantola, P., Petersen, A., Ajanovski, V. V., Gutica, M., Hynninen, T., Knutas, A., Leinonen, J., Messom, C., & Liao, S. N. (2018). Predicting academic performance: A systematic literature review. In *Proceedings Companion of the 23rd Annual ACM Conference on Innovation and Technology in Computer Science Education* (pp. 175–199). ACM. https://doi.org/10.1145/3293881.3295783

Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data, 6*(4), Article 15. https://doi.org/10.1145/2382577.2382579

Kingma, D. P., & Ba, J. (2015). Adam: A method for stochastic optimization. In *3rd International Conference on Learning Representations (ICLR 2015)*. https://arxiv.org/abs/1412.6980

Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data, 4*, 170171. https://doi.org/10.1038/sdata.2017.171

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

Romero, C., & Ventura, S. (2020). Educational data mining and learning analytics: An updated survey. *WIREs Data Mining and Knowledge Discovery, 10*(3), e1355. https://doi.org/10.1002/widm.1355

Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature, 323*(6088), 533–536. https://doi.org/10.1038/323533a0

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4th ed.). Pearson.

Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLoS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432

Shwartz-Ziv, R., & Armon, A. (2022). Tabular data: Deep learning is not all you need. *Information Fusion, 81*, 84–90. https://doi.org/10.1016/j.inffus.2021.11.011

Strobl, C., Boulesteix, A.-L., Zeileis, A., & Hothorn, T. (2007). Bias in random forest variable importance measures: Illustrations, sources and a solution. *BMC Bioinformatics, 8*, 25. https://doi.org/10.1186/1471-2105-8-25

Yağcı, M. (2022). Educational data mining: Prediction of students' academic performance using machine learning algorithms. *Smart Learning Environments, 9*, 11. https://doi.org/10.1186/s40561-022-00192-z

> Note on the course specification: it lists "Stuart Russell, Artificial Intelligence: A modern approach, 6nd Edition, Prentice Hall 2013". No 6th edition exists; the current edition is the 4th (Pearson, 2021), cited above.
