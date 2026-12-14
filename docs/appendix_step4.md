# Technical appendix · Step 4 · Future score (working notes)

Team 39 · Underwater drones · client: Fincantieri. Notebook `notebooks/04_step4_future_score.ipynb`; code `src/extract_step4.py`, `src/future.py`; parameters `config/step4.yaml`. Course reference: `tutorial_5/50_predicting_future_value.ipynb`.

## A. Design choices

| Choice | Value | Course (notebook 50) | Why |
|---|---|---|---|
| Method | rule-based recipe (50 §5.2), tested like a model (50 §6.6) | rule-based (§5) or supervised (§6) | easy to explain and to check for the client; the test shows whether it works |
| Sample | the 13,513 families of Step 0, all offices | EP applications of one CPC group | our sector is defined in Step 0; most families have no EP application |
| Ingredients | the 12 of 50 §4.1–4.5 and §4.7, all measured at publication | same (plus text surprise, §4.6, shown on examples only) | no leakage; §4.6 needs a GPU |
| Backward citations | made by **all** publications of the family | EP publications | most families have no EP publication |
| Target | top 20% of the priority year by citations within 3 years, > 0 | same | technological impact: what others build on |
| Groups | history 1990–2007, train 2008–2012, test 2016–2019, newest 2020–2022 | history 2000–2007, train 2008–2015, test 2016–2019, newest 2020–2022 | train stops at 2012 so that its target is known at T = 2015 (frozen-time check) |
| Weights | ingredients with lift ≥ 1.10 alone on train; weight ∝ (lift − 1) | example weights for coffee capsules | learned from the past, recomputable, not an opinion |
| Reference model | logistic regression on all ingredients, same train | four classifiers | a yardstick for the recipe, not the score |
| Firm level | `top3`: mean of the firm's three best newest families; all four aggregations shown in the frozen-time check | `top3` for De'Longhi | the client buys or partners for a firm's best technology, not its volume; chosen for the client (50 §7), not by the check: with 10 firms the best correlation is noise. A first run chose `top_decile` by the check: 5 firms tied at the maximum and 20 of 40 at 0, unusable as an axis |
| Firms | the 40 of the Step 2 shortlist (the first 40 by families 2015–2022); < 3 newest families flagged | the firms of the quadrant | same firms as Step 3, plus the young ones below its gate |
| Comparison | each family compared with the families of the same group **and the same filing route** (only in China / not) (`within_filing_route`) | all families of the group together | 72% of the families are filed only in China and score lower on ingredients that depend on the office (search reports, family size): same logic as the cohorts of Step 3. Added as a check after the first run; adopted because the reason comes first and it finds the test families better (lift 1.32 vs 1.18); no weight changes. The other version is shown next to it in 5.2, 6.1 and 6.3 |

## B. Results

Variant run of 14 December 2026 (branch `variant/course-gate`; aggregation `top3`, each family compared with the families of the same filing route; firms named with the harmonisation of Step 2, section B of its appendix). The family-level results (2–5) do not depend on the list of firms and are those of the main run; the firm-level ones (6) are on the first 40 by families 2015–2022. Two earlier runs of 9 December (aggregation chosen by the check, then all families compared together) are summarised in section A.

**Data (2).** 18,600 applications, 27,987 publications, 139,507 references made (search reports 91,329, applicant 31,402, ISR 9,400, pre-grant 6,589, examiner 642). Originality is defined for 68% of the families, 33% cite at least one non-patent document.

**Offices (3).** 72.2% of the families 2008–2022 are filed only in China. They are lower on most ingredients: family size at publication 1.00 vs 1.63, backward patent citations 6.77 vs 11.99, new CPC pairs 0.18 vs 0.44; higher on academic applicants (0.65 vs 0.30).

**Target (4).** Base rate (share highly cited): train 16.7%, test 18.3%.

**Recipe (5.1).** Lift of each ingredient alone on train 2008–2012: backward_npl 2.04, n_inventors 1.98, backward_pat 1.93, n_applicants 1.88, pct_pub 1.55, originality 1.53, family_size_pub 1.45, n_subclasses 1.12, n_groups 1.11 (enter); new_pair_far 1.04, new_pair 0.96, academic 0.96 (out). Weights: backward_npl 0.19, n_inventors 0.17, backward_pat 0.17, n_applicants 0.16, pct_pub 0.10, originality 0.10, family_size_pub 0.08, n_subclasses 0.02, n_groups 0.02.

**Test 2016–2019 (5.2).** Lift (average precision ÷ base rate): recipe 1.32 (ROC AUC 0.64), logistic regression 1.23, recipe with all families compared together 1.18, originality alone 1.00, family size 0.98. Precision@50/100/200: recipe 0.16/0.19/0.22, all families together 0.16/0.17/0.16, logistic 0.14/0.24/0.25, family size 0.06/0.10/0.12, originality 0.16/0.18/0.20. The recipe beats the course baselines and the logistic regression on the whole ranking; its lift falls from train to test (ingredients that work alone overlap): it ranks families better than chance, not much better.

**Frozen-time check, T = 2015 (6.1).** 10 firms with ≥ 5 families in 2013–2015 and ≥ 3 in 2016–2019. Spearman with the share of highly cited 2016–2019 families: past impact 2010–2012 0.41, recipe `top3` 0.29 (other aggregations 0.23–0.38), recipe with all families together 0.28, families filed −0.20. With 10 firms none is significant (critical value ≈ 0.65): the recipe goes in the right direction and the patent count does not, but the recipe is weaker than past impact. Past impact is not available for the newest filings (they have no citations yet) and is already in the present score, so the recipe remains the only forward-looking measure; on the firms its support is weak, and the test on the families (5.2) is the main evidence. The comparison within the filing route is about as good on the firms as all families together (0.29 vs 0.28).

**Future score (6.2).** 29 of 40 firms have ≥ 3 newest families (2020–2022). Top 10: CRRC 613 (CN), Kongsberg Maritime 240, Raytheon 182, China Huaneng Group 165 (CN), Qingdao Pengpai 149 (CN), CSSC 140 (CN), Saudi Aramco 130, Saipem 129, State Grid 129 (CN), Kawasaki 128. Deal-feasible: Kongsberg Maritime 240, Raytheon 182, Saudi Aramco 130, Saipem 129, Kawasaki 128, BAE Systems 124, TKMS 117, Exail 116, Oceaneering 99, Equinor 79, Naval Group 51, LIG Nex1 46, Hanwha 43. Flagged (< 3 newest families): Magseis FF 81 (1), Boeing 79 (2), China Southern Power Grid 78 (2), Artificial Intelligence Robot 64 (2), Subsea 7 52 (1), CETC Ocean 51 (1); no newest family: CGG, Seabed Geosolutions and three Chinese firms. Raytheon has 5 newest families now that its US subsidiaries are merged (2 in the earlier run). CRRC (613) is an outlier on the axis: handled in the plot of Step 5. The scores are relative to the mean of the 40 firms (100), so they differ from the run on the first 40 by families 1990–2025; the order of the firms common to both is the same.

**Filing route (6.3).** With all families compared together the order of the 29 firms changes (Spearman 0.83): Chinese firms would go down (China Huaneng Group 4th → 11th, Qingdao Pengpai 5th → 13th, CSSC 6th → 14th, State Grid 9th → 16th), some Western firms up (Naval Group 25th → 12th, Oceaneering 18th → 10th); Kongsberg Maritime, Raytheon, Saipem, Kawasaki, BAE, TKMS and Exail are in the top 14 in both.

## C. Limitations

- The target is a proxy of value (citations within 3 years); citation habits differ by office (checked in 3 for the ingredients).
- Ingredients from search reports depend on the office where a family is published: handled by comparing each family with families filed the same way (5.2); the choice was made after the first runs and is disclosed in the notebook. Most Chinese firms are not deal-feasible for the client anyway.
- A firm score on few newest families is noisy (flagged below 3).
- The frozen-time check uses the 10 firms with enough families before and after 2015: a sign, not a statistical proof; it validates the method on the field, not on each firm of the shortlist.
- CPC codes are today's (reclassification, 50 §4.5): a small leak accepted in most studies.

## D. Use of generative AI

The code was written with an AI assistant from the course notebook 50 and reviewed by the team; the method (rule-based, tested on the past) was chosen by the team.
