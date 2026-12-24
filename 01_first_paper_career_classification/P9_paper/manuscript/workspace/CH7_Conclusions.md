# 7. Research Conclusions and Directions for Future Research

## 7.1. Research Summary

This study investigated the possibility of predicting the future career status of professional football players using machine learning, based on data collected during their first five observed research seasons. The study builds on the methodological framework developed by Milošević et al. (2026) for predicting NBA career trajectories, adapting it to the characteristics of professional football and extending it through separate positional models, developmental features, and information on market values and transfers.

A dataset comprising 2,101 players was constructed using performance data from eight European competitions covering the 2015/16–2025/26 seasons, alongside supplementary sources of economic information and individual achievements. Players were assigned to three career classes—Regular, Elite, and Superstar—according to predefined criteria based on professional and economic achievements during the outcome period.

The experiment included four observation windows—RS1, RS1–2, RS1–3, and RS1–5—and four positional groups: goalkeepers, defenders, midfielders, and forwards. Four algorithms were evaluated for each combination: Logistic Regression, Random Forest, XGBoost, and MLP. In addition, two parallel experiments were conducted, one using the original data (raw) and the other using performance metrics normalized by season and position (normalized). In total, 128 final models were trained and evaluated.

Model evaluation was based on cross-validation and a held-out test set of 421 players, examining ranking and classification metrics at the aggregate level, by positional group, and by career class. SHAP analyses were also conducted to examine feature importance, and statistical comparisons between algorithms were performed.

The study aimed to examine how predictive performance changes as information accumulates throughout a player's career, which types of features are prominent in model predictions, and whether adjusting performance metrics for seasonal and positional context improves prediction quality.

## 7.2. Main Conclusions

### 7.2.1. Effect of Observation-Window Length

The central finding of this study is that predictive performance improves as more information becomes available across the early research seasons. In both data representations, the mean aggregate performance increased consistently at every transition between observation windows, for both Macro ROC AUC and Macro Average Precision.

In raw, mean ROC AUC across the four algorithms increased from 0.7285 after one research season to 0.8535 after five seasons. A similar pattern was observed in normalized. Although the improvement was not continuous for every algorithm and positional group, all four algorithms achieved better results in both metrics when comparing the shortest and longest windows at the aggregate level.

These findings provide consistent support for H1 and align with the general pattern reported in the NBA study. They indicate that information from one research season provides only an initial basis for prediction, whereas data accumulated over multiple seasons offer a broader foundation for distinguishing between future career trajectories.

However, extending the observation window also changes the point in time at which the prediction is made. Therefore, the improvement reflects the advantage of having accumulated information available at a later stage of the observed career; it does not imply that the same level of performance could be achieved at an earlier prediction point.

### 7.2.2. Algorithm Performance and Differences Between Career Classes

The algorithm comparison showed that Random Forest most frequently led in ROC AUC, particularly in raw. In the RS1–5 window, it achieved the highest aggregate performance in this representation, with ROC AUC of 0.887 and Average Precision of 0.676.

Nevertheless, no single algorithm led across all positional groups, observation windows, and evaluation metrics. Statistical comparisons based on cross-validation folds also provided limited evidence of the superiority of any particular algorithm: among 32 Friedman tests within each representation, only one significant result remained in raw after Holm correction, and no significant results were found in normalized.

Accordingly, the choice of algorithm depends on the characteristics of the dataset and the evaluation metric, and no general statistically significant superiority of a single algorithm was established. Similar to the NBA study, the importance of selecting a particular algorithm becomes less clear-cut as more information accumulates, although this does not imply that the algorithms are equivalent in performance.

Another important conclusion concerns differences between career classes. Regular was identified relatively well, whereas identifying Elite and Superstar was more challenging. In some configurations, Superstar achieved high ROC AUC values alongside low or even zero Recall and F1 scores.

This discrepancy highlights the distinction between a model's ability to rank players according to predicted probabilities and its ability to assign them to the correct career class.

For example, Random Forest in RS1–5 using raw correctly identified six of the 15 Superstar players in the test set, even though overall Accuracy reached 85.04%. Thus, high aggregate performance does not guarantee adequate identification of the rarest class.

This finding must be interpreted in light of the small number of Superstar players in the sample, which affects both model learning and the stability of evaluation metrics. Similar to the NBA study, the analysis of individual misclassifications also illustrated that high career status is not necessarily clearly reflected in the characteristics observed during the early stages of a player's career.

### 7.2.3. Importance of Performance Metrics and Developmental Features

The SHAP analyses revealed differences in feature importance according to player position and metric type. Unlike the NBA study, in which advanced efficiency metrics such as PER and Win Shares were consistently prominent, the present study did not identify an overall advantage for advanced performance metrics over traditional metrics.

Advanced metrics exhibited relatively high importance among defenders and goalkeepers, whereas traditional metrics generally received greater average importance among midfielders and forwards.

Developmental features were also meaningful in certain configurations, and their relative importance tended to increase with longer observation windows. However, they did not demonstrate a general or consistent advantage over traditional metrics.

Consequently, the results provide mixed support for H2 and emphasize the importance of tailoring feature analysis to player position. Rather than assuming that a common set of metrics is equally relevant to all players, the study indicates that the features most prominent in predictions vary according to the nature of the playing role.

### 7.2.4. Importance of Market Value and Transfers

One of the most prominent findings of the study was the high importance of the market value and transfers feature family. This family ranked first among the six feature families in both data representations, with the most recent market value observed within the observation window emerging as the most prominent feature in the SHAP analyses.

This finding provides consistent support for H2B in terms of the explanatory importance of economic information and highlights the central role of market assessments in predictions of future career status.

However, market value also forms part of certain criteria used to define the career classes. Although there is temporal separation between the information used for prediction and the information used to define the outcome, a partial conceptual overlap remains. Therefore, its high importance should not be considered evidence that economic information independently contributes to the prediction of professional success.

### 7.2.5. Effect of Data Normalization

The comparison between raw and normalized did not reveal a consistent advantage for normalized performance metrics. Normalization improved performance in some configurations, particularly among defenders and in XGBoost models, while reducing performance in others.

Across the 64 matched model pairs, the mean difference between normalized and raw was −0.0026 in ROC AUC and +0.0034 in Average Precision. Opposite directions were also observed between the metrics at the aggregate level.

At the same time, the selected features and their importance rankings showed a high degree of similarity across representations. The ordering of the six feature families was preserved, and the same feature ranked first in 42 of the 48 paired models in the SHAP analysis.

Thus, H3 received mixed and partial support. Normalization was beneficial under certain conditions, but it was not shown to improve predictive performance in general.

The NBA study also reported partial support for the hypothesis concerning adjustment to different eras of play. However, the two approaches must be distinguished: the NBA study examined adjustment for historical eras, whereas the present research examined normalization by season and position. Furthermore, no dedicated statistical significance test comparing representations was performed in the present study, so the conclusion regarding H3 is based on descriptive comparisons only.

## 7.3. Research Contributions and Practical Implications

The principal contribution of this study is its extension of the career prediction framework introduced in the NBA study to professional football, adapting it to the characteristics of the sport and the structure of the available data.

First, the study introduces a predictive framework based on separate models for four positional groups. This division enables the use of professional features relevant to each group rather than relying on a uniform feature space for all players. It therefore accounts for substantial differences between goalkeepers, defenders, midfielders, and forwards.

Second, the study extends the examination of observation windows by adding a two-season window to the one-, three-, and five-season windows evaluated in the NBA study. This extension makes it possible to examine the stage at which information about player development first becomes available and identify situations in which additional information does not immediately improve predictive performance.

Third, the study integrates traditional and advanced performance metrics, possession-adjusted measures, developmental features, and economic information into a single predictive framework. In particular, it includes 16 developmental features describing changes throughout the observation window. Their inclusion enables examination of the relative importance of different information types and differences between positional groups.

Fourth, the study includes a paired comparison between original and normalized data using the same players, career classes, and evaluation framework. This enables examination of the effect of adjusting metrics for seasonal and positional context and makes it possible to distinguish changes in predictive performance from the stability of the main predictive features.

Finally, the study combines class-specific performance evaluation with explainability analysis and examination of misclassification errors. This combination emphasizes that evaluating a career prediction model cannot rely on a single aggregate metric, particularly when one of the career classes is rare.

From a practical perspective, the findings indicate the potential for using these models as decision-support tools in talent identification, monitoring player development, and assessing long-term professional potential. Model predictions may help identify players who warrant further examination, while SHAP analyses may contribute to understanding the features influencing each prediction.

However, the results do not provide a sufficient basis for making independent decisions regarding player signings, transfers, or financial investments. Difficulties in categorically identifying Superstar and the sensitivity of performance metrics to the small number of players in this class require predictions to be used cautiously. The potential contribution of these models is therefore as a supplement to professional evaluation rather than a replacement for the judgment of scouting personnel and decision-makers.

## 7.4. Research Limitations

Despite its findings, the study has several methodological and data-related limitations that affect interpretation of the results and their generalizability beyond the examined population.

### 7.4.1. Sample Composition and Class Imbalance

One of the main limitations is the uneven distribution of career classes. Superstar comprised only 74 players, representing 3.52% of the sample, with just 15 players from this class included in the test set.

Dividing the sample into four positional groups further reduced the number of examples available for learning and evaluation within each model. In particular, the goalkeeper group comprised only 135 players, including two Superstar players in the test set.

Although methods for addressing class imbalance were employed, including SMOTE and class weighting, these methods cannot replace additional genuine observations from the minority class.

Consequently, performance metrics for Superstar are sensitive to the classification of individual players. This limits the ability to draw stable conclusions regarding the identification of future superstars in a broader population.

### 7.4.2. Player Selection and Definition of Career Status

Similar to the NBA study, the present research included only players with a sufficiently long period of activity to enable separation between the observation window and the subsequent career evaluation period. In the present case, at least six documented research seasons were required, each meeting the predefined playing-time threshold.

This condition enables examination of career status at relatively advanced stages but creates potential survivorship bias because players with short careers or fewer documented seasons are excluded. This bias was not fully quantified through sensitivity analyses, so the results apply to the population satisfying the established eligibility criteria.

An additional limitation arises from defining career classes using professional and economic criteria. This definition represents a particular research-based conception of success and does not necessarily capture all of its dimensions.

In particular, Regular includes players who did not satisfy the criteria for the higher classes and may therefore contain diverse career trajectories. In addition, the use of market value in certain outcome criteria creates partial conceptual overlap with market value features used for prediction.

### 7.4.3. Follow-Up Period, Observation Start, and Data Coverage

The dataset covers the 2015/16–2025/26 seasons. Although the outcome period was defined as Research Seasons 6 through 10, 1,723 of the 2,101 players had fewer than five observed outcome seasons. Consequently, the observed follow-up period was not uniform across players.

This limitation is important because follow-up duration affects players' opportunities to accumulate achievements meeting the Elite or Superstar criteria. Players whose follow-up periods were not complete may subsequently reach a higher status than was observed by the end of data collection. Accordingly, the study may underestimate career status for some players.

The association between observed follow-up duration and assigned career class was substantial. Superstar prevalence increased from 0.34% among players with one observed outcome season to 11.90% among those with five, approximately a 35-fold difference. The corresponding Elite proportions were 5.30% and 38.36%, respectively, approximately a 7.24-fold difference. The full distribution of follow-up durations is reported in Section 4.9. These descriptive associations should not be interpreted as evidence that a longer follow-up period causes a player to achieve a higher career status. Rather, unequal observation periods and differences between the player groups may affect the observed classification outcomes. Consequently, the reported predictive performance should be interpreted in relation to this particular outcome definition and the unequal availability of later-career evidence.

However, the same outcome definition and player population were used in both data representations, so differences in follow-up duration do not, by themselves, explain the performance differences between raw and normalized.

Another limitation results from the dataset beginning with the 2015/16 season. For players whose professional careers began earlier, RS1 represents their first observed research season rather than necessarily their professional debut. Thus, the observation windows reflect the beginning of the sequence recorded in the study, not always the actual beginning of the player's career.

Furthermore, input data were collected from eight competitions across two competitive tiers, whereas domestic professional achievement evidence used to determine career status was restricted to Europe's five major leagues. This design enables the examination of progression from different competitive levels but also limits the generalizability of the results to leagues and career pathways not included in the study.

Finally, some supplementary information sources, including injury records, transfers, and individual achievements, do not necessarily provide complete and consistent coverage for all players and seasons. These limitations may affect feature quality and the completeness of career outcome evaluation.

### 7.4.4. Positional Grouping and Modeling Limitations

Dividing players into four positional groups enables feature spaces to be tailored to playing roles but does not eliminate professional differences within each group. For example, defensive midfielders may exhibit performance patterns that differ from those of attacking midfielders, even though both are included within the same group of models.

In addition, a player's positional group was determined separately for each observation window and could therefore change between windows if their principal playing role changed. These characteristics limit the extent to which positional groups can be interpreted as entirely homogeneous populations.

Feature selection also relied on ANOVA filtering and the removal of highly correlated features, consistent with the research methodology. This approach reduces the feature space but does not exhaustively examine all possible interactions between variables. Alternative feature-selection methods might therefore have produced different feature subsets and predictive results.

The models were evaluated using a common training–test split and cross-validation, but no external validation was conducted using a new population of players or cohorts from a separate future period. Consequently, generalizability beyond the study population has not been directly established.

A further limitation concerns the construction of the normalization reference distributions. The normalized representation used season-and-position reference distributions computed before cross-validation rather than separately within individual training folds, and these distributions included unlabeled observations from players subsequently assigned to the held-out test set, as described in Section 5.2.2. Although career outcome labels were not used in constructing the reference distributions, the potential influence of this shared reference information on predictive performance was not independently quantified. This limitation should therefore be considered when interpreting the comparison between the raw and normalized representations.

Moreover, probability calibration, dedicated adjustment of decision thresholds for minority classes, and the evaluation of algorithms designed for ordinal classification were not performed. These limitations are particularly important given the difficulties in categorically identifying Superstar.

Finally, SHAP analyses explain model predictions but do not establish causal relationships. Because feature-family ablation experiments involving retraining were not conducted, the rankings cannot be used to infer the independent contribution of each family to predictive performance.

## 7.5. Directions for Future Research

Following the NBA study and considering the limitations identified, several directions can be proposed for extending the predictive framework and examining its performance under additional conditions.

A major direction is to expand the study population and conduct validation on players from later periods. Increasing the sample size, particularly the number of Superstar players, could support more stable learning of the rare class and more reliable evaluation of model performance.

It would also be valuable to examine chronological validation schemes, including rolling and forward-chaining approaches, in which models are trained on earlier player cohorts and evaluated on later ones. Such approaches would provide a more direct assessment of generalizability to new periods and the effects of changes in the playing environment.

Another direction is to reassess the eligibility requirements and follow-up period. Sensitivity analyses could examine the requirement for six documented research seasons, investigate how follow-up duration affects career class distributions, and repeat the evaluation after the outcome periods of players with incomplete follow-up become available. These analyses could help assess survivorship bias and the influence of partial follow-up on the conclusions.

From a modeling perspective, future research could explore algorithms that account for the natural ordering of career classes, alongside methods for probability calibration and decision-threshold adjustment for rare classes. These directions are particularly relevant to the discrepancy observed between ranking performance and the categorical identification of Superstar.

In addition, more advanced feature-selection methods should be evaluated beyond the ANOVA filtering and correlation reduction used in the present study. Methods incorporating multivariate feature contributions or selection stability across samples could be examined to determine whether they yield different feature subsets, improved predictive performance, or more stable explanations.

Another direction is to extend the assessment of different information types through feature-family ablation experiments involving model retraining. Such experiments would allow researchers to examine whether advanced performance metrics, developmental features, and market value independently improve predictive performance beyond the importance assigned to them by SHAP.

In particular, the contribution of market value could be examined using alternative outcome definitions that exclude economic criteria. This would help determine whether its high importance persists when the conceptual overlap between input features and career status definitions is reduced.

Seasonal and competitive-context adjustment could also be extended by examining normalization separately by league, competitive tier, and more detailed positional categories, with reference distributions calculated using training data only. The effect of dividing players into more specific positional groups could also be examined, provided that sufficiently large samples are available for each group.

Finally, similar to the direction proposed in the NBA study, future research could investigate the development of a decision-support tool for player identification and evaluation. Such a system could present predicted future career classes alongside predicted probabilities, uncertainty measures, and explanations of the features influencing the predictions.

However, the development of such a practical application should first be supported by external validation, improvements in identifying rare classes, and evaluation of the reliability of predicted probabilities.

## 7.6. Final Conclusion

The study indicates that meaningful predictive information can be extracted from data collected during the early research seasons of professional football players and that predictive performance improves as information accumulates across more seasons.

At the same time, the findings emphasize that predicting future career status is a complex task. Model performance varies across positional groups, algorithms, and evaluation metrics, and the ability to discriminate between players does not always guarantee accurate categorical identification of the higher career classes.

The explainability analysis showed that the importance of professional performance metrics varies across positional groups and that early market value information plays a central role in model predictions. Nevertheless, the importance of market value must be interpreted in light of its partial conceptual overlap with the definition of career classes. The comparison between representations also showed that normalization does not provide a uniform predictive advantage.

The central conclusion is that the accumulation of information during the early observation period is consistently associated with improved predictive performance, whereas no single algorithm or data representation achieved an advantage under all conditions. Accordingly, responsible use of models for predicting football career trajectories requires the combination of longitudinal information, position-specific modeling, separate evaluation of career classes, and cautious interpretation of model predictions.

In this way, the study extends the predictive framework introduced in the NBA study and provides an empirical foundation for further development of machine learning and explainability-based models and tools to support the assessment of football players' career potential.
