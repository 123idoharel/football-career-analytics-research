# MISCLASSIFICATION NOTES - E16 (NORMALIZED)

*descriptive only.* This is a CASE-STUDY section, not a statistical one: the realized per-dataset held-out minority counts are small (2-5 Superstars per dataset), so no rate here supports inference.

*descriptive only.* Shapes: A = y_true == Superstar AND y_pred == Regular; B = y_true == Regular AND y_pred == Superstar; C = y_true == Superstar AND y_pred != Superstar. C overlaps A by construction; every row carries its shape and rows are never de-duplicated across shapes.

*descriptive only.* Totals over the 64 cells: A 49, B 184, C 168 case-rows (352 distinct player x dataset x algorithm case files).

*descriptive only.* By algorithm: LOGREG A 2 / B 109 / C 30; RF A 15 / B 16 / C 49; XGB A 17 / B 26 / C 43; MLP A 15 / B 33 / C 46.

*descriptive only.* By position: GK A 5 / B 3 / C 23; DEF A 10 / B 88 / C 53; MID A 21 / B 70 / C 56; FWD A 13 / B 23 / C 36.

*descriptive only.* SHAP drivers are the top-3 features by absolute SHAP value for the player's TRUE class, from the E14 explanation of the already-fitted model; Logistic Regression rows carry 'SHAP = N/A' because LOGREG is excluded from the SHAP comparison (PLAN 17.2). Drivers describe the model's attribution, not a cause of the player's career outcome.

*descriptive only.* Percentages are computed against the REALIZED test size of each dataset (error_rates.csv, TABLE_H). Few or zero extreme errors in a cell is a finding, not a defect.
