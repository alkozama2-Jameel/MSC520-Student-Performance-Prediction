# Oral Defence Preparation: 32 Questions and Answers

Each item gives a short English answer you can say aloud, then a note in Arabic to help you study it. The numbers come from `results/metrics/` (Portuguese data unless stated otherwise).

## A. Motivation and problem

**1. Why this problem?**
Failing is costly for students and schools, and teachers usually notice it late. An early warning could give them time to support the student.
> الفكرة: الاكتشاف المبكر يعطي المعلم وقتًا كافيًا للتدخل قبل فوات الأوان. النظام أداة مساعدة للقرار، ولا يتخذ القرار بنفسه.

**2. Why is "Fail" the positive class?**
Missing a student who needs help (a false negative) costs more than a false alarm. Making Fail positive makes precision, recall and F1 measure what we care about.
> الفئة الموجبة هي الفئة التي يهمنا اكتشافها. إذا فاتنا طالب متعثر خسر فرصة الدعم.

**3. Why have two scenarios?**
They describe two different moments. Scenario A is the start of the year, before any grades exist, and it is the useful case for early intervention. Scenario B comes after two grading periods; it is more accurate but arrives late.
> السيناريو A للتنبؤ المبكر. السيناريو B يستخدم G1 وG2 فيكون أدق، لكنه يأتي متأخرًا.

**4. What is new in your work?**
The novelty is in the method, not the algorithm. I use F1 and recall for failing students with confidence intervals on an untouched test set, run early and later scenarios under one protocol, compare against a teacher rule and logistic regression, repeat the whole experiment on ten splits, and audit subgroups. I do not claim a new algorithm.
> لا تدّعِ خوارزمية جديدة. المساهمة هي تقييم صارم وقابل لإعادة الإنتاج.

## B. Data

**5. Why this dataset?**
It is real, public, licensed CC BY 4.0, well documented, and widely cited (Cortez & Silva, 2008). It also contains both background attributes and period grades, which the two scenarios need.
> بيانات حقيقية ومرخّصة ومستخدمة في أبحاث منشورة.

**6. Why Portuguese as the primary dataset?**
It is larger (649 students vs 395). Mathematics is used as a replication run under the same protocol.
> العينة الأكبر تعطي تقديرات أكثر ثباتًا.

**7. Why not merge the two files?**
About 382 students appear in both files and there is no student ID. Merging would put the same student in both training and test data, which is leakage, and would mix two different outcomes.
> الدمج قد يضع الطالب نفسه في التدريب والاختبار معًا، وهذا تسريب.

**8. Is the Mathematics run an external validation?**
No. It mostly involves the same students, with a different subject as the outcome. It replicates the protocol but is not independent.
> هي إعادة للتجربة على مادة أخرى، وليست تحققًا خارجيًا مستقلًا.

**9. Why use 10 as the threshold?**
In the Portuguese 0–20 scale, 10 is the pass mark, and the original study used the same binary split.
> 10 من 20 هي درجة النجاح في النظام البرتغالي.

**10. What did you do with students who have G3 = 0?**
I kept them: 15 in Portuguese and 38 in Mathematics. They most likely did not sit the final exam, and those are exactly the students an early-warning system should find.
> لم أحذفهم، لأنهم غالبًا لم يحضروا الامتحان النهائي، وهم من نريد اكتشافهم.

## C. Leakage and protocol

**11. How did you prevent data leakage?**
- G3 is removed in code and checked by an assertion and by tests.
- G1 and G2 are used only in Scenario B.
- Preprocessing is inside a Pipeline, so it is re-fitted in every CV fold.
- The test set is used once, after model selection.
- The two files are never merged.
> اذكر هذه الخطوات بالترتيب. هذا السؤال شبه مؤكد في المناقشة.

**12. Is using G1 and G2 leakage?**
No, as long as the prediction is made after G2 is known, because they exist before G3. They are still the reason Scenario B is "easy", which is why I report it as a separate scenario.
> ليس تسريبًا إذا كان وقت التنبؤ بعد ظهور G2.

**13. Why stratify the split and the folds?**
Only 15.4% of students fail. Stratifying keeps that proportion in every fold and in the test set. Without it, a fold could end up with very few failing students.
> للحفاظ على نسبة الراسبين نفسها في كل جزء من البيانات.

**14. How did you tune hyperparameters?**
I used RandomizedSearchCV with 5-fold stratified CV on the training set only, scoring by F1 for the Fail class. The budget was 40 candidates for RF, 40 for the MLP and 20 for logistic regression. The best configuration was then refitted on the whole training set.
> البحث يتم على بيانات التدريب فقط، ثم يُعاد تدريب أفضل إعداد عليها كاملة.

**15. Why randomised search instead of grid search?**
With the same budget it covers large spaces better, especially for continuous parameters such as alpha and the learning rate. It also kept the run to about 23 minutes on 4 cores.
> يغطي فضاء القيم بكفاءة أكبر بنفس عدد التجارب.

## D. Models and mathematics

**16. Explain Random Forest.**
It trains many decision trees, each on a bootstrap sample (bagging), and each split only looks at a random subset of features. The predicted probability is the average of the trees' leaf proportions. Bagging and random features reduce variance. Each split minimises Gini impurity, 1 − Σ p_k².
> أشجار كثيرة تُدرَّب على عينات عشوائية مختلفة، ثم نأخذ متوسط تصويتها.

**17. Explain your MLP.**
The input passes through one or two hidden layers, h = φ(Wx + b) with ReLU or tanh, then a sigmoid output gives the probability of failing. Training minimises cross-entropy plus an L2 penalty, using back-propagation with the Adam optimiser. Early stopping uses a 15% validation split.
> طبقات مخفية، ثم دالة sigmoid. التدريب بالانتشار العكسي للخطأ ومحسّن Adam.

**18. Why such a small network?**
There are only about 520 training rows. Deeper networks would mostly add variance and overfit. Benchmarks also show that deep models rarely win on small tabular data.
> البيانات قليلة، والشبكة العميقة ستحفظ بيانات التدريب بدل أن تتعلم منها.

**19. How did you handle class imbalance?**
`class_weight` (none or balanced) was a tuned hyperparameter for every model. Because the MLP has no `class_weight` option, I wrote a small wrapper that converts it into sample weights. I did not use resampling.
> جميع النماذج حصلت على نفس خيار موازنة الفئات، وهذا يجعل المقارنة عادلة.

**20. Why these baselines?**
- The majority dummy shows the accuracy trap: 84.6% accuracy but zero recall.
- The stratified dummy shows chance level.
- The rule is what a teacher could do without any model.
- Logistic regression is the simplest learned model.

If RF and the MLP cannot beat these, their extra complexity is not justified.
> خط الأساس يوضح هل أضاف الذكاء الاصطناعي قيمة حقيقية أم لا.

## E. Metrics and results

**21. Why F1 rather than accuracy?**
With 15% failures, a model that predicts nobody fails gets 84.6% accuracy and is useless. F1 combines precision and recall for the failing class: F1 = 2PR/(P+R).
> الدقة (accuracy) مضللة عندما تكون الفئات غير متوازنة.

**22. What is the difference between ROC-AUC and PR-AUC?**
ROC-AUC is the probability that a random failing student is ranked above a random passing student. PR-AUC also reflects how rare the positive class is, which makes it more informative under imbalance (Saito & Rehmsmeier, 2015).
> PR-AUC أنسب عندما تكون الفئة الموجبة نادرة.

**23. What are your main results?**
- Scenario A test F1: RF 0.417 and MLP 0.435, against 0.051 for the stratified dummy. Both find about half of the failing students.
- Scenario B: RF 0.694, MLP 0.773, and the rule G2 < 10 alone reaches 0.735.
- Across 10 re-tuned splits, mean F1 in Scenario A was RF 0.497 vs MLP 0.415, and in Scenario B RF 0.735 vs MLP 0.657.
> احفظ هذه الأرقام الأساسية.

**24. So which algorithm is better?**
Neither, universally. On the held-out Portuguese split the MLP had the highest F1 (0.435 vs 0.417 in A, 0.773 vs 0.694 in B). Across 10 re-tuned splits RF won 8 of 10 in both scenarios and varied less (sign test p ≈ 0.11). On Mathematics RF, logistic regression and the rule were competitive. So RF is more stable, the MLP can win on a given split, and logistic regression is as good as either.
> لا يوجد فائز مطلق: الشبكة العصبية فازت في تقسيم الاختبار الرئيسي، والغابات العشوائية أكثر ثباتًا عبر التقسيمات العشرة.

**25. Why did the MLP win on the main split in Scenario B?**
Both models found the same 17 of 20 failing students. The MLP simply raised 5 fewer false alarms (7 vs 12). The paired interval excludes zero on that split, but the repeated-split study shows this does not generalise. One 130-student test set can mislead.
> الفرق جاء من بضعة إنذارات خاطئة فقط في تقسيم واحد.

**26. Why is the CV score higher than the test score?**
Picking the best of 40 configurations on the same folds biases the CV score upward, and a test set with 20 failing students carries about ±0.15 uncertainty in F1. Nested CV would remove the selection bias (future work).
> اختيار أفضل إعداد من بين أربعين على نفس الطيات يرفع نتيجة CV بشكل متفائل.

**27. Is Random Forest overfitting?**
In Scenario B its CV training F1 is about 0.99, against 0.80 on the validation folds. That gap is visible, but its test and repeated-split performance is still at least as good as the MLP's. Averaging many trees limits the damage.
> يوجد فرق واضح بين التدريب والتحقق، لكن أداءه على بيانات جديدة ما زال جيدًا.

**28. How did you measure uncertainty?**
- Bootstrap 95% CIs over 2,000 resamples of the test students.
- A paired bootstrap for model differences, using the same students for both models.
- Ten complete re-runs on new random splits.
> ثلاث طرق تكمل بعضها: bootstrap، والمقارنة المزدوجة، وتكرار التقسيم.

## F. Explainability, ethics, reproducibility

**29. Which features matter most, and is this causal?**
- Early: past failures, school, wanting higher education, guardian.
- Later: G2 and G1 dominate.

These come from permutation importance on the test set. They are associations, not causes; for example, "school" reflects differences between the two schools' student populations.
> الارتباط لا يعني السببية.

**30. Is your model fair?**
I cannot claim that. Recall for rural failing students was 0.33 vs 0.64 for urban ones, and school MS students are flagged more often. But each group has only 7 to 13 failing students and the Wilson intervals overlap. Removing sensitive attributes would not guarantee fairness, because other features act as proxies. A real deployment would need a properly powered audit.
> لا أدّعي العدالة. العينة صغيرة، لكن اتجاه الفروق يستحق الانتباه.

**31. What about privacy and use in Saudi Arabia?**
- The data describe minors, so the raw CSVs are not in Git and re-identification is prohibited.
- Real use would need consent, compliance with the PDPL, and data minimisation.
- The data come from two Portuguese schools in 2005–06. Applying this in Saudi Arabia would need local data and validation.
- It is a decision-support tool only, with a teacher in the loop.
> البيانات من البرتغال، ولا يمكن تعميمها على السعودية دون بيانات محلية. والإنسان يجب أن يبقى صاحب القرار.

**32. How can someone reproduce your results?**
1. `pip install -r requirements.txt`
2. Download the two CSVs (the SHA-256 is checked on load).
3. `python -m pytest -q`, then `python -m src.main`.

Seeds are fixed (42, and 100–109), and every number in the report and slides is generated from `results/`.
> أمر واحد يعيد إنتاج كل النتائج، والأرقام في التقرير تُقرأ مباشرة من ملفات النتائج.

## Demonstration plan (≈5 minutes)

1. Show the repository tree and the README.
2. Run `python -m pytest -q` (11 tests pass in about 3 seconds).
3. Run `python -m src.main --quick` (about 2–3 minutes) and show the log lines as each model finishes.
4. Open the notebook: data checks, then the results table, then the figures.
5. After your local run, open `results/metrics/test_predictions_por_A_early.csv` (generated locally, not in Git) and explain one false negative.
