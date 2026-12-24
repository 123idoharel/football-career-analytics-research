# 5. Experimental Design, Model Training, and Evaluation

## 5.1. Experimental Framework

The objective of the experiment is to assess the ability of machine learning models to predict the future career status of football players using information observed during the early stages of their careers. The task was defined as multiclass classification into three categories: Regular, Elite, and Superstar, according to the definitions presented in Chapter 4.

Following the NBA study, the experimental framework compares four algorithms with different characteristics, examines the effect of observation-window length on predictive performance, and incorporates explainability analysis to identify the features most prominent in model predictions. In addition, similar to the original study's comparison of era-adjusted and unadjusted NBA data, the present research examines two representations of the same input data.

The experiment is based on four positional groups—goalkeepers, defenders, midfielders, and forwards—and four observation windows: RS1, RS1–2, RS1–3, and RS1–5. Their combination yields 16 separate datasets, each containing the input features relevant to its positional group and observation window. Four algorithms were evaluated for each dataset: Logistic Regression, Random Forest, XGBoost, and a Multilayer Perceptron (MLP).

The experiment was conducted using two data representations: an original representation (raw) and a normalized representation (normalized), in which professional performance metrics were adjusted relative to the distribution of performance among players in the same positional group and calendar season—that is, normalization at the position × season level. For each representation, 64 final models were trained and evaluated, yielding 128 combinations of data representation, positional group, observation window, and algorithm. All combinations were evaluated according to the same target definition and experimental protocol.

The comparisons were designed to examine three main aspects: the effect of extending the observation window, differences between algorithms, and the explanatory importance of different feature types. The comparison between data representations was used to evaluate the research hypothesis concerning adjustment for competitive and seasonal context.

The remainder of this chapter follows the order in which these elements were implemented. Section 5.2 defines the two data representations, and Sections 5.3 to 5.5 describe the training and test split, the preprocessing and feature-selection pipeline, and the treatment of class imbalance. Sections 5.6 and 5.7 present the algorithms, hyperparameter tuning, cross-validation, and final model training, while Section 5.8 defines the evaluation metrics and the procedures used to aggregate them across positional groups. Sections 5.9 and 5.10 describe the explainability and misclassification analyses, Sections 5.11 and 5.12 the statistical comparison of algorithms and the paired comparison of the two representations, and Section 5.13 the validity checks and reproducibility procedures.

## 5.2. The Two Data Representations

### 5.2.1. Original Data Representation (raw)

In the original representation, professional performance metrics retained their values and measurement units following the processing and aggregation procedures described in Chapter 4. For example, goals, passes, and duels per 90 minutes, as well as success rates, were calculated from actual observed performance data without further adjustment relative to the distributions of other players in the same season.

This representation allows models to learn from players' original professional performance values but does not explicitly express their relative standing among players competing at the same time and within the same positional group.

### 5.2.2. Normalized Data Representation (normalized)

The normalized representation was designed to examine whether accounting for the seasonal and positional context of player performance affects predictive performance. Whereas the NBA study adjusted performance metrics for historical eras using values relative to period averages, the present study applies adjustment at the calendar season and positional group levels.

For each professional metric included in normalization, a reference population was defined comprising players in the same positional group and calendar season who accumulated at least 450 minutes in one of the eight selected leagues. The reference population combined all eight leagues, and separate distributions were not constructed for individual leagues.

Normalization was performed at the player–league–season record level, before aggregation to research seasons and before construction of features spanning the observation window. Each metric first underwent a transformation selected according to its distributional characteristics, followed by robust normalization using the median and interquartile range of the relevant reference population:

\[
z=\frac{T(x)-\operatorname{median}(T(X_{\mathrm{ref}}))}
{\operatorname{IQR}(T(X_{\mathrm{ref}}))/1.349}
\]

where \(T(x)\) is the metric value after the selected transformation, and \(X_{\mathrm{ref}}\) represents values of the same metric in the reference population corresponding to the relevant season and positional group. Depending on the metric, transformations included retaining the original scale, logarithmic transformation, square-root transformation, or specific adjustments for percentage metrics.

Thus, a normalized value expresses a player's performance level relative to the distribution of players in the same position and season. Following normalization, the same merging and aggregation procedures used for the raw representation were applied.

Normalization was applied to the professional performance metrics included in the adjustment specification. Participation and contextual features, market value, transfer history, age, height, and injuries retained their original values.

Furthermore, Z-scores were not calculated for features used as weights or as the basis for weighted averages when aggregating data from multiple seasons into a single observation-window record. These features must retain nonnegative values to support the aggregation calculations. Converting them to Z-scores could produce negative values, which are unsuitable as weights in weighted-average calculations and could distort the aggregated results. Accordingly, these features retained their original scales in the normalized representation as well.

The same players, outcome classes, observation windows, and candidate features were retained in the normalized representation.

The adjustment was performed without using career class labels. However, the reference distributions were calculated in advance using all eligible players in the corresponding seasons and positional groups, rather than being re-estimated within each training fold. Consequently, seasonal records belonging to some players later assigned to the test set also contributed to the calculation of normalization parameters. This characteristic of the procedure was considered when interpreting the comparison between representations.

The two representations were processed separately, and a paired comparison of their results was performed only after training, evaluation, and analysis had been completed.

## 5.3. Training and Test Data Split

The study population comprises 2,101 players. The data were split once at the player level, using approximately 80% for training and 20% for testing. The resulting sets contained 1,680 training players (TRAIN) and 421 held-out test players (TEST).

The split was stratified according to the combination of each player's positional group in RS1 and their future career class. The purpose of stratification was to preserve, as closely as possible, the original distribution of career classes within each positional group, particularly the representation of Superstar, which has a low prevalence in the study population. This means that the split was designed to reflect class frequencies in the research population rather than relying on a completely unrestricted random assignment that could have produced substantial differences in the representation of rare classes.

It is important to distinguish this stratification from the treatment of class imbalance using SMOTE, described in Section 5.5. Stratification was used exclusively to divide players into training and test sets while preserving class distributions; it did not create additional observations or alter class frequencies. SMOTE, by contrast, was subsequently applied during model training only to address class imbalance in the learning process.

The split was preserved across all four observation windows and both data representations. Thus, a player assigned to the training set remained in that set in every dataset in which they appeared, and a player assigned to the test set did not participate in model training or tuning in any dataset.

However, a player's positional group could change between observation windows according to the position in which they accumulated the most playing minutes during the relevant period. Therefore, although training or test assignment remained fixed, the number of players in each positional group could vary between windows.

The test set was kept separate throughout feature selection, hyperparameter tuning, and cross-validation. It was used to evaluate predictive performance only after these stages and final model training had been completed. The test set included 332 Regular players, 74 Elite players, and 15 Superstar players.

This separation enables evaluation on players who were not used to develop the models while maintaining a common basis for comparison across observation windows, algorithms, and data representations.

## 5.4. Preprocessing and Feature Selection

### 5.4.1. Missing-Value Imputation and Feature Scaling

Missing values were not imputed during the initial construction of the datasets, preserving the distinction between information actually observed and information that was unavailable. Missing-value imputation was performed as part of the training pipeline using the median value of each feature calculated from the data used to fit that pipeline.

The median was recalculated within each training fold, so validation and test observations were not used to determine imputation values.

For Logistic Regression and MLP, features were additionally standardized using `StandardScaler`. Random Forest and XGBoost were not subjected to this standardization because tree-based models do not require consistent feature scales in the same manner.

Imputation, feature selection, and scaling were incorporated into the training process to avoid using information from validation or test observations when fitting these procedures.

### 5.4.2. Feature Filtering Using ANOVA

Following the NBA study, feature selection consisted of two stages. In the first stage, a univariate ANOVA test was applied to examine the relationship between each feature and the three outcome classes.

An F-statistic was calculated for each feature, and features with F-values greater than 0.4 were retained. The objective was to remove features with particularly weak individual associations with the target while preserving the possibility of examining features that may not be prominent individually but could be informative when combined with others.

The test was applied exclusively to training data after missing-value imputation. The p-values associated with the F-statistics were recorded but were not used as an additional feature-selection criterion.

### 5.4.3. Reduction of Feature Correlations

In the second stage, correlations between features remaining after ANOVA filtering were examined. Pairs with an absolute Pearson correlation greater than 0.90 were considered highly dependent, and one feature from each such pair was removed.

When high dependence was identified, the feature with the higher F-statistic was retained. If further tie-breaking was required, a predetermined rule based on feature names was applied. This rule used lexicographic ordering—that is, a systematic comparison of feature names according to a fixed character order rather than their professional meaning or statistical content. Its purpose was to ensure consistent and reproducible decisions when F-statistics did not distinguish between features, independent of their order in the dataset.

The procedure was repeated until no remaining feature pairs exceeded the specified correlation threshold.

Unlike the NBA study, in which more easily interpretable metrics were preferred in some cases, the present study did not assign a general professional preference to one type of metric over another. Decisions were based on F-statistics calculated from the training data.

Both selection stages were repeated within each fold rather than relying on a predefined feature list selected using the entire dataset. After the final hyperparameters were selected, the feature-selection process was refitted using all training data for the relevant dataset.

This approach reduces redundancy between variables but does not guarantee the absence of statistical dependence among all retained features.

### 5.4.4. Feature Filtering Results

After applying the two feature-selection stages—ANOVA filtering and reduction of highly correlated features—final feature subsets were obtained for each combination of positional group, observation window, and data representation.

Table 8 presents the number of candidate features before filtering and the number selected afterward, separately for the original (raw) and normalized (normalized) representations.

**Table 8. Candidate feature counts before and after filtering, by positional group and observation window, for the raw and normalized representations.**

| Position | Observation window | Before filtering | After filtering — raw | After filtering — normalized |
|---|---|---:|---:|---:|
| Goalkeepers | RS1 | 21 | 17 | 18 |
| Goalkeepers | RS1–2 | 29 | 22 | 25 |
| Goalkeepers | RS1–3 | 30 | 23 | 25 |
| Goalkeepers | RS1–5 | 30 | 25 | 26 |
| Defenders | RS1 | 30 | 26 | 26 |
| Defenders | RS1–2 | 39 | 30 | 32 |
| Defenders | RS1–3 | 40 | 36 | 36 |
| Defenders | RS1–5 | 40 | 39 | 38 |
| Midfielders | RS1 | 32 | 23 | 23 |
| Midfielders | RS1–2 | 40 | 35 | 35 |
| Midfielders | RS1–3 | 41 | 38 | 38 |
| Midfielders | RS1–5 | 41 | 38 | 39 |
| Forwards | RS1 | 30 | 29 | 29 |
| Forwards | RS1–2 | 38 | 33 | 33 |
| Forwards | RS1–3 | 39 | 35 | 35 |
| Forwards | RS1–5 | 39 | 35 | 36 |

*Note: The post-filtering feature counts refer to subsets selected using the complete training data for each dataset after ANOVA and correlation reduction. Feature selection was repeated within each training fold during cross-validation.*

Table 8 shows that the number of candidate features increased with observation-window length, primarily because additional change and development features became available when multiple seasons were observed. A substantial proportion of candidate features was retained in both representations, while correlation reduction removed no more than two features in any dataset.

The selected feature subsets were highly similar across the two representations. Identical feature lists were obtained in eight of the 16 datasets, and the mean Jaccard similarity between lists was 0.9627. Nevertheless, some datasets differed in the number or identity of selected features because normalization changed metric values and their distributions.

## 5.5. Handling Class Imbalance

The distribution of career classes is imbalanced: 1,653 players were classified as Regular, 374 as Elite, and 74 as Superstar. The imbalance is particularly pronounced for Superstar, which represents approximately 3.5% of the study population.

Under such conditions, a model favoring the majority class may achieve relatively high overall accuracy while struggling to identify players belonging to minority classes. Therefore, two methods for handling class imbalance were examined, following the NBA study.

The first method was SMOTE, which generates synthetic training observations for underrepresented classes through interpolation between existing observations (Chawla et al., 2002). The second was class-weighted learning, in which higher weights are assigned to players from minority classes according to their frequency in the training data.

The choice between these methods was included in the hyperparameter tuning process for each algorithm rather than selecting a single method in advance for all models. SMOTE used five neighbors by default, with the number adjusted when the number of observations in a minority class was insufficient. In goalkeeper datasets, four neighbors were used according to the size of the minority class in the training data.

SMOTE was applied only to training observations, after missing-value imputation and feature selection and before standardization in algorithms requiring scaling. Synthetic observations were not added to validation or test sets.

Comparing SMOTE with class weighting allowed two approaches to minority-class learning to be considered without altering the distribution of players in the test set.

## 5.6. Algorithms and Hyperparameter Tuning

The four selected algorithms correspond to those examined in the NBA study and represent different approaches to learning from data. Their theoretical foundations were presented in Chapter 2; this section focuses on their implementation in the experiment.

**Logistic Regression** served as a baseline model, allowing predictive performance from a relatively linear model to be compared with models capable of representing more complex relationships.

**Random Forest** combines predictions from multiple decision trees and can learn nonlinear relationships and interactions between features.

**XGBoost** uses sequentially constructed trees, with each stage designed to improve predictions from preceding stages.

**MLP** is a multilayer neural network capable of learning nonlinear representations from combinations of input features.

A systematic Grid Search was performed for each algorithm according to the parameter ranges specified in the experimental protocol and summarized in Table 9.

**Table 9. Hyperparameters examined in the Grid Search and the resulting number of combinations per algorithm.**

| Algorithm | Hyperparameters examined | Number of combinations |
|---|---|---:|
| Logistic Regression | Regularization strength C: 0.01, 0.1, 1, 10; two class-balancing methods | 8 |
| Random Forest | 100–500 trees; unlimited maximum depth or depths of 10, 20, 50; minimum samples for splitting of 2, 5, 10; minimum leaf sizes of 1, 2, 5; maximum leaf nodes of 10, 20, 25, 30; two class-balancing methods | 1,440 |
| XGBoost | 100–500 trees; learning rates of 0.01, 0.1, 0.3, 0.4; maximum depths of 3–6; row subsampling of 0.8, 0.9, 1.0; two class-balancing methods | 480 |
| MLP | Six architectures with one to three hidden layers; ReLU and tanh activations; batch sizes of 16, 32, 64; two class-balancing methods | 72 |
| Total | | 2,000 |

For the MLP, the architectures included one hidden layer containing 64, 128, or 300 units; two hidden layers containing [128, 64] or [300, 128] units; and three hidden layers containing [300, 128, 64] units. The output layer consisted of three neurons with a Softmax activation function corresponding to the three career classes. The network was trained for 100 epochs using the Adam optimizer without early stopping.

In total, 2,000 hyperparameter combinations across the four algorithms were examined in each complete tuning procedure. The same search spaces were used for all positional groups, observation windows, and data representations.

A single criterion was used to select the hyperparameter combination for each algorithm: the One-vs-Rest macro-averaged area under the receiver operating characteristic curve (Macro ROC AUC). When combinations achieved identical scores, predefined tie-breaking rules favored simpler model structures where possible and did not rely on test-set performance.

Using the same tuning criterion for all algorithms was intended to ensure consistent comparisons even when their internal learning procedures differed.

## 5.7. Cross-Validation, Model Selection, and Final Evaluation

### 5.7.1. Cross-Validation

Predictive performance was evaluated using stratified cross-validation on the training set only. Following the NBA study, the initial design specified ten folds while preserving the career class distribution as closely as possible in each fold.

In the goalkeeper datasets, there were only eight Superstar players in the training set. Therefore, eight folds were used for this positional group to ensure valid representation of the minority class within each fold. Ten folds were used for defenders, midfielders, and forwards.

The same folds were defined in advance and preserved across all four algorithms and both data representations. Consequently, model comparisons were based on the same training and validation observations.

### 5.7.2. Internal Tuning and Performance Evaluation

Within each outer fold, its training portion was divided again into an internal fitting set and an internal validation set using an 80%–20% split. All hyperparameter combinations were evaluated on this internal division, and the combination yielding the highest Macro ROC AUC was selected for that fold.

After parameter selection, the model was retrained on the complete training portion of the outer fold and evaluated on the outer validation portion, which had not participated in tuning. Missing-value imputation, feature filtering, correlation reduction, and class-imbalance handling were repeated within each training stage without using validation data to fit these procedures.

This design separates hyperparameter tuning from model performance evaluation. Cross-validation performance was summarized using the mean and standard deviation across outer folds.

### 5.7.3. Training the Final Models

After cross-validation was completed, a final hyperparameter search was performed for each combination of positional group, observation window, and algorithm. This search used a fixed internal division of the complete training set rather than selecting an algorithm according to its performance on the test set.

The selected configuration was retrained using all training data relevant to the dataset. This procedure produced 64 final models for each data representation.

Every final model was evaluated once on the held-out test set after all training and tuning decisions had been completed. These results were used for final predictive performance evaluation. No subsequent parameter adjustment, feature selection, or model retraining was performed in response to test results.

All four algorithms were retained in the comparisons for each of the 16 datasets. Therefore, identifying the leading algorithm in the results is a retrospective description of the performance of models already trained and evaluated, not an additional model-selection stage using the test set.

## 5.8. Performance Evaluation Metrics

Given the imbalance among career classes, predictive performance cannot be evaluated using overall accuracy alone. Following the NBA study, two primary complementary metrics were selected: Macro ROC AUC and Macro Average Precision.

### 5.8.1. Macro ROC AUC

ROC AUC evaluates a model's ability to rank observations belonging to a particular class above observations not belonging to that class.

The metric was calculated using the One-vs-Rest approach, in which each of the three career classes is evaluated separately against the other two. The three resulting ROC AUC values were then averaged without weighting by class prevalence.

A higher value indicates better discrimination between classes but does not necessarily imply high accuracy in assigning each player to their final predicted career class.

### 5.8.2. Macro Average Precision

The second metric is Average Precision (AP), which summarizes the relationship between Precision and Recall across different decision thresholds. This metric is particularly important when a class is rare because it reflects the ability to identify its members without producing excessive false-positive predictions.

As with ROC AUC, AP was calculated separately for each of the three classes using the One-vs-Rest approach. The three class-specific AP values were then averaged without weighting.

In accordance with the selected computational implementation, the metric was calculated using Average Precision, maintaining consistency with the calculation approach employed in the NBA study.

Alongside AP values, a baseline reflecting class prevalence was reported to support interpretation of model performance relative to the frequency of each class.

### 5.8.3. Supplementary Evaluation Metrics

In addition to the two primary metrics, Precision, Recall, and F1 were calculated for each career class, together with their macro averages.

Precision measures the proportion of players predicted to belong to a particular class who actually belong to it. Recall measures the proportion of actual members of that class correctly identified. F1 combines Precision and Recall through their harmonic mean.

Accuracy, representing the proportion of correct predictions among all predictions, was also calculated. Because of the imbalanced class distribution, Accuracy was used as a supplementary descriptive metric rather than the primary criterion for assessing model quality.

Reporting class-specific metrics makes it possible to identify cases in which a model achieves strong ranking performance for Superstar but struggles to classify actual Superstar players correctly.

### 5.8.4. Comparison Across Positional Groups

Because separate models were trained for the four positional groups—goalkeepers, defenders, midfielders, and forwards—performance was evaluated at two levels: separately for each positional group and in aggregate across all four groups.

At the group level, performance metrics were calculated independently for each positional group, for every combination of observation window, algorithm, and data representation. The metrics included Macro ROC AUC, Macro Average Precision, Accuracy, and Precision, Recall, and F1 for each career class, together with their macro averages. These results are presented separately for the four positional groups to enable examination of differences in predictive performance across positions.

At the aggregate level, overall performance metrics were calculated by combining the results of the four positional groups for each observation-window, algorithm, and data-representation combination. The aggregation procedure depended on the metric.

Precision, Recall, and F1 were calculated by concatenating the true labels and categorical predictions of players from the four positional groups into a common dataset. Based on this combined dataset, the metrics were calculated for each career class and then macro-averaged. Accuracy was also calculated using the pooled categorical predictions.

In contrast, ROC AUC and Average Precision, which are based on predicted probabilities, were first calculated separately for each positional group and subsequently aggregated using appropriate weighting. This approach was adopted because no calibration procedure was performed that would justify assuming probabilities produced by separately trained models were on a common comparable scale.

For aggregate ROC AUC, position-stratified aggregation was used. For each career class, ROC AUC values from the four positional groups were weighted according to the number of possible positive–negative observation pairs within each group. The three resulting class-specific values were then averaged equally to obtain aggregate Macro ROC AUC.

For Average Precision, weighting was based on the number of positive observations in each positional group, separately for each career class. The three resulting class-specific values were then averaged equally to obtain aggregate Macro Average Precision, alongside the corresponding baseline.

Accordingly, the results chapter presents both the separate performance metrics for each of the four positional groups and the aggregate metrics obtained through pooling categorical predictions or weighting group-level metrics, as appropriate. This enables the predictive performance of each positional group to be examined alongside an overall evaluation without directly comparing predicted probabilities from different models.

## 5.9. Explainability and Feature Importance Analysis

### 5.9.1. SHAP Value Calculation

Following the NBA study, SHAP was used to examine the features influencing model predictions. The analysis was conducted for the three nonlinear algorithms—Random Forest, XGBoost, and MLP—while Logistic Regression was retained as a baseline without a separate SHAP analysis.

For each data representation, 48 final models were analyzed, corresponding to three algorithms, four positional groups, and four observation windows.

SHAP values were calculated on the test set using models trained previously, without retraining. The analysis used `shap.Explainer` with the models' `predict_proba` function. For all examined models, the mechanism implemented `PermutationExplainer`, which estimates feature contributions to predictions independently of the algorithm family.

The SHAP background population was derived from training observations after preprocessing and feature selection, with a sample of up to 100 background observations. Explanations were calculated in the final feature space used by each model rather than in the full candidate feature space before filtering.

### 5.9.2. Feature Importance Ranking

To determine a feature's overall importance within a model, the mean absolute SHAP value was calculated for each class, and the three class-specific means were then summed. A feature was therefore ranked as prominent when its contribution to model predictions was relatively large, regardless of the direction of its effect on a particular class.

Because the number of selected features differs between positional groups and observation windows, numerical feature ranks cannot be compared directly across models. Each rank was therefore transformed into a rank percentile:

\[
\text{rank\_percentile}=1-\frac{\text{rank}-1}{n_{\text{selected}}-1}
\]

where a rank of 1 identifies the most important feature and \(n_{\text{selected}}\) is the number of features selected for that model. Higher values indicate a higher relative position in the ranking.

This transformation enables the relative prominence of features to be compared across models with different feature counts. Nevertheless, comparisons of individual features were restricted to relevant positional groups, whereas broader comparisons were based on the feature families defined in Chapter 4.

Features not included in a particular model following feature selection were not assigned an artificial rank or an importance value of zero. Average importance was calculated only over models in which the feature was relevant and actually selected.

### 5.9.3. Examining the Research Hypotheses Using SHAP

The explainability analysis was used primarily to examine hypotheses concerning the types of information underlying model predictions.

For H2, the relative prominence of advanced and traditional performance metrics was compared. Comparisons used the rank percentiles of selected features and were examined separately by positional group, observation window, and algorithm. The prominence of features describing development over the observation window was also examined, following the developmental component defined in the hypothesis.

For H2B, which extends beyond the NBA study, the relative importance of market value and transfer features was examined, including their consistency across models and observation windows.

Interpretation of SHAP analyses was restricted to the contributions of features to predictions produced by the evaluated models. Feature-family ablation experiments involving retraining models without particular families were not conducted. Therefore, the rankings do not establish how predictive performance would have changed if those features had been excluded.

In particular, when market value features receive high importance, the partial conceptual overlap between early market value and economic criteria used to define future career classes must be considered, as discussed in Section 4.6.4.

## 5.10. Misclassification Analysis

In addition to quantitative performance metrics, misclassification analysis was conducted, focusing on cases with substantial disagreement between a player's assigned career class and the model's prediction.

Following the NBA study, which examined cases of high-status players incorrectly classified into lower classes, the present study focused particularly on errors involving the two extreme career classes: Regular and Superstar.

Three types of cases were examined: Superstar players classified as Regular, Regular players classified as Superstar, and Superstar players classified into any class other than Superstar. The third category includes some cases from the first category, so these analyses represent different perspectives on errors and are not combined into a single count of independent cases.

For the selected cases, actual class, predicted class, predicted probabilities for all three classes, player features, and SHAP contributions were retained where available.

The analysis was intended to identify situations in which early-career characteristics did not adequately reflect later professional status and to examine possible patterns of incorrect predictions across positional groups and observation windows.

Because the number of Superstar players in the test set is small, the case analysis primarily serves to illustrate and explain model behavior rather than support general statistical conclusions about all players in this class.

## 5.11. Algorithm Comparison and Statistical Analysis

Differences between the four algorithms were examined using the Friedman test (Friedman, 1937), following the NBA study. This test is suitable for comparing multiple algorithms evaluated on the same experimental units.

In the present study, the comparison units were the outer cross-validation folds, which were shared across the four algorithms in each dataset. Testing was performed separately for every positional group and observation window using two metrics: Macro ROC AUC and Macro F1.

Because there were 16 datasets, 16 Friedman tests were conducted for each metric within each data representation. To address multiple testing, the Holm correction (Holm, 1979) was applied separately to each metric family, with a significance threshold of 0.05 for the omnibus tests.

When a Friedman test remained significant after Holm correction, a Nemenyi post hoc test (Nemenyi, 1963) was performed to identify pairs of algorithms with statistically significant differences. Following the NBA study, a significance level of 0.10 was used for the post hoc comparisons.

The statistical tests relied exclusively on cross-validation results, not on the final test-set outcomes. This preserved the separation between statistical comparison of algorithms and evaluation of predictive performance on players held out of the training process.

The effects of observation-window length, the prominence of feature families, and differences between data representations were examined descriptively according to the research protocol. No separate significance tests were conducted for H1, H2, H2B, or H3.

## 5.12. Paired Comparison of Data Representations

After the experiments for the two data representations had been completed separately, a direct comparison of raw and normalized performance was conducted to examine H3.

The comparison relied on full correspondence between datasets: the same 2,101 players, the same career classes, observation windows, positional groups, algorithms, and training, validation, and test splits. The same search spaces, tuning rules, and evaluation metrics were also maintained.

For each combination of positional group, observation window, and algorithm, the difference between the normalized and raw representations was calculated:

\[
\Delta=\text{Performance}_{\mathrm{normalized}}-\text{Performance}_{\mathrm{raw}}
\]

A positive value indicates an advantage for normalized, whereas a negative value indicates an advantage for raw.

The comparison included 64 matched pairs of position-specific models and aggregate results by observation window, positional group, and algorithm. The primary metrics were Macro ROC AUC and Macro Average Precision, supplemented by additional performance measures.

Because the planned difference between the two experiments was the representation of professional performance data, the comparison was intended to examine whether adjustment for seasonal and positional context was associated with consistent improvements in predictive performance. However, it is a descriptive comparison between two modeling pipelines, not a causal test of the effect of normalization.

The comparison was performed using results already calculated and stored for both experiments. No additional training, tuning, or changes to the research definitions were performed in response to these results.

## 5.13. Validity Checks and Experimental Reproducibility

Control procedures were implemented throughout dataset construction, model training, and evaluation to maintain consistency and reliability.

These included verifying that player populations and outcome labels were identical across data representations, separating training and test observations at the player identifier level, and preserving cross-validation splits for reuse across algorithms.

Missing-value imputation, feature filtering, standardization, and class-imbalance handling were incorporated into training pipelines to prevent fitting these procedures using validation or test observations. The consistency between final feature subsets and the features actually used by the models was also checked.

For SHAP analysis, checks were performed to verify that explanations were calculated using the features actually selected and to assess consistency between SHAP values, baseline values, and model-predicted probabilities.

The test set was opened for evaluation only after hyperparameter tuning and final model training were completed. Evaluation results were retained without modification, and comparisons between representations were performed using fixed outputs from the two experiments.

These procedures were intended to ensure that predictive performance and explainability comparisons reflected the planned and implemented research protocol rather than decisions made after examining held-out test results.
