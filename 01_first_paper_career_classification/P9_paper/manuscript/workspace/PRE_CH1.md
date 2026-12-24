# From Early Seasons to the Ballon d’Or: Predicting Football Career Trajectories with Machine Learning

Ido Harel<sup>1</sup> and Sagi Horowitz<sup>1</sup>

<sup>1</sup>The Stein Faculty of Computer and Information Science, Ben-Gurion University of the Negev, Israel

**Corresponding author:**
Ido Harel, The Stein Faculty of Computer and Information Science, Ben-Gurion University of the Negev, Israel.
Email: idoharel123@gmail.com

## Abstract

This paper investigates machine learning-based prediction of professional footballers' long-term career standing from information observed early in their careers. Specifically, we predict whether a player will attain Regular, Elite, or Superstar status, using four cumulative observation windows covering the first one, two, three, and five research seasons, with career status determined from professional and economic criteria observed during a later, non-overlapping outcome window. We collected and structured a dataset of 2,101 players from eight European leagues, described by 65 candidate features, and modeled four positional groups separately. We compare the classification performance of Logistic Regression, Random Forest, XGBoost, and a Multilayer Perceptron, and we evaluate two feature representations: the original metric values and a representation adjusted to seasonal and positional distributions. Feature importance is analyzed using SHapley Additive exPlanations. On a held-out test set of 421 players, Random Forest on the original representation achieved the highest aggregate performance, with Macro ROC AUC increasing from 0.721 after one research season to 0.751, 0.816, and 0.887 as the window lengthened, and Macro Average Precision reaching 0.676 after five seasons. Observation-window length was therefore the factor most consistently associated with predictive performance, whereas statistical testing identified a significant difference between algorithms in only one of 64 comparisons after Holm correction. Market value and transfer information formed the most prominent feature family, although its contribution partly overlaps conceptually with the outcome definition, while advanced performance metrics ranked last among the six families. Contextual normalization improved some configurations and degraded others without conferring a consistent overall advantage, indicating that such adjustment should be evaluated empirically rather than assumed beneficial.

## Keywords

football analytics, machine learning, career prediction, multiclass classification, contextual normalization, explainable artificial intelligence (XAI)
