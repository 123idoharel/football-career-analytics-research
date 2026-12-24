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

# 1. Introduction

## 1.1. Background and Research Motivation

Assessing the development potential of football players is a complex task with significant professional and financial implications for clubs, scouting departments, and decision-makers in the football industry. Although a player's performance in a given season can be evaluated using statistical measures, predicting the level they will reach later in their career requires consideration of information accumulated over time, changes in performance, and the context in which they have played.

The increasing use of data collection systems makes it possible to describe football players through a wide range of features. Alongside traditional metrics, such as goals, assists, passes, and defensive duels, advanced metrics provide information about the quality of actions, probabilities of success, and performance relative to expectations. Additional information on playing time, injuries, movement between leagues, market value, and transfer history makes it possible to examine further dimensions of player development.

However, impressive performances early in a career do not guarantee long-term professional success. A player may demonstrate strong statistics during their first seasons without subsequently reaching an elite level, whereas another player may develop gradually and eventually achieve significant accomplishments. This raises the question of whether a player's future career status can be predicted using information available at relatively early stages of their career, and which features are most important for such predictions.

A relevant research framework was presented by Milošević et al. (2026) in *From Rookie to Contract Extension: Modeling NBA Player Career Trajectories with Machine Learning*. The authors investigated the prediction of three future career categories among NBA players using data from their first season, first three seasons, and first five seasons. The study compared machine learning algorithms, examined how observation-window length affects predictive performance, analyzed feature importance using SHAP, and compared raw data with data adjusted for different periods in the evolution of basketball.

The present study adopts the principles of this framework and adapts them to professional football. This adaptation requires consideration of substantial differences between the two sports. First, professional football careers unfold across leagues with different competitive standards rather than within a single major league. Second, playing positions differ considerably in the metrics relevant to their evaluation. For example, shot stopping and goal prevention are essential for assessing goalkeepers, whereas goal scoring and chance creation are primarily relevant to attacking players, and duels and defensive actions are particularly important for defenders. In addition, market values and player transfers provide information about a footballer's economic standing and career development.

Another difference concerns changes in the context in which performance is measured. Statistical measures may vary between seasons because of evolving playing styles, differences in player populations, or changes in the characteristics of available data. Similar to the examination of historical eras in the NBA study, this raises the possibility that adjusting performance metrics relative to players in the same season and positional group may provide a more suitable representation for prediction.

Based on these considerations, the present study investigates the prediction of future career status among 2,101 football players using four observation windows, four positional groups, four algorithms, and two data representations. Its objective is not to predict whether a player will win a particular award, such as the Ballon d’Or, but rather to classify future career status according to a predefined set of professional and economic criteria.

## 1.2. Research Gap and Problem Definition

One of the central challenges in predicting career trajectories is defining future success in a measurable and assessable manner. Whereas metrics such as goals, assists, and playing minutes describe specific aspects of player performance, professional status over the course of a career is a broader concept that cannot be captured by a single measure. Therefore, evaluating the ability to predict future career status requires a target variable based on consistent, verifiable criteria that reflect professional achievements, participation at high competitive levels, and recognition of a player's standing.

An additional methodological challenge concerns separating the information used to generate predictions from the information used to determine career outcomes. To evaluate predictive ability, the input data must reflect only information available by the prediction date, whereas career status must be determined using a separate, subsequent period. Furthermore, when the length of future follow-up differs between players, their opportunities to accumulate repeated achievements may also differ. Consequently, the definition of the outcome window and the amount of observed information are important when interpreting the study's results.

Accordingly, the research problem is defined as a multiclass classification task: predicting a player's future professional career status using information collected during an early observation window, based on a consistent definition of career categories. The target variable comprises three classes—Regular, Elite, and Superstar—determined according to professional and economic criteria observed during Research Seasons 6 through 10, to the extent that these seasons are available. This definition enables predictive performance to be evaluated against a common research target even when the amount of available early-career information varies.

## 1.3. Research Objectives

The primary objective of this study is to investigate the extent to which the future career status of football players can be predicted from early-career information, and to evaluate how data characteristics, observation-window length, and data representation relate to predictive performance.

Five complementary objectives were defined:

1. To construct a dataset that separates early-career player information from evidence of later success, using consistent definitions of research seasons, observation windows, and future career classes.
2. To compare the predictive performance of Logistic Regression, Random Forest, XGBoost, and a Multilayer Perceptron across four positional groups.
3. To examine how predictive performance changes when the available information covers one, two, three, or five research seasons.
4. To analyze the explanatory importance of traditional and advanced performance metrics, developmental features, and economic information related to market values and player transfers.
5. To compare two data representations: a raw representation and a representation in which professional performance metrics are adjusted to seasonal and positional distributions, while maintaining a consistent experimental protocol.

Together, these objectives enable the examination of both predictive performance and the characteristics of the information underlying the models' predictions within a unified and reproducible research framework.

## 1.4. Research Hypotheses

Following the NBA study, the present research focuses on three primary hypotheses alongside an additional hypothesis tailored to the characteristics of the football transfer market.

**H1 — Effect of observation-window length.** As the amount of information available about a player during the early stages of their career increases, the ability to predict their future career status improves. This hypothesis is examined by comparing observation windows covering one, two, three, and five research seasons.

**H2 — Importance of advanced metrics and developmental information.** Advanced professional performance metrics and information describing player development throughout the observation window provide meaningful explanatory importance relative to traditional and basic professional measures. This hypothesis consists of two components: the first compares the importance of advanced and traditional performance metrics, following the NBA study; the second focuses on the importance of changes and developmental trends over time and constitutes an extension specific to the football study.

**H2B — Importance of economic player information.** Information about a player's market value and transfer history provides a prominent and consistent explanatory signal for predicting future career status. This hypothesis is a football-specific extension. Because future market value is also used in some of the criteria determining the outcome classes, its importance must be interpreted with consideration of the conceptual overlap between certain input features and the target definition.

**H3 — Effect of adjustment for seasonal and positional context.** A representation in which professional performance metrics are adjusted relative to players in the same season and positional group improves predictive performance compared with the raw representation. This hypothesis is conceptually parallel to the comparison between raw and era-adjusted data in the NBA study but uses a different adjustment method tailored to the present football dataset.

The hypotheses are examined using predictive performance metrics and feature-importance analyses in accordance with the experimental design. Conclusions regarding the hypotheses are based on predefined descriptive evidence. The statistical tests in this study are intended to compare algorithms rather than to test the statistical significance of the four hypotheses.

## 1.5. Research Contributions

The present study extends the career trajectory prediction framework introduced in the NBA study and adapts it to professional football through the development of a dedicated dataset, a systematic comparison of models and data representations, and an analysis of the factors influencing model predictions. Its principal contributions are as follows.

First, the study introduces a structured dataset for predicting the future career status of football players, comprising 2,101 players and 65 candidate features. The dataset combines professional, demographic, and economic information from eight European leagues while separating early-career data from criteria used to determine success during a later period. Its adaptation to football includes the definition of three career classes and separate modeling of four positional groups, reflecting differences in the performance metrics relevant to each role.

Second, the study provides a systematic experimental comparison of career trajectory predictions at different stages of player development. Four machine learning algorithms are evaluated across four observation windows covering one, two, three, and five research seasons. The addition of a two-season window and features describing changes over time extends the original framework and enables prediction to be examined at additional career stages.

Third, the study conducts a controlled comparison between two representations of professional performance data: a raw representation and a representation adjusted to the distribution of players in the same season and positional group. The comparison uses the same population, outcome classes, and training and evaluation splits, enabling direct examination of differences in predictive performance associated with data representation.

Finally, the study extends the explanatory analysis of predictive models using SHAP, examining the importance of traditional and advanced professional metrics, developmental features, and economic information on market values and transfers. Combining this analysis with misclassification analysis and comparisons between data representations makes it possible to identify features and patterns shared across models, alongside findings that are sensitive to data representation and the career stage being examined.

## 1.6. Structure of the Paper

Chapter 2 presents the theoretical background on machine learning methods and model explainability. Chapter 3 reviews previous research on career prediction and football data analytics. Chapter 4 describes the data sources, study population, career class definitions, and construction of features and datasets. Chapter 5 details the experimental design, training procedures, and evaluation metrics. Chapter 6 presents the results and discusses the findings, while Chapter 7 addresses the conclusions, limitations, and directions for future research.

# 2. Theoretical Background: Machine Learning and Explainability

## 2.1. Machine Learning and Classification Tasks

Machine learning is a field concerned with developing methods that enable models to learn patterns from data and use them for prediction or decision-making without requiring every rule to be explicitly specified. The learning process involves parameter estimation or optimization of an objective function to identify relationships between input features and the target outcome (Jordan and Mitchell, 2015).

Three major approaches are commonly distinguished: supervised learning, in which target labels are available; unsupervised learning, which aims to identify structures and patterns in unlabeled data; and reinforcement learning, in which an agent learns to select actions based on rewards received from its environment. The present study employs supervised learning, specifically multiclass classification.

In classification tasks, a model learns from labeled examples how to assign observations to predefined classes. In career trajectory prediction, the input features describe early-career player information, whereas the label represents the player's status during a subsequent period. Although the career classes in this study have a conceptual ordering, the algorithms treat them as distinct categories rather than as ordered levels in an ordinal classification model.

Machine learning models differ in their complexity and ability to represent relationships between variables. Linear models rely on relatively simple structural assumptions, whereas tree-based models and neural networks can learn nonlinear relationships and complex interactions. However, greater complexity may complicate the interpretation of predictions and increase the risk of overfitting. It is therefore necessary to examine both predictive performance and the ability to explain model decisions.

## 2.2. Classification Algorithms

The study compares four algorithms representing different supervised learning approaches: Logistic Regression as a linear model, Random Forest and XGBoost as tree-based models, and a Multilayer Perceptron neural network.

Two major approaches to ensemble learning are Bagging and Boosting. In Bagging, multiple models are trained on different samples of the data, and their predictions are combined to improve prediction stability and reduce variance. In Boosting, models are constructed sequentially, with each stage intended to improve the combined predictions of the preceding stages. This distinction underlies the difference between Random Forest and XGBoost.

### 2.2.1. Logistic Regression

Logistic Regression is a statistical classification model in which the probability of belonging to a target class is calculated from a linear combination of input features. In the multiclass setting, the Softmax function can be used to transform linear scores into probabilities that sum to one (Bishop, 2006).

The model is relatively interpretable because the coefficients assigned to its input features can be examined. However, without appropriate feature engineering, its ability to represent nonlinear relationships and complex interactions is limited.

In the present study, Logistic Regression serves as a benchmark against which more complex algorithms are compared. This makes it possible to assess whether the additional flexibility of other models translates into improved predictive performance.

### 2.2.2. Random Forest

Random Forest is an ensemble algorithm that combines numerous decision trees. Each tree consists of decision nodes that partition the data according to feature values and leaf nodes that produce predictions. The trees are constructed using random samples of observations and subsets of features to reduce dependence among them (Breiman, 2001).

In classification, predictions may be combined through tree voting or by averaging predicted probabilities. When the probabilities produced by individual trees are averaged, the forest's probability estimate for class \(c\) can be expressed as:

\[
\hat{p}_c(x)=\frac{1}{B}\sum_{b=1}^{B}\hat{p}_{b,c}(x)
\]

where \(B\) is the number of trees and \(\hat{p}_{b,c}(x)\) is the probability assigned by tree \(b\) to class \(c\) for observation \(x\).

Combining numerous trees enables Random Forest to capture nonlinear relationships and interactions between features while reducing the variability associated with a single decision tree. Key parameters affecting its complexity include the number of trees, tree depth, the minimum number of observations required to split a node or form a leaf, and the number of features considered at each split.

### 2.2.3. XGBoost

XGBoost is an ensemble algorithm based on Gradient Boosting, in which decision trees are added sequentially to an existing model (Chen and Guestrin, 2016). At each stage, a new tree is constructed to reduce the loss function by progressively correcting the predictions of the combined model.

Unlike Random Forest, in which trees are constructed largely independently, Boosting establishes a relationship between successive learning stages. New trees are trained according to the errors or gradients of the objective function from previous stages.

XGBoost incorporates regularization and optimization mechanisms that control model complexity and improve training efficiency. Its principal parameters include the number of trees, their depth, learning rate, and observation subsampling ratio. Their selection influences the balance between fitting the training data and generalizing to new observations.

Like Random Forest, XGBoost can learn nonlinear relationships and feature interactions, but it does so through a different learning mechanism. Comparing these algorithms makes it possible to evaluate two major approaches to ensemble learning.

### 2.2.4. Multilayer Perceptron

An artificial neural network consists of computational units connected by learned weights. Each unit receives input values, calculates their weighted sum, and passes the result through an activation function. The operation of an individual neuron can be expressed as:

\[
h_j=f\left(\sum_i w_{ji}x_i+b_j\right)
\]

where \(x_i\) represents the input values, \(w_{ji}\) the weights, \(b_j\) the bias term, and \(f\) the activation function.

A Multilayer Perceptron (MLP) consists of an input layer, one or more hidden layers, and an output layer. Combining multiple layers and nonlinear activation functions enables the network to learn complex relationships that cannot be represented by a simple linear model.

During training, the weights are updated to minimize the loss function, typically using gradient-based optimization (Rumelhart et al., 1986). The network's learning capacity depends on factors including the number of layers, the number of neurons in each layer, the activation function, learning rate, and number of training epochs.

In the present study, the network is used to classify players into three career classes and represents a neural-network approach in comparison with linear and tree-based models.

## 2.3. Explainable Artificial Intelligence

Alongside the requirement for strong predictive performance, there is a growing need to understand how machine learning models generate their predictions. This need is particularly important when predictions may support professional and financial decisions. Complex models, including ensembles and neural networks, may produce accurate predictions, but their decision-making processes are not always transparent to users.

Explainable Artificial Intelligence (XAI) encompasses methods for examining relationships between input features and model outputs. These methods help identify which features receive importance in predictions, how they are associated with the direction of predictions, and whether consistent patterns emerge across observations.

In career trajectory prediction, model explainability may help clarify which player characteristics are associated with predictions of future career status. In addition to evaluating predictive performance, it is possible to examine whether predictions rely primarily on traditional performance metrics, advanced metrics, developmental features, or economic information.

However, a distinction must be made between explaining a prediction and establishing a causal relationship. Explanation methods describe how a model uses learned information; they do not prove that a particular feature causes a change in the outcome. Similarly, high feature importance does not, by itself, establish a feature's contribution to improving predictive performance.

## 2.4. Model Explainability Using SHAP

SHAP, an acronym for SHapley Additive exPlanations, is based on Shapley values from cooperative game theory (Lundberg and Lee, 2017). Under this framework, each input feature is treated as a participant in the prediction process, and its Shapley value describes its attributed contribution to the model output relative to a reference value.

The method uses an additive representation of predictions in which the model output is decomposed into a baseline value and contributions attributed to individual features. For class \(c\), this relationship can be expressed as:

\[
\hat{p}_c(x)\approx\phi_{0,c}+\sum_{j=1}^{M}\phi_{j,c}(x)
\]

where \(\hat{p}_c(x)\) is the probability assigned by the model to class \(c\), \(\phi_{0,c}\) is the reference value, and \(\phi_{j,c}(x)\) is the contribution attributed to feature \(j\) for the observation. In the present study, these explanations refer to the probabilities produced by the model.

The exact computation of Shapley values may require evaluating a very large number of feature combinations. Consequently, complex models commonly employ approximation algorithms and methods, including approaches designed for tree-based models and general approaches based on sampling or permutations.

In multiclass classification, SHAP values can be calculated separately for each class. To derive a measure of global importance, the mean absolute contribution of a feature can be calculated across observations. This quantity reflects the average magnitude of the feature's contribution to model output, irrespective of its direction for any particular observation.

In the present study, SHAP is used to explain Random Forest, XGBoost, and MLP models. This analysis enables feature importance to be examined for the different career classes and facilitates comparisons of importance patterns across models. Details concerning the explanation algorithm actually used, reference population, explained observations, and aggregation of feature importance are provided in Chapter 5.

Finally, SHAP values reflect relationships learned by the model from training data rather than the causal effects of player characteristics on future success. Accordingly, the explanatory analysis serves to interpret model predictions, not to establish causal conclusions about career trajectories.

# 3. Literature Review

The growing availability of detailed performance data has contributed to the increasing adoption of machine learning in professional football. Such methods support player evaluation, talent identification, and recruitment by identifying patterns that are difficult to capture through conventional performance indicators or subjective assessment alone. In particular, historical player data provide a basis for examining whether early-career characteristics carry information about subsequent professional development.

Predicting a career trajectory, however, differs from evaluating current performance. Professional development is influenced by age, playing position, competitive environment, team context, and opportunities for participation. Previous studies have also operationalized professional success in different ways, ranging from improvements in performance metrics and progression to higher-level competitions to increases in market value or the attainment of elite status. Findings from these different prediction tasks are therefore not directly comparable, and reported accuracies cannot be read as competing estimates of a single quantity.

This chapter reviews three research areas relevant to the present study. Section 3.1 examines approaches to predicting player performance and career development, with attention to prediction targets and temporal horizons. Section 3.2 examines performance representation and contextual normalization, including the implications of playing position, participation, and seasonal variation. Section 3.3 considers explainable machine learning and its use in identifying the features associated with model predictions. Section 3.4 synthesizes these findings and positions the present research in relation to the existing literature.

## 3.1. Player Performance and Career Prediction

Predicting the future performance and professional development of football players has become an established research direction in sports analytics, with applications in identifying promising players, assessing development prospects, and supporting recruitment. Although these studies share an interest in extracting predictive information from historical observations, they differ substantially in how they define future success, in their prediction horizons, and in their modeling approaches.

Arndt and Brefeld (2016) proposed a multitask regression framework for predicting future player performance. Their approach learns individual player models as offsets to a general model, allowing the framework to exploit information from the broader player population while accommodating individual variation. The authors developed multitask variants of Ridge Regression and ε-Support Vector Regression, identified relevant features through a modified recursive feature elimination strategy, and evaluated the framework on data from the German Bundesliga. The contribution of this work lies in demonstrating that future performance can be modeled as a combination of shared and individual patterns rather than through a single developmental relationship assumed to hold for all players. The prediction task, however, was formulated as regression over quantitative performance measures rather than classification into long-term career categories.

A different formulation was investigated by Barron et al. (2018), who examined whether technical performance indicators could predict the competitive level at which professional footballers would play in the following season. Their study analyzed 966 outfield players from the English Football League across 347 indicators describing the number, accuracy, and consistency of passes, tackles, possessions regained, clearances, and shots. Players were assigned to one of three categories according to where they completed most of their match time in the subsequent season: movement to a lower league (n = 209), continued participation in the Football League Championship (n = 637), or progression to the Premier League (n = 120). The models correctly predicted between 61.5% and 78.8% of players' league status.

The study demonstrated that objective performance indicators carry information relevant to subsequent professional progression. The selected outcome, however, was the competitive level at which a player participated in the following season. Although league progression is a meaningful indicator of professional development, it also reflects recruitment opportunities, club decisions, and other contextual factors that do not necessarily express a player's individual quality, and the prediction horizon was limited to one subsequent season.

Barron et al. (2020) extended this direction by examining the role of playing position. Using the same sample of 966 outfield players who completed a full match in the Football League Championship during the 2008/09 or 2009/10 season, the authors analyzed 340 performance, biographical, and esteem variables through a stepwise artificial neural network approach, with players split across five playing positions. The models correctly predicted between 72.7% and 100% of test cases, with a mean of 85.9% across models and a mean test error of 6.3%. Variables related to passing, shooting, regaining possession, and international appearances were identified as key predictors. The wide range across individual position-specific models indicates that the reported mean should be interpreted with the limited number of cases per position in mind.

Beyond its predictive results, this work established the importance of accounting for positional differences: an indicator that is informative for a forward may carry a different interpretation or predictive contribution for a defender or midfielder. As in the earlier study, however, the outcome represented subsequent league status rather than the level of professional achievement attained across a career.

Alongside research addressing future outcomes, other work has developed more comprehensive measures of current performance. Pappalardo et al. (2019) introduced PlayeRank, a data-driven framework for multidimensional and role-aware evaluation of football players, built on a dataset of millions of match events spanning four seasons of 18 prominent competitions. The framework assesses performance through combinations of indicators selected according to the player's role, and was evaluated both against alternative ranking algorithms and against evaluations made by professional scouts, outperforming the compared methods.

The significance of PlayeRank lies in treating professional performance as a multidimensional construct that no single conventional statistic adequately represents, and in demonstrating that positional responsibilities matter when assessing player quality. Its objective, however, was the evaluation and ranking of observed performance rather than the prediction of career outcomes several years ahead. Its contribution to career prediction research is therefore principally methodological, concerning feature representation and role-specific assessment.

A more direct investigation of future development was presented by van Arem et al. (2025), who assessed explainable machine learning models for forecasting the quality and transfer value of professional footballers one year ahead. Training on two datasets of indicators describing player quality and value in historical settings, the authors identified the random forest as the most suitable model, both for its predictive accuracy and because the bagging procedure yields a natural method for quantifying uncertainty — a property the authors emphasize for practitioner-facing applications such as recruitment and transfer decisions. The study also showed that player development contains nonlinear patterns and interactions between variables, and that time-series information is informative for modeling performance.

This research advanced beyond retrospective assessment by explicitly forecasting future change. The predicted outcomes, however, were continuous measures of quality and value over a one-season horizon. Forecasting change in such measures differs from predicting the professional standing a player attains over a longer period.

Klaiber and Rössle (2026) proposed an integrated framework combining player evaluation with the prediction of future top-player status. The authors constructed an interpretable combined rating that accounts for performance from both team and individual perspectives, assessed it against the criteria of objectivity, reliability, and validity, and reported a root mean squared error of 0.486 on an out-of-sample retrodiction test. Building on this rating, they developed a machine learning ensemble estimating the likelihood that a player becomes a top player, achieving a balanced accuracy of 83.90%.

The contribution of this study is the integration of multidimensional assessment with forward-looking classification. Its predictive objective, however, was binary — distinguishing top players from other players — and did not differentiate among multiple levels of long-term achievement such as established professionals, elite performers, and players of exceptional standing.

Taken together, these studies provide substantial evidence that historical player characteristics support predictions of future performance and professional progression, and they establish the relevance of individual variation, positional context, and nonlinear relationships. The reviewed approaches nevertheless operationalize future success through markedly different outcomes: quantitative performance values, subsequent league status, economic value, and binary top-player classification. Because these studies differ in population, target definition, class distribution, prediction horizon, and evaluation metric, their reported accuracies are not mutually comparable, and successful prediction of next-season performance or league status does not establish an ability to distinguish among several levels of long-term career achievement. The literature therefore supports career prediction from early performance data while leaving scope for a systematic examination of multiclass long-term outcomes across different early-career observation windows and feature representations.

## 3.2. Football Performance Representation and Data Normalization

Quantifying football performance is methodologically difficult because players operate under different positional, tactical, and competitive conditions. Conventional statistics — goals, assists, passes, tackles, ball recoveries — describe player activity, but their observed values are also shaped by playing time, positional responsibilities, team playing style, competitive environment, and the opportunities available to perform particular actions. Raw indicators therefore do not automatically provide a comparable representation of quality across contexts, and the construction and transformation of features can influence both the professional interpretation of the data and the relationships a model learns.

Pappalardo et al. (2019) addressed positional responsibility directly through the role-aware structure of PlayeRank, which weights the relevance of individual actions differently across playing roles rather than evaluating all players against identical criteria. Finishing and chance creation may be particularly informative for attacking players, whereas defensive actions and ball recovery may be more relevant for defenders. This illustrates that meaningful assessment requires attention to the professional interpretation of indicators rather than to their numerical magnitude alone, though role-aware evaluation of observed performance does not by itself establish that any given transformation will improve prediction of future outcomes.

Decroos et al. (2019) examined contextual information through two contributions: a language for describing individual player actions on the pitch, and a framework for valuing any action type according to its effect on the probability of scoring and conceding, which the authors named Valuing Actions by Estimating Probabilities (VAEP). Traditional measures assign substantial weight to infrequent and visible events, particularly goals and shots, while saying little about other actions that influence outcomes. VAEP instead values passes, dribbles, tackles, and clearances while accounting for the game state in which each occurs, and aggregating action values yields each player's total offensive and defensive contribution. Where PlayeRank emphasizes multidimensional, role-aware evaluation, VAEP emphasizes the contextual value of individual actions within a match. Both demonstrate the limitations of evaluating performance through simple event counts, and both establish a methodological rationale for examining how performance information should be represented; neither constitutes evidence that a specific transformation of season-level features improves long-term career prediction.

Contextual normalization was investigated more directly by Phatak et al. (2022), who proposed a sport-specific preprocessing approach incorporating contextual information into key performance indicators, demonstrated through the use of team possession as a normalizing factor when analyzing defensive performance. A team that spends more of a match without possession may record more tackles and defensive actions because it has more opportunity to perform them rather than because its defensive quality is higher. Using two linear regressions and three gradient boosting models, the authors showed that the direction of correlation between relevant variables and seasonal defensive performance changes after normalization, that both raw and normalized indicators correlate significantly with defensive performance, and that adding normalized variables increases information gain, model performance, and interpretability.

The importance of this work lies in treating normalization as a means of incorporating professional context rather than merely rescaling values. Its empirical setting, however, was possession-based normalization of team-level indicators, which differs from adjusting player-level representations according to positional and seasonal context. Improvements observed in the former setting cannot be assumed to transfer to long-term player career classification.

Davis et al. (2024) provided a broader methodological perspective on developing and evaluating indicators and predictive models in sports analytics, emphasizing that dependencies in sports data affect how data should be partitioned for evaluation, that contextual factors must be considered, and — most relevant here — that evaluating an indicator is distinct from evaluating the model that uses it. This distinction bears directly on performance representation: an alternative transformation may improve interpretability or comparability without improving predictive discrimination, while an indicator that contributes to prediction may partly reflect contextual factors rather than the underlying quality the analyst intends to measure.

Differences in participation require similar attention. Measures expressed per unit of playing time, such as actions per 90 minutes, reduce the direct influence of differences in exposure, but become unstable when computed from limited playing time or few observed events. A transformed measure must therefore be assessed in relation to both its professional meaning and its statistical properties.

A further consideration is the stability of indicators across seasons. Shaikh (2026) examined year-to-year consistency in the five major European leagues using a panel of 8,207 player-season pairs covering 2,866 unique players across seven consecutive season pairs from 2017/18 to 2024/25. For each of three position groups — forwards, midfielders, and defenders — the study computed Pearson correlations and intraclass correlation coefficients across 24 position-metric combinations, extending the analysis to age-group comparisons, league-level variation, and two-year stability. Pass completion percentage emerged as the most stable metric overall (r = 0.824), while defensive volume counts displayed low stability (r < 0.50); players beyond the under-23 group were systematically more stable in 18 of the 24 combinations, and all 24 combinations exhibited stability decay at the two-year horizon.

These findings indicate that historical performance features differ in the extent to which they capture persistent player characteristics rather than transient contextual conditions. This study was released as a preprint and has not completed peer review, so its findings are treated here as preliminary evidence rather than as a settled basis for selecting a normalization strategy.

Overall, the literature identifies several distinct dimensions of performance representation: adjustment for participation and opportunity, positional relevance, team and match context, and variation across seasons. Two propositions must nevertheless be separated. The first is that contextual adjustment may yield a more meaningful or comparable representation of professional performance; this concerns measurement. The second is that the adjusted representation will improve predictive performance for a specific outcome; this is an empirical question that must be evaluated directly, because contextual adjustment may reduce variation attributable to external conditions but may also remove variation that a model could otherwise exploit.

This separation is central to the present study, which compares a raw feature representation with a normalized representation accounting for seasonal and positional context rather than assuming that normalization is beneficial. The comparison concerns not only predictive accuracy but also the consequences of feature representation for the interpretation of what the models learn.

## 3.3. Explainable Machine Learning in Sports Analytics

Explainable artificial intelligence provides methods for characterizing model behavior and identifying the contribution of input features to predictions. These methods, and the SHapley Additive exPlanations (SHAP) framework of Lundberg and Lee (2017) in particular, are described in Chapter 2. The present section reviews how they have been applied in football and in sports analytics more broadly, and what those applications do and do not establish for career prediction.

An application to football was presented by Moustakidis et al. (2023), who predicted team-level performance using a pipeline combining preprocessing, sequential forward feature selection, model training, and SHAP-based explanation. The input comprised team-specific features such as ball possession and passing behavior, with the target being each team's average scoring performance across a season. The analysis identified 14 variables contributing most to the outcome, 12 with a positive and 2 with a negative effect, and highlighted the importance of shots, chances, passing, and possession. The study demonstrated how predictive models can be complemented by professionally relevant explanations, but its unit of analysis was the team rather than the individual player, and its outcome concerned seasonal team scoring rather than career development.

At the individual-player level, Li et al. (2026) investigated the determinants of transfer fees, evaluating four predictive models on over 800 real-world transfer fee records from the "Big Five" leagues across the 2017/18 to 2019/20 seasons and then applying SHAP to quantify each variable's contribution. A small number of human-capital and labour-market factors — notably age and remaining contract duration — emerged as the dominant value drivers, outweighing technical capabilities such as goal scoring, and sport-general attributes such as composure and reaction carried greater predictive power than football-specific skills such as dribbling.

Transfer fees, however, reflect more than sporting performance: they are shaped by contractual arrangements, negotiating conditions, market demand, and institutional context. Features informative for predicting transfer fees should therefore not be read as the principal determinants of future professional achievement.

A related study by Fotache et al. (2026) predicted market value using approximately 14,000 player-season observations from the five major European leagues, drawn from the worldfootballR package aggregating FBref and Transfermarkt data. Five regression algorithms were compared within a unified framework and assessed on a test set using RMSE and R²; nonlinear models outperformed linear ones, with gradient boosting and neural networks performing best. Model-interpretation techniques identified playing-time exposure and age as the main determinants of predicted market value, illustrating the relevance of match involvement and career stage to economic valuation. The dependent variable, however, was market value rather than subsequent career status, so the explanatory patterns obtained cannot be assumed to characterize the prediction of long-term sporting achievement.

A study more closely related to multiclass performance evaluation was presented by Becerra-Patiño et al. (2026), who developed a position-aware machine learning framework classifying professional football performance into three levels — elite, mid-level, and low-level. The analysis covered 9,088 player-seasons from the five major European leagues between 2017 and 2024, distributed as 1,818 elite (20%), 2,727 mid-level (30%), and 4,543 low-level (50%) observations, across three outfield positions: centre backs, central midfielders, and strikers, with goalkeepers excluded for lack of position-specific metrics. The framework combined position-stratified dimensionality reduction, treatment of class imbalance, and comparison among multiple classification algorithms. Under a protocol in which the label-defining indicators were excluded from the predictors and the train-test split preceded all preprocessing, Logistic Regression achieved the best overall performance with a mean macro-F1 of 0.729, ahead of ensemble and kernel-based methods. Separability differed sharply by position: strikers were most separable (macro-F1 = 0.818, ROC AUC = 0.948), centre backs least (macro-F1 = 0.602, ROC AUC = 0.791), with central midfielders intermediate (macro-F1 = 0.770, ROC AUC = 0.916). SHAP was used to interpret the contributions of technical and tactical indicators.

This study is particularly important for positioning the present research, because it establishes that multiclass classification of football players, combined with position-aware modeling and explainability, has already been investigated. The prediction tasks nevertheless differ substantially. The performance classes examined by Becerra-Patiño et al. were derived from composite measures associated with the observed player-season records, and the objective was to classify performance levels within the analyzed period. Predicting future career standing instead requires separating early-career predictors from outcomes established at later career stages. Classification of categories derived from contemporaneous indicators is not equivalent to forecasting achievements that have not yet occurred, and results from such studies should not be read as direct evidence of achievable accuracy in long-term career prediction.

A broader assessment of the field was provided by Kranzinger et al. (2026), whose scoping review followed the PRISMA-ScR approach and examined 19 studies published between 2014 and June 2024 across different sporting domains, predictive tasks, and explanation methods. SHAP was found to dominate across disciplines, while alternatives such as Gradient-weighted Class Activation Mapping and Individual Conditional Expectation plots were rarely used and visual and rule-based explanation methods were largely absent. The review identified limited methodological diversity and, in particular, limited validation of explanations with domain experts or practitioners.

Interpretability should therefore not be assessed solely by the availability of feature-importance rankings; the meaning, stability, and professional relevance of explanations also matter, particularly where predictions inform decisions. One qualification is especially consequential here. Because correlations among input variables affect how predictive contributions are distributed across features, explanations are sensitive to feature representation and to the chosen explanation procedure. The stability of feature importance under a change of representation is consequently not guaranteed, which makes it an empirical question rather than a methodological assumption.

## 3.4. Research Positioning and Remaining Gaps

The reviewed literature demonstrates substantial progress in applying machine learning to football performance evaluation, talent identification, and the prediction of professional development, while differing considerably in definitions of success, temporal horizons, feature representations, and analytical objectives. These differences provide the basis for positioning the present research.

The first distinction concerns the **definition of the prediction target**. Arndt and Brefeld (2016) and van Arem et al. (2025) investigated future quantitative performance or value measures; Barron et al. (2018, 2020) classified players by subsequent league status; Klaiber and Rössle (2026) addressed the binary identification of future top players; and Becerra-Patiño et al. (2026) investigated multiclass classification of observed performance levels. A player's performance in a particular season, future league participation, economic valuation, and eventual career standing are related but distinct outcomes, which motivates the distinction drawn in Chapter 1 between evaluating observed performance and predicting future career achievement.

The second distinction concerns the **temporal structure of prediction**. Several football studies have focused on short-term outcomes, particularly performance or competitive status in the following season. Longer-term career prediction poses a different challenge, because the available predictors must be restricted to information observed before the outcomes being predicted. The reference study by Milošević et al. (2026) addressed this in professional basketball, predicting three career categories using information from a player's first season, first three seasons, and first five seasons, and emphasizing how predictive performance changes as additional early-career information becomes available. Adapting this direction to football requires accounting for differences in league structures, development pathways, positional responsibilities, and the criteria defining professional achievement; relationships observed in an NBA setting cannot be assumed to transfer.

The third distinction concerns **feature representation and contextual normalization**. Pappalardo et al. (2019), Decroos et al. (2019), Phatak et al. (2022), and Davis et al. (2024) collectively establish that positional, tactical, and contextual information matters for interpreting performance measures, giving methodological grounds to question whether identical raw indicators should be interpreted identically across players, seasons, and competitive settings. As Section 3.2 argued, however, a representation that improves contextual comparability is not necessarily the one that yields the strongest predictive performance. A controlled comparison of raw and normalized representations, holding the prediction task and evaluation framework constant, is the appropriate way to settle that question empirically.

The fourth distinction concerns **model interpretation and feature importance**. Work on explainable machine learning has shown how feature-attribution methods can illuminate both sporting and economic predictions, yet the attributes associated with transfer fees or market value are not necessarily those that best distinguish future career categories. Moreover, changes in representation may alter not only predictive performance but also the importance attributed to individual features and feature families, so examining feature importance under alternative representations tests the robustness of conclusions about the information models use.

Against this background, the present study investigates the prediction of three future professional career categories among football players — **Regular, Elite, and Superstar** — for a population of 2,101 players drawn from eight European leagues. These categories are determined from professional and economic criteria observed during a later outcome window, Research Seasons 6 through 10, rather than from the performance indicators observed within the early-career input period, as detailed in the dataset construction methodology. The study evaluates four early-career observation windows, covering one, two, three, and five research seasons, to examine how the amount of available historical information affects prediction, and compares four machine learning algorithms across four positional groups within a common experimental framework.

A central component of the research is the comparison between two representations of early-career information. The **raw** representation retains the original feature values, whereas the **normalized** representation adjusts professional performance metrics relative to players in the same season and positional group. Rather than treating normalization as inherently beneficial, the study evaluates its empirical consequences for classification performance under an otherwise identical protocol, using the same population, outcome classes, and data splits. The comparison extends to interpretation: by examining feature and feature-family contributions, the research investigates which categories of early-career information are most informative for predicting future career status and whether their relative contributions remain consistent across representations. Particular attention is given to the relationship between professional performance indicators and market-related information, which may provide different but complementary signals; because future market value also enters some of the criteria defining the outcome classes, the predictive contribution of economic features must be interpreted with that conceptual overlap in mind, and all such contributions represent associations learned by the models rather than causal influences on development.

The contribution of this study therefore does not rest on introducing machine learning to football, on applying SHAP, or on classifying players into multiple performance categories. As the preceding sections establish, each of these has already been explored — multiclass performance classification with position-aware modeling and SHAP most directly by Becerra-Patiño et al. (2026) — and no claim of priority is made for any of them. The study instead brings together several questions within a unified empirical setting: the prediction of future career standing from early-career data, the sensitivity of prediction to observation-window length, the controlled comparison of raw and context-normalized feature representations, and the examination of feature importance under those alternative representations. This combination provides a basis for evaluating both predictive performance and the extent to which conclusions about informative player characteristics depend on how the input data are represented, extending the existing literature on football career prediction while examining the methodological implications of contextual normalization and model explainability.

# 4. Dataset Construction

## 4.1. Data Sources and Collection

The dataset used in this study combines professional performance data, information on market values and player transfers, and records of individual and team achievements.

The performance data were obtained from a public repository of CSV files downloaded from GitHub and based on Wyscout data. The repository contains player–league–season observations, including playing minutes, positions, goals, assists, passes, defensive and attacking actions, success rates, and advanced metrics such as xG, xA, and possession-adjusted measures. The data cover the 2015/16–2025/26 seasons.

The broader source repository contained 2,044 league–season files. Following processing and filtering of qualifying senior-level records, it comprised 533,198 player–league–season records relating to 150,238 players across 217 senior leagues. Eight competitions were subsequently selected from this broader repository to construct the study population.

Market value and transfer history data were obtained from the public dataset maintained by dcaribou, distributed through Kaggle and based on Transfermarkt information. This dataset was used to construct features including early-career market value, changes in market value, the number of previous transfers, and transfer fees. These data were incorporated into input features only when they related to periods preceding the prediction point.

To define the subsequent career classes, the study also incorporated information on achievements, awards, and professional recognition collected from public and secondary sources, including Wikipedia and additional sources used to verify award and achievement records. Furthermore, final league positions for teams in Europe's five major leagues were reconstructed from match results and validated against published final standings to identify players who held significant roles in successful teams.

Achievement records and team standings were used to define the outcome classes and were not included as input features in the predictive models.

## 4.2. Study Population and Eligibility Criteria

The study population was defined so that each player would have an early observation period from which input features could be constructed, as well as a subsequent period used to determine their career class.

To this end, eligible players were required to have at least six qualifying research seasons. A qualifying season was defined as one in which the player accumulated at least 450 league minutes for a senior team competing in one of the eight competitions included in the study. Youth teams, academies, reserve teams, and B teams were excluded.

The requirement of six qualifying research seasons enables up to the first five seasons to be used for prediction while ensuring that at least one sixth season is available for determining the outcome.

After applying these criteria, the study population comprised 2,101 unique players. The same players were included across all observation windows and both data representations.

## 4.3. Research Seasons and the Competition Universe

### 4.3.1. Competition Universe

The study encompasses eight European leagues divided into two competitive tiers, listed in Table 1:

**Table 1. Competition universe and league tier classification.**

| Tier | Leagues |
|---|---|
| Tier 1 — Europe's five major leagues | Premier League, La Liga, Serie A, Bundesliga, and Ligue 1 |
| Tier 2 — Additional leagues | Eredivisie (the Netherlands' top division), Portuguese top division (Primeira Liga), and EFL Championship (England's second tier) |

The inclusion of the three additional leagues was intended to broaden coverage of early-career stages, particularly for players who developed outside Europe's five major leagues before attaining a higher professional status.

To illustrate the contribution of this expansion, the coverage rates of two external reference groups comprising players who reached a high professional level, defined independently of the study's career classes, were examined. Among the reference Superstars, coverage increased from 90.1% (73 of 81 players) with five leagues to 95.1% (77 of 81) with eight leagues. Among the reference Elites, coverage increased from 75.5% (222 of 294) to 84.4% (248 of 294). These percentages refer to players eligible for inclusion under the requirement of at least six qualifying seasons and do not necessarily indicate complete career documentation beginning with the player's actual professional debut.

Players excluded from the study were not necessarily entirely absent from the source repository. Some did not complete six qualifying seasons within the selected competition universe, while others played during their early careers in leagues outside that universe, such as the Russian league or the German third division. Further expanding coverage would therefore have required processing data from a substantially wider range of competitions, including lower competitive levels than those incorporated into the study. Nevertheless, the eight selected leagues already provide coverage of the vast majority of the relevant high-level players.

In contrast to the broader input competition universe, outcome criteria based on domestic league achievements were restricted to Europe's five major leagues. This decision was intended to maintain a consistent professional threshold for defining future career status without assigning equal significance to domestic achievements obtained at different competitive levels. The coverage examination showed that all 81 reference Superstars had played in one of Europe's five major leagues during their careers. Thus, restricting domestic achievement criteria to these five leagues does not exclude any of the identified reference Superstars from the top-tier competition universe.

In summary, selecting eight leagues for input data and Europe's five major leagues for domestic achievements used in defining outcomes combines broader coverage of early development with a more stringent definition of future professional success. International awards, Champions League achievements, and global market value rankings are included in the outcome criteria regardless of the player's domestic league.

### 4.3.2. Definition of a Research Season

The primary temporal unit in the study is the Research Season (RS). For each player, a sequence of qualifying seasons was constructed and numbered chronologically according to their occurrence within the defined eight-league universe. A season qualified when a player accumulated at least 450 league minutes for a senior team.

The first research season, RS1, is the player's first observed qualifying season in the study universe; RS2 is the next qualifying season, and so forth. The numbering is consecutive in terms of research-season order but does not require continuity in calendar years. Seasons in which the player did not meet the minutes threshold or played outside the selected competitions were not counted, and the intervening gaps were not filled with artificial observations.

This approach is conceptually comparable to the NBA study, where observation seasons were counted from the player's NBA rookie season rather than from the beginning of their basketball activity in previous settings, such as college basketball, the development league, or professional leagues outside the United States. Similarly, the present study uses the beginning of observed participation within the selected competition universe rather than necessarily the beginning of the player's professional football career.

Moreover, because the dataset begins with the 2015/16 season, players who were active before that season may first appear in the study after having already gained professional experience, including within one of the eight leagues. This limitation, known as *left truncation*, was not corrected by reconstructing earlier seasons. Consequently, RS1 represents the first observed qualifying research season, not necessarily the player's professional debut or actual first entry into the selected competition universe.

## 4.4. Classification of Players by Position

Because of the differences between playing roles in football, players were divided into four positional groups: goalkeepers (GK), defenders (DEF), midfielders (MID), and forwards (FWD). Each group uses a set of professional features suited to its role.

Position was determined separately for each observation window according to the positional group in which the player accumulated the greatest number of playing minutes during the seasons included in that window. In cases of a tie, predefined tie-breaking rules were applied, considering total playing minutes, minutes in the final research season, and a fixed positional priority order.

This method allows a player's positional group to change as the observation window expands, based on the information available at that career stage. It also prevents the use of later-career positions to determine positional groups for earlier predictions.

Unlike the NBA study, in which player position was encoded as a feature within a shared feature space, positional groups in the present study are used to divide the analysis into separate models.

## 4.5. Observation Windows and Outcome Window

The study separates the observation window, from which input features are calculated, from the outcome window used to determine future career status.

Observation windows end after the first, second, third, or fifth research season. The nominal outcome window is consistently defined as RS6–RS10. Accordingly, there is no temporal overlap between the seasons used for prediction and those providing evidence for determining the career class.

In practice, not all players have five observed outcome seasons because the dataset ends with the 2025/26 season. Therefore, the realized outcome window begins at RS6 and ends with the last observed qualifying season, up to RS10. Follow-up duration ranges from one to five seasons. Players with shorter follow-up periods were retained, although differences in follow-up length represent an important limitation, particularly for criteria requiring repeated achievements.

An important distinction must be made between a fixed target definition and a fixed prediction point. The career class and nominal outcome window are identical across all four observation-window datasets, but the prediction point advances from the end of RS1 to the end of RS5 as additional information becomes available.

## 4.6. Definition of Career Classes

The target variable comprises three career classes: Superstar, Elite, and Regular. The criteria were established before model training and were based on professional achievements, meaningful participation at high competitive levels, individual recognition, and market value standing. All evidence used to determine career class is drawn exclusively from the outcome window.

Classification followed a mandatory priority order: Superstar was assigned first, followed by Elite among players who did not qualify as Superstar, and finally Regular.

### 4.6.1. Superstar Class

A player was classified as Superstar if they satisfied at least one primary criterion or at least two distinct secondary criteria during the outcome window, as defined in Table 2.

**Table 2. Primary and secondary eligibility criteria for the Superstar class.**

| Criterion type | Eligibility condition |
|---|---|
| Primary | Winning the Ballon d’Or or the Yashin Trophy for goalkeepers |
| Primary | Selection to the FIFPRO World XI |
| Primary | At least two selections to a Team of the Season in one of Europe's five major leagues |
| Primary | At least two selections to the UEFA Champions League Team of the Season |
| Primary | Winning Player of the Season in one of Europe's five major leagues or the Champions League |
| Primary | Leading the UEFA Champions League goalscoring standings in at least two seasons, for midfielders and forwards |
| Primary | Winning the European Golden Shoe, for midfielders and forwards |
| Secondary | At least one Team of the Season selection in Europe's five major leagues or the Champions League |
| Secondary | Ranking among the top five in Ballon d’Or voting or the top three in Yashin Trophy voting for a goalkeeper |
| Secondary | Having a market value among the world's ten highest overall or the three highest within the player's position |
| Secondary | Recording at least 30 combined goals and assists in one outcome season in Europe's five major leagues, or at least 25 in two seasons, for midfielders and forwards |
| Secondary | Leading the goalscoring or assist standings in one of Europe's five major leagues in at least two seasons, for midfielders and forwards |
| Secondary | For goalkeepers and defenders: playing for a team ranked among the league's top two in clean sheets, with participation in at least 80% of available minutes, in at least two seasons |

Three rules were established to prevent double-counting overlapping evidence: two Team of the Season selections were not also counted as a single selection; winning the Ballon d’Or was not also counted as finishing in its top five; and winning the Yashin Trophy was not also counted as finishing in its top three.

### 4.6.2. Elite Class

The Elite class comprises players who do not satisfy the Superstar criteria but qualify through at least one of three alternative eligibility pathways.

**Pathway 1 — Significant direct achievement.** Meeting any one of the following criteria is sufficient: selection to a Team of the Season in Europe's five major leagues or the Champions League; appearance in the Ballon d’Or or Yashin Trophy rankings; at least 15 combined goals and assists in two outcome seasons in Europe's five major leagues, or a seasonal average of at least 15, for midfielders and forwards; ranking among the five leading goalscorers in a major league or the Champions League; ranking among the five leading assist providers in a major league or the top two in the Champions League; a global market value ranking of 28 or better within the player's position, meaning a numerical rank no greater than 28, or an average market value percentile no greater than 0.60%; or a clean-sheet criterion for goalkeepers and defenders requiring a team ranked among the league's top two in this respect and participation in at least 80% of available minutes in at least two seasons.

**Pathway 2 — Established high-level player.** This pathway comprises two alternatives. The first requires at least two outcome seasons in Europe's five major leagues, average participation in at least 40% of available minutes, and a global positional market value ranking no greater than 70. The second requires at least two outcome seasons with a team finishing in the top 30% of one of the five major leagues, participation in at least 50% of available minutes in each of those seasons, and either a positional market value ranking no greater than 100 or participation in at least 70% of available minutes in two of those seasons. Team success is determined according to actual final league position.

**Pathway 3 — Repeated professional performance supported by additional evidence.** This pathway requires at least two outcome seasons in Europe's five major leagues, satisfaction of a position-specific performance criterion in at least two seasons, and an average participation rate of at least 60%. It also requires at least one supporting condition: an outcome season with at least 12 combined goals and assists; two seasons with a team finishing in the top 30%, with participation in at least 50% of minutes; or an average participation rate of at least 80%.

The position-specific performance criteria in the third pathway, presented in Table 3, are based on combinations of metrics rather than a single weighted score. Each metric is evaluated relative to the 75th percentile among players in the same league, season, and positional group.

**Table 3. Position-specific performance combinations qualifying for the Elite class.**

| Position | Qualifying performance combinations |
|---|---|
| Goalkeepers | Goals prevented relative to expectations and clean-sheet rate |
| Defenders | Clean sheets together with at least one specified defensive metric; or assists combined with key passes or xA; or a combination of aerial duel success and aerial duel volume |
| Midfielders | Assists combined with key passes or xA; or progressive passes combined with passing accuracy; or defensive duel success combined with possession-adjusted interceptions |
| Forwards | Goals combined with shots or xG; or assists combined with key passes or xA |

The pathways are not mutually exclusive. A player may satisfy more than one Elite pathway but is assigned to the Elite class only if they do not first meet the Superstar criteria.

The Superstar and Elite classification criteria were developed using a combination of prior professional considerations relating to the assessment of football players' standing and position-specific characteristics of success. They were subsequently examined empirically against the resulting player classifications in the study population. This examination was intended to assess the plausibility of the definitions and establish a balance between individual achievements and professional recognition, sustained participation at high competitive levels, position-adjusted performance, and market value standing, while ensuring that the criteria produced a natural division of football player populations.

### 4.6.3. Regular Class

The Regular class is a residual category comprising eligible players who do not satisfy the Superstar or Elite criteria. It may therefore include players with different levels of professional success, including those whose principal achievements occurred outside the observed outcome window.

### 4.6.4. Market Value in the Outcome Definition

Market value is used in this study both as an input feature and as part of the criteria determining Superstar and Elite career classes. This decision is conceptually comparable to the NBA study, in which professional performance metrics, such as average points per game, were used both as explanatory variables in early seasons and as criteria for subsequent career classification. For example, an average of at least 25 points per game was included among the secondary criteria for the Elite Players class, whereas an average of at least 15 points per game was included among the criteria for the High-Impact Starters class.

Both studies maintain temporal separation between explanatory variables and outcome definitions. In the present study, market value input features are calculated exclusively from early observation seasons, whereas the market value rankings used to determine career classes are measured beginning in RS6. Accordingly, this does not constitute temporal information leakage but rather a partial conceptual overlap between the input features and target definition.

However, unlike the direct performance measures used in the NBA study, market value is an economic indicator also influenced by the market's assessment of a player. Therefore, the high importance assigned to market value features may partly reflect the relationship between early market valuations and later market value status included in the outcome definition. It should not be interpreted as independent evidence that these features predict professional success unrelated to the classification criteria.

## 4.7. Feature Engineering and Feature Families

A total of 65 candidate features were constructed to predict future career status. These were divided into six families according to the type of information they describe, as summarized in Table 4. The features combine professional performance data, information on development over time, playing participation, competitive environment, market value and transfer history, and demographic and physical characteristics. This grouping supports both learning from diverse information sources and examination of their explanatory importance.

**Table 4. The six feature families and the number of candidate features in each.**

| Feature family | Number | Description and examples |
|---|---:|---|
| Traditional performance metrics | 22 | Direct measures of action volume and professional output, including goals, assists, passes, shots, and duels |
| Advanced performance metrics | 17 | Measures describing action quality, chance quality, success rates, and goal prevention relative to statistical expectations |
| Developmental features | 13 | Changes in professional performance and playing participation across the observation window |
| Participation and competitive context | 6 | Playing minutes, participation level, competitive standard, and injury-related absences |
| Market value and transfers | 5 | Market value, changes in value, and fee-based transfer history |
| Demographic and physical features | 2 | Age in the first observed research season and height |
| Total | 65 | |

Traditional professional performance metrics primarily describe the number of actions performed by a player and their output, generally expressed as actions per 90 minutes. Advanced metrics add information about performance quality and success rates. For example, expected goals (xG) estimates the quality of scoring opportunities through the statistical probability of scoring, whereas expected assists (xA) measures the quality of opportunities created by passes. These metrics describe player performance during the observation period and are not model predictions of future career outcomes. The advanced family includes six quality and derived performance metrics and 11 success-rate and quality metrics, such as passing accuracy, duel success rate, and goalkeeper save percentage. This distinction between traditional and advanced metrics is used to examine H2.

Developmental features were designed to describe how a player's performance changed throughout the observation window rather than only their average performance level. For professional change metrics, the difference between the metric's value in the final research season and its average value in the preceding seasons was calculated:

**Change = Value in the final season − Mean value across previous seasons**

This calculation is based on the sequence of research seasons and does not represent a regression slope over calendar time. These features are undefined for the one-season observation window. The developmental component examined under H2 includes 16 features: 12 changes in professional performance, one change in participation, two features describing changes in market value, and one feature describing movement between competitive tiers. Thus, this component is broader than the developmental feature family, which comprises 13 features.

Participation and competitive context features include the proportion of available minutes played, the lowest participation rate across seasons in the window, average minutes per appearance, the proportion of playing minutes accumulated in Europe's five major leagues, the direction of movement between competitive tiers, and recorded days absent because of injuries. These features provide information about the player's role within the team and playing environment beyond direct performance metrics.

The market value and transfers family includes five features: the most recent market value observed in the observation window, the latest change in market value, market value relative to a previous peak, the number of previous fee-based transfers, and the highest transfer fee previously paid for the player. A `log1p` transformation was applied to the most recent market value and maximum transfer fee to reduce the influence of extreme financial values. All economic features were calculated using information available by the end of the observation window.

The two demographic and physical features are the player's age in their first observed research season and height in centimeters. Age refers to the player's observed entry into the study universe, not necessarily the beginning of their professional career.

Similar to the NBA study, which combined traditional and advanced professional metrics and constructed features from multiple early seasons, the present study creates an aggregated representation of player performance. However, whereas player positions were encoded as variables within a common dataset in the original study, separate feature spaces were constructed here for four positional groups. The present study also incorporates developmental and market value features and retains age and height as candidate predictors, whereas these features were removed from the final input datasets in the NBA study.

From the 65 features defined across the study, each positional group was assigned a professionally relevant subset. Goalkeeper features included goals conceded, save percentage, goals prevented relative to expectations, and clean sheets. Defender features included defensive and aerial duels, blocked shots, and progressive passes. Midfielder features emphasized passing, progressive passes, chance creation, and assists alongside defensive actions. Forward features included scoring, shots, xG, xA, dribbles, and touches in the opposition penalty area. Participation, market value, and demographic features were shared across all four positional groups.

The number of candidate features in each positional group is 30 for goalkeepers, 40 for defenders, 41 for midfielders, and 39 for forwards when counting all potentially available features across observation windows. In the one-season window, fewer features are available, mainly because change and development metrics cannot be calculated from a single season. These features become available from the two-season window; an additional feature comparing the latest market value with a previous peak is introduced only from the three-season window to avoid duplicating the latest market value change metric. Consequently, the number of features in each positional group stabilizes from the three-season window onward. Data aggregation and construction of the observation-window datasets are detailed in Section 4.8.

## 4.8. Construction of Observation Windows and Datasets

Four sets of features were constructed for each player, corresponding to the observation windows of different lengths defined in Table 5.

**Table 5. Observation windows, their input research seasons (RS), and prediction points.**

| Window | Input seasons | Prediction point |
|---|---|---|
| RS1 | First research season | End of RS1 |
| RS1–2 | First two research seasons | End of RS2 |
| RS1–3 | First three research seasons | End of RS3 |
| RS1–5 | First five research seasons | End of RS5 |

Feature construction was performed in two stages. First, player–league–season records were aggregated to the player–research-season level. Second, the seasonal values within each observation window were aggregated. The aggregation method depended on the metric: cumulative statistics were summed, per-90-minute action metrics were weighted by playing minutes, and success rates were calculated using the relevant numbers of actions.

The eligible population comprised 16,544 player–league–season records, which were consolidated into 16,369 player–research-season records. Of these, 175 research seasons were constructed from more than one league–season record.

Market value, transfer, and developmental features were calculated using information available by the end of the relevant observation window. Missing values were not imputed during dataset construction, and features undefined in a particular window were not replaced with artificial zeros.

This process produced 16 datasets corresponding to the combination of four positional groups and four observation windows. Each contains a feature space tailored to the position and information available within that window. The 16 datasets form the basis of the two experimental representations—raw and context-adjusted—while preserving the same player identities, positional assignments, and outcome labels.

## 4.9. Dataset Composition and Class Distribution

The study population comprises 2,101 players distributed unevenly across the three career classes, as shown in Table 6.

**Table 6. Distribution of the study population across the Regular, Elite, and Superstar classes.**

| Class | Number of players | Percentage |
|---|---:|---:|
| Regular | 1,653 | 78.68% |
| Elite | 374 | 17.80% |
| Superstar | 74 | 3.52% |
| Total | 2,101 | 100% |

The Superstar class accounts for only 3.52% of the population, requiring particular attention to class imbalance during model training and performance evaluation.

The number of players in each positional group, reported in Table 7, varies slightly between observation windows because positions are reassigned based on playing minutes within the relevant window.

**Table 7. Number of players in each positional group by observation window.**

| Position | RS1 | RS1–2 | RS1–3 | RS1–5 |
|---|---:|---:|---:|---:|
| GK | 135 | 135 | 135 | 135 |
| DEF | 795 | 804 | 801 | 812 |
| MID | 681 | 664 | 658 | 655 |
| FWD | 490 | 498 | 507 | 499 |
| Total | 2,101 | 2,101 | 2,101 | 2,101 |

The length of follow-up within the outcome window varies across players: 585 players were observed for one outcome season, 485 for two, 360 for three, 293 for four, and 378 for five. This variation affects the opportunity to accumulate repeated achievements and therefore constitutes a major limitation of the career class definitions.

Following dataset construction, a unified framework was obtained comprising four positional groups and four observation windows, with a fixed study population and outcome classes. This framework supports the two experiments examining the effect of data representation on predictive performance. The normalization method, preparation of training data, feature selection, and experimental evaluation are described in Chapter 5.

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

# 6. Experimental Results and Discussion

## 6.1. Introduction to the Results

This chapter presents the results of the experiments conducted to predict the future career status of football players, following the research design described in the preceding chapters. Cross-validation results and evaluations on the test set are presented first, followed by an examination of predictive performance separately for the four positional groups and in aggregate. The chapter then examines the effect of observation-window length, comparisons between algorithms, SHAP-based explainability results, misclassification patterns, and differences between the original and normalized data representations.

The experiment included 2,101 players divided into three career classes: 1,653 Regular players (78.68%), 374 Elite players (17.80%), and 74 Superstar players (3.52%). The held-out test set comprised 421 players, including 332 Regular, 74 Elite, and 15 Superstar players.

Performance evaluation was based on two primary metrics: Macro ROC AUC and Macro Average Precision (AP). The former describes the ability to discriminate between classes, while the latter provides complementary information about the quality of class identification, particularly given the low prevalence of Superstar. Accuracy, Precision, Recall, and F1 were also calculated, both as macro averages and separately for each career class.

Following the NBA study, cross-validation results are presented separately from test-set results. The evaluation also includes class-specific metrics and an explainability analysis of model predictions. However, because separate models were trained for the four positional groups in the present study, performance must also be distinguished between individual groups and the aggregate results.

The comparison between the original representation (raw) and normalized representation (normalized) was conducted using the same players, observation windows, and training and test splits. Results for the two representations are presented side by side, using identical evaluation metrics while avoiding direct comparisons of probabilities generated by separately trained models.

## 6.2. Cross-Validation Results

In the first evaluation stage, model performance was examined through stratified cross-validation on the training set before evaluation on the final test set. Following the NBA study, results were calculated as means and standard deviations across cross-validation folds to assess both predictive performance and its stability across different divisions of the training data.

Four algorithms were evaluated for each combination of positional group and observation window. Eight folds were used for goalkeepers, while ten folds were used for defenders, midfielders, and forwards. The results included Macro ROC AUC, Macro Average Precision, and Macro F1, alongside class-specific metrics.

Table 10 presents the Macro ROC AUC values obtained through cross-validation for the four algorithms using the raw representation, expressed as means and standard deviations across folds.

**Table 10. Cross-validation Macro ROC AUC by positional group, observation window, and algorithm, raw representation (mean ± standard deviation across folds).**

| Position | Window | Logistic Regression | Random Forest | XGBoost | MLP |
|---|---|---|---|---|---|
| Goalkeepers | RS1 | 0.600 ± 0.186 | 0.522 ± 0.183 | 0.474 ± 0.152 | 0.597 ± 0.164 |
| Goalkeepers | RS1–2 | 0.592 ± 0.213 | 0.581 ± 0.208 | 0.654 ± 0.145 | 0.610 ± 0.185 |
| Goalkeepers | RS1–3 | 0.747 ± 0.121 | 0.746 ± 0.136 | 0.657 ± 0.134 | 0.756 ± 0.148 |
| Goalkeepers | RS1–5 | 0.849 ± 0.154 | 0.889 ± 0.078 | 0.892 ± 0.093 | 0.848 ± 0.164 |
| Defenders | RS1 | 0.734 ± 0.067 | 0.720 ± 0.090 | 0.720 ± 0.079 | 0.714 ± 0.110 |
| Defenders | RS1–2 | 0.786 ± 0.047 | 0.803 ± 0.068 | 0.817 ± 0.053 | 0.790 ± 0.064 |
| Defenders | RS1–3 | 0.793 ± 0.070 | 0.827 ± 0.074 | 0.824 ± 0.075 | 0.791 ± 0.078 |
| Defenders | RS1–5 | 0.858 ± 0.050 | 0.881 ± 0.040 | 0.863 ± 0.047 | 0.846 ± 0.070 |
| Midfielders | RS1 | 0.650 ± 0.081 | 0.648 ± 0.094 | 0.683 ± 0.099 | 0.671 ± 0.052 |
| Midfielders | RS1–2 | 0.756 ± 0.069 | 0.790 ± 0.051 | 0.762 ± 0.050 | 0.733 ± 0.061 |
| Midfielders | RS1–3 | 0.782 ± 0.035 | 0.817 ± 0.056 | 0.797 ± 0.046 | 0.754 ± 0.053 |
| Midfielders | RS1–5 | 0.848 ± 0.059 | 0.896 ± 0.042 | 0.899 ± 0.036 | 0.843 ± 0.052 |
| Forwards | RS1 | 0.710 ± 0.114 | 0.740 ± 0.087 | 0.725 ± 0.072 | 0.714 ± 0.089 |
| Forwards | RS1–2 | 0.748 ± 0.086 | 0.747 ± 0.127 | 0.752 ± 0.082 | 0.728 ± 0.070 |
| Forwards | RS1–3 | 0.762 ± 0.088 | 0.828 ± 0.071 | 0.789 ± 0.076 | 0.712 ± 0.096 |
| Forwards | RS1–5 | 0.834 ± 0.056 | 0.875 ± 0.047 | 0.863 ± 0.051 | 0.851 ± 0.045 |

*Note: Values represent the mean and standard deviation of Macro ROC AUC across outer cross-validation folds. Macro F1, Macro Average Precision, and class-specific metrics were also computed for both data representations; this table reports Macro ROC AUC for the raw representation.*

The cross-validation results indicate that extending the observation window is associated with a substantial improvement in discrimination between career classes. Across all four positional groups, every algorithm achieved a higher ROC AUC after five seasons than after one season.

Nevertheless, differences were observed between positional groups. Among goalkeepers, particularly in the shorter windows, relatively high standard deviations were obtained. This is consistent with the small sample size and limited number of Superstar players in the goalkeeper group. By contrast, defenders and midfielders exhibited lower standard deviations in many configurations.

No single algorithm consistently outperformed the others across all positional groups and windows. After five seasons, for example, XGBoost achieved the highest mean ROC AUC for goalkeepers and midfielders, whereas Random Forest led among defenders and forwards.

A general improvement with longer observation windows was also observed in the normalized representation, alongside differences between algorithms. For example, in the RS1–5 window, ROC AUC values of 0.894 ± 0.103 were obtained for XGBoost among goalkeepers, 0.882 ± 0.039 for Random Forest among defenders, 0.893 ± 0.048 for Random Forest among midfielders, and 0.879 ± 0.043 for Random Forest among forwards.

Macro F1 and class-specific ROC AUC values were also computed for both representations, following the NBA study. The following sections present results from the held-out test set, which provide the primary basis for evaluating final predictive performance.

## 6.3. Aggregate Predictive Performance on the Test Set

After cross-validation and hyperparameter tuning were completed, the final models were evaluated on the held-out test set, comprising 421 players who had not participated in training. Performance was first assessed in aggregate across the four positional groups.

As defined in Section 5.8.4, ROC AUC and Average Precision were calculated separately for each positional group and subsequently aggregated using appropriate weighting. Categorical classification metrics, by contrast, were calculated by pooling the true labels and predictions of all players.

Table 11 presents the two primary evaluation metrics and the supplementary Macro F1 score for the four algorithms in every observation window and both data representations.

**Table 11. Aggregate test-set Macro ROC AUC, Macro Average Precision (AP), and Macro F1 by observation window and algorithm, for the raw and normalized representations.**

| Window | Algorithm | raw ROC AUC | raw AP | raw F1 | normalized ROC AUC | normalized AP | normalized F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| RS1 | Logistic Regression | 0.731 | 0.467 | 0.408 | 0.726 | 0.454 | 0.419 |
| RS1 | Random Forest | 0.721 | 0.472 | 0.466 | 0.686 | 0.460 | 0.441 |
| RS1 | XGBoost | 0.726 | 0.457 | 0.451 | 0.720 | 0.468 | 0.436 |
| RS1 | MLP | 0.736 | 0.473 | 0.437 | 0.741 | 0.494 | 0.435 |
| RS1–2 | Logistic Regression | 0.724 | 0.487 | 0.418 | 0.727 | 0.479 | 0.433 |
| RS1–2 | Random Forest | 0.751 | 0.498 | 0.424 | 0.760 | 0.496 | 0.475 |
| RS1–2 | XGBoost | 0.746 | 0.497 | 0.450 | 0.753 | 0.499 | 0.448 |
| RS1–2 | MLP | 0.745 | 0.470 | 0.428 | 0.741 | 0.458 | 0.423 |
| RS1–3 | Logistic Regression | 0.783 | 0.538 | 0.487 | 0.774 | 0.534 | 0.469 |
| RS1–3 | Random Forest | 0.816 | 0.542 | 0.504 | 0.820 | 0.534 | 0.478 |
| RS1–3 | XGBoost | 0.814 | 0.554 | 0.530 | 0.833 | 0.581 | 0.529 |
| RS1–3 | MLP | 0.808 | 0.520 | 0.490 | 0.783 | 0.535 | 0.475 |
| RS1–5 | Logistic Regression | 0.834 | 0.548 | 0.554 | 0.840 | 0.545 | 0.544 |
| RS1–5 | Random Forest | 0.887 | 0.676 | 0.669 | 0.884 | 0.677 | 0.566 |
| RS1–5 | XGBoost | 0.872 | 0.648 | 0.546 | 0.873 | 0.657 | 0.602 |
| RS1–5 | MLP | 0.821 | 0.533 | 0.517 | 0.822 | 0.547 | 0.516 |

*Note: ROC AUC and AP were calculated through position-stratified aggregation. F1 was calculated by pooling categorical predictions across the four positional groups. Metrics are reported as macro averages across the three career classes.*

The five-season observation window produced the highest aggregate performance for all four algorithms in both representations according to the two primary evaluation metrics.

In the raw representation, Random Forest achieved the highest aggregate performance in the RS1–5 window, with Macro ROC AUC of 0.887 and Macro AP of 0.676. The same model also achieved Macro F1 of 0.669 and Accuracy of 85.04%.

In the normalized representation, Random Forest also led in both primary metrics after five seasons, with ROC AUC of 0.884 and AP of 0.677. However, XGBoost achieved a higher Macro F1 in the same window, scoring 0.602 compared with 0.566 for Random Forest.

The shortest observation window exhibited relatively limited predictive performance. After one research season, aggregate ROC AUC values were approximately 0.72–0.74 for most algorithms, with small differences between them. Accordingly, information from a single research season provides some ability to distinguish between career classes but does not offer the same level of predictive performance as information accumulated across several seasons.

When interpreting AP, the baseline arising from class prevalence must be considered. This baseline ranged from 0.337 to 0.339 across the observation windows. All aggregate results exceeded the corresponding baseline.

Overall, the results indicate a substantial effect of observation-window length, alongside differences between algorithms and evaluation metrics. The effect of observation-window length is examined in greater detail in Section 6.6, while the comparison between data representations is presented in Section 6.11.

## 6.4. Predictive Performance by Positional Group

In addition to aggregate results, model performance was examined separately for goalkeepers, defenders, midfielders, and forwards. This analysis is necessary because models were trained using position-specific feature spaces and because the numbers of players and class distributions differ across positional groups.

For each positional group, Macro ROC AUC and Macro Average Precision are reported for the four observation windows, four algorithms, and both data representations. Supplementary classification metrics and class-specific results were also computed for each group.

### 6.4.1. Goalkeepers

The goalkeeper group comprises 135 players, including 27 in the test set. Only two test-set goalkeepers belonged to the Superstar class. Consequently, differences in model performance must be interpreted cautiously.

**Table 12. Test-set Macro ROC AUC and Macro Average Precision (AP) for goalkeepers, by observation window and algorithm, in both representations.**

| Window | Algorithm | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---|---:|---:|---:|---:|
| RS1 | Logistic Regression | 0.529 | 0.411 | 0.620 | 0.424 |
| RS1 | Random Forest | 0.744 | 0.594 | 0.752 | 0.640 |
| RS1 | XGBoost | 0.713 | 0.501 | 0.719 | 0.602 |
| RS1 | MLP | 0.677 | 0.454 | 0.638 | 0.546 |
| RS1–2 | Logistic Regression | 0.598 | 0.444 | 0.553 | 0.408 |
| RS1–2 | Random Forest | 0.732 | 0.549 | 0.709 | 0.528 |
| RS1–2 | XGBoost | 0.729 | 0.535 | 0.711 | 0.536 |
| RS1–2 | MLP | 0.620 | 0.424 | 0.575 | 0.405 |
| RS1–3 | Logistic Regression | 0.653 | 0.476 | 0.696 | 0.523 |
| RS1–3 | Random Forest | 0.795 | 0.615 | 0.817 | 0.592 |
| RS1–3 | XGBoost | 0.791 | 0.606 | 0.807 | 0.641 |
| RS1–3 | MLP | 0.735 | 0.518 | 0.749 | 0.532 |
| RS1–5 | Logistic Regression | 0.816 | 0.574 | 0.757 | 0.531 |
| RS1–5 | Random Forest | 0.926 | 0.757 | 0.944 | 0.820 |
| RS1–5 | XGBoost | 0.866 | 0.626 | 0.876 | 0.635 |
| RS1–5 | MLP | 0.784 | 0.543 | 0.749 | 0.516 |

Among goalkeepers, as shown in Table 12, Random Forest achieved the highest performance in both primary metrics across all four observation windows using raw. After five seasons, it achieved Macro ROC AUC of 0.926 and Macro Average Precision of 0.757.

In normalized, Random Forest achieved the highest Macro ROC AUC in three of the four observation windows, reaching 0.944 after five seasons. The exception was RS1–2, where XGBoost achieved slightly higher values in both primary metrics, with Macro ROC AUC of 0.711 compared with 0.709 for Random Forest, and Macro Average Precision of 0.536 compared with 0.528. XGBoost also achieved the highest Macro Average Precision in RS1–3, whereas Random Forest led both primary metrics in RS1–5, with Macro ROC AUC of 0.944 and Macro Average Precision of 0.820.

Nevertheless, strong ranking performance does not necessarily indicate reliable identification of the Superstar class, given the very small number of players belonging to that class.

### 6.4.2. Defenders

Defenders constitute the largest positional group, comprising between 795 and 812 players depending on the observation window. In RS1–5, the test set included 163 defenders, four of whom were classified as Superstar.

**Table 13. Test-set Macro ROC AUC and Macro Average Precision (AP) for defenders, by observation window and algorithm, in both representations.**

| Window | Algorithm | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---|---:|---:|---:|---:|
| RS1 | Logistic Regression | 0.757 | 0.443 | 0.760 | 0.433 |
| RS1 | Random Forest | 0.754 | 0.430 | 0.702 | 0.422 |
| RS1 | XGBoost | 0.757 | 0.444 | 0.748 | 0.451 |
| RS1 | MLP | 0.750 | 0.444 | 0.754 | 0.437 |
| RS1–2 | Logistic Regression | 0.691 | 0.424 | 0.704 | 0.433 |
| RS1–2 | Random Forest | 0.740 | 0.418 | 0.765 | 0.428 |
| RS1–2 | XGBoost | 0.703 | 0.405 | 0.730 | 0.427 |
| RS1–2 | MLP | 0.733 | 0.462 | 0.761 | 0.438 |
| RS1–3 | Logistic Regression | 0.784 | 0.465 | 0.791 | 0.488 |
| RS1–3 | Random Forest | 0.822 | 0.494 | 0.822 | 0.488 |
| RS1–3 | XGBoost | 0.803 | 0.467 | 0.848 | 0.528 |
| RS1–3 | MLP | 0.816 | 0.513 | 0.819 | 0.556 |
| RS1–5 | Logistic Regression | 0.806 | 0.453 | 0.823 | 0.490 |
| RS1–5 | Random Forest | 0.858 | 0.546 | 0.867 | 0.560 |
| RS1–5 | XGBoost | 0.841 | 0.510 | 0.847 | 0.520 |
| RS1–5 | MLP | 0.809 | 0.448 | 0.784 | 0.471 |

In raw, as shown in Table 13, Random Forest achieved the highest performance after five seasons, with ROC AUC of 0.858 and AP of 0.546. In normalized, the corresponding values were 0.867 and 0.560.

Unlike midfielders, defenders did not exhibit continuous improvement in Macro ROC AUC at every transition between observation windows. In raw, ROC AUC declined from the one-season to the two-season window for all four algorithms before increasing in the longer windows.

In normalized, improvements were observed in some configurations, particularly in the RS1–3 ROC AUC results for XGBoost. However, normalization did not improve every algorithm or metric.

### 6.4.3. Midfielders

The midfielder group comprises between 655 and 681 players depending on the observation window. In RS1–5, the test set included 130 midfielders, four of whom belonged to Superstar.

**Table 14. Test-set Macro ROC AUC and Macro Average Precision (AP) for midfielders, by observation window and algorithm, in both representations.**

| Window | Algorithm | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---|---:|---:|---:|---:|
| RS1 | Logistic Regression | 0.685 | 0.401 | 0.661 | 0.406 |
| RS1 | Random Forest | 0.677 | 0.406 | 0.647 | 0.406 |
| RS1 | XGBoost | 0.694 | 0.430 | 0.697 | 0.416 |
| RS1 | MLP | 0.721 | 0.440 | 0.727 | 0.452 |
| RS1–2 | Logistic Regression | 0.743 | 0.451 | 0.738 | 0.443 |
| RS1–2 | Random Forest | 0.734 | 0.501 | 0.756 | 0.490 |
| RS1–2 | XGBoost | 0.801 | 0.562 | 0.739 | 0.538 |
| RS1–2 | MLP | 0.762 | 0.486 | 0.748 | 0.489 |
| RS1–3 | Logistic Regression | 0.768 | 0.500 | 0.731 | 0.487 |
| RS1–3 | Random Forest | 0.773 | 0.449 | 0.795 | 0.460 |
| RS1–3 | XGBoost | 0.807 | 0.489 | 0.801 | 0.475 |
| RS1–3 | MLP | 0.820 | 0.541 | 0.780 | 0.562 |
| RS1–5 | Logistic Regression | 0.886 | 0.584 | 0.882 | 0.576 |
| RS1–5 | Random Forest | 0.901 | 0.600 | 0.897 | 0.607 |
| RS1–5 | XGBoost | 0.882 | 0.575 | 0.892 | 0.626 |
| RS1–5 | MLP | 0.835 | 0.508 | 0.876 | 0.577 |

As shown in Table 14, the midfielder group exhibited a clear overall improvement in raw relative to the one-season baseline. Across all four algorithms, both primary evaluation metrics were higher in each of the three longer observation windows than in RS1, yielding 24 positive comparisons. Macro ROC AUC increased at every consecutive transition for all four algorithms. However, Macro Average Precision did not increase monotonically: Random Forest and XGBoost showed declines from RS1–2 to RS1–3, while MLP declined from RS1–3 to RS1–5. Thus, the findings demonstrate consistent improvements relative to the one-season baseline, rather than uninterrupted improvement in every metric as the observation window expands.

MLP led after one research season, XGBoost after two seasons, and MLP again after three seasons. In RS1–5, Random Forest achieved the highest performance, with ROC AUC of 0.901 and AP of 0.600.

A similar pattern was observed in normalized regarding the advantage of longer observation windows, although the leading algorithm differed by metric. After five seasons, Random Forest led in ROC AUC with 0.897, whereas XGBoost led in AP with 0.626.

### 6.4.4. Forwards

The forward group comprises between 490 and 507 players depending on the observation window. In RS1–5, the test set included 101 forwards, five of whom belonged to Superstar.

**Table 15. Test-set Macro ROC AUC and Macro Average Precision (AP) for forwards, by observation window and algorithm, in both representations.**

| Window | Algorithm | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---|---:|---:|---:|---:|
| RS1 | Logistic Regression | 0.793 | 0.627 | 0.790 | 0.557 |
| RS1 | Random Forest | 0.742 | 0.555 | 0.733 | 0.485 |
| RS1 | XGBoost | 0.733 | 0.488 | 0.707 | 0.486 |
| RS1 | MLP | 0.753 | 0.581 | 0.759 | 0.602 |
| RS1–2 | Logistic Regression | 0.761 | 0.609 | 0.764 | 0.593 |
| RS1–2 | Random Forest | 0.799 | 0.558 | 0.765 | 0.556 |
| RS1–2 | XGBoost | 0.744 | 0.505 | 0.829 | 0.519 |
| RS1–2 | MLP | 0.739 | 0.458 | 0.706 | 0.450 |
| RS1–3 | Logistic Regression | 0.809 | 0.652 | 0.809 | 0.617 |
| RS1–3 | Random Forest | 0.863 | 0.628 | 0.847 | 0.603 |
| RS1–3 | XGBoost | 0.845 | 0.655 | 0.853 | 0.685 |
| RS1–3 | MLP | 0.793 | 0.496 | 0.736 | 0.477 |
| RS1–5 | Logistic Regression | 0.807 | 0.571 | 0.819 | 0.552 |
| RS1–5 | Random Forest | 0.907 | 0.816 | 0.881 | 0.766 |
| RS1–5 | XGBoost | 0.901 | 0.837 | 0.886 | 0.801 |
| RS1–5 | MLP | 0.818 | 0.609 | 0.807 | 0.568 |

In the one-season raw window, as shown in Table 15, Logistic Regression achieved the highest performance in both primary metrics, with ROC AUC of 0.793 and AP of 0.627. This result indicates that a linear model can be competitive with more complex approaches when early-career information is limited.

In the longer windows, Random Forest and XGBoost were particularly prominent. After five seasons, Random Forest achieved the highest ROC AUC of 0.907, whereas XGBoost obtained the highest AP of 0.837. The latter was the highest Macro Average Precision among the 64 position-by-window-by-algorithm models evaluated in the raw representation.

In normalized, XGBoost led in both metrics for the RS1–5 window, with ROC AUC of 0.886 and AP of 0.801.

### 6.4.5. Summary of Differences Between Positional Groups

The group-specific results indicate that predictive performance and the leading algorithm vary by player position. Goalkeepers achieved particularly high performance in the longest window, although the test sample was small. Improvement between windows was less continuous for defenders, whereas midfielders showed a particularly consistent improvement pattern in raw. Forwards achieved the highest AP values in the longer windows.

Nevertheless, the metric values alone do not establish that one positional group can be predicted more reliably than another under all conditions. The groups differ in size, class composition, and the features used by their models. Moreover, these values are based on a single test set.

These findings highlight the importance of reporting position-specific results alongside aggregate performance.

## 6.5. Predictive Results by Career Class

In addition to aggregate and position-specific performance, results were examined for the three career classes: Regular, Elite, and Superstar. Following the NBA study, evaluation included class-specific Precision, Recall, F1, ROC AUC, and Average Precision. This examination is particularly important given the class imbalance, which can conceal difficulties in identifying minority classes when relying solely on aggregate metrics.

The Superstar class comprises only 74 of the 2,101 players, including 59 in the training set and 15 in the test set. Because models were trained separately for each positional group, the number of Superstar examples available to each model was even smaller. This limited number of observations restricts the information available for learning the characteristics of the class and makes performance evaluation sensitive to the classification of individual players.

To illustrate differences between career classes, Table 16 presents the results of Random Forest in the RS1–5 window using raw, separately for the four positional groups. This configuration was selected because of its descriptive lead in aggregate performance, not as the result of an additional model-selection stage.

**Table 16. Test-set performance by career class and positional group for Random Forest in the RS1–5 window, raw representation.**

| Position | Class | Number of players (n) | Precision | Recall | F1 | ROC AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| Goalkeepers | Regular | 18 | 1.000 | 0.944 | 0.971 | 0.982 | 0.992 |
| Goalkeepers | Elite | 7 | 0.833 | 0.714 | 0.769 | 0.836 | 0.695 |
| Goalkeepers | Superstar | 2 | 0.500 | 1.000 | 0.667 | 0.960 | 0.583 |
| Defenders | Regular | 138 | 0.917 | 0.957 | 0.936 | 0.823 | 0.951 |
| Defenders | Elite | 21 | 0.526 | 0.476 | 0.500 | 0.782 | 0.360 |
| Defenders | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.967 | 0.325 |
| Midfielders | Regular | 99 | 0.908 | 0.899 | 0.904 | 0.918 | 0.972 |
| Midfielders | Elite | 27 | 0.563 | 0.667 | 0.610 | 0.881 | 0.661 |
| Midfielders | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.905 | 0.167 |
| Forwards | Regular | 77 | 0.944 | 0.870 | 0.905 | 0.894 | 0.961 |
| Forwards | Elite | 19 | 0.583 | 0.737 | 0.651 | 0.850 | 0.625 |
| Forwards | Superstar | 5 | 0.667 | 0.800 | 0.727 | 0.977 | 0.863 |

*Note: Results were calculated on the final test set. The column n indicates the number of players actually belonging to each class, not the number predicted by the model to belong to that class.*

Table 16 shows that Regular was identified relatively well across all positional groups, with F1 values ranging from 0.904 to 0.971. Performance for Elite was lower, with F1 values of 0.500–0.769, while substantial differences were observed between positional groups for Superstar.

Both Superstar goalkeepers in the test set were correctly identified, as were four of the five Superstar forwards. In contrast, none of the four Superstar defenders or four Superstar midfielders was correctly identified, resulting in Recall and F1 values of zero for Superstar in both groups. This represents a failure to identify the class categorically in the examined test subsets.

However, ROC AUC remained high in those configurations: 0.967 for defenders and 0.905 for midfielders. This discrepancy reflects the distinction between ranking ability and categorical classification. ROC AUC examines how effectively the model ranks Superstar players above those from other classes, whereas F1 is based on the classes actually predicted. A model may therefore rank Superstar players relatively highly while still assigning them to Elite or Regular when the predicted probability of another class is greater. No dedicated adjustment of decision thresholds for rare classes was performed in this study.

At the aggregate level, Random Forest in RS1–5 using raw correctly identified six of the 15 Superstar players, corresponding to Recall of 40%. Of the nine players not identified, eight were classified as Elite and one as Regular. This occurred despite the model achieving overall Accuracy of 85.04%. Thus, notwithstanding its strong aggregate performance, the model missed 60% of the Superstar players, although most of those missed were assigned to the second-highest career class.

These results must be interpreted cautiously because of the small size of the Superstar class. For example, when a test group contains only four Superstar players, identifying one additional player correctly changes Recall by 25 percentage points. Among goalkeepers, each of the two Superstar players represents 50 percentage points. Consequently, neither zero Recall nor 100% Recall in such small groups supports, on its own, stable conclusions about identification performance in a broader population. The balancing methods used during training, SMOTE and class weighting, help address class imbalance but cannot replace additional genuine Superstar examples.

In summary, the results indicate relatively strong discrimination alongside difficulties in categorically identifying Superstar in certain positional groups. This limitation is significant for applications intended to identify future superstars, but it should not be interpreted as a complete absence of discriminative ability. The small number of Superstar players in training and testing limits both learning and the generalizability of the evaluation results, requiring a distinction between ranking metrics and final categorical classification metrics.

## 6.6. Effect of Observation-Window Length — Examination of H1

H1 examines whether extending the observation window during the early stages of a player's career improves the ability to predict future career status. To evaluate this hypothesis, performance was compared across the four observation windows in both data representations, using the same test set of 421 players.

Table 17 presents the average values of the two primary evaluation metrics across the four algorithms, following aggregation of results across the four positional groups.

**Table 17. Aggregate Macro ROC AUC and Macro Average Precision (AP) averaged across the four algorithms, by observation window and representation.**

| Observation window | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---:|---:|---:|---:|
| RS1 | 0.7285 | 0.4673 | 0.7180 | 0.4689 |
| RS1–2 | 0.7413 | 0.4878 | 0.7451 | 0.4831 |
| RS1–3 | 0.8053 | 0.5385 | 0.8023 | 0.5461 |
| RS1–5 | 0.8535 | 0.6014 | 0.8551 | 0.6063 |

*Note: Values represent averages across the four algorithms of the aggregate performance metrics; they were not calculated by pooling probabilities produced by different models.*

At the level of mean aggregate performance, a consistent increase was observed at every transition between observation windows, for both evaluation metrics and both data representations. In raw, mean ROC AUC increased from 0.7285 after one season to 0.8535 after five seasons, while mean AP increased from 0.4673 to 0.6014. A similar pattern was observed in normalized.

However, a consistent increase in the averages does not imply that every algorithm improved at every transition between windows. As shown in Section 6.3, two small exceptions occurred in raw when moving from one to two seasons: a decline in Logistic Regression ROC AUC and a decline in MLP AP. Nevertheless, all four algorithms improved in both metrics when comparing the shortest and longest windows.

The pattern was not entirely uniform across positional groups either. Improvement was particularly consistent among midfielders, whereas defenders exhibited a slight decline in performance between one and two seasons, followed by improvements in the longer windows.

Developmental features become available from the two-season window onward. Consequently, further improvements in the three- and five-season windows cannot be attributed solely to their introduction. Longer windows also provide more information about players' performance levels, consistency, participation, and changes throughout their careers.

The findings provide consistent support for H1, indicating that early-career information accumulated across more seasons is associated with improved predictive performance. However, the experiment does not isolate the individual contribution of each type of information to the observed improvement.

A similar trend was reported in the NBA study, where predictive performance improved as observation windows expanded from one to three and five seasons. The present study extends this examination by incorporating an additional two-season window and conducting separate comparisons across positional groups.

## 6.7. Comparison Between Algorithms

To compare the four algorithms, test-set results were examined separately for each of the 16 datasets within each representation. These datasets result from combining four positional groups—goalkeepers, defenders, midfielders, and forwards—with four observation windows: RS1, RS1–2, RS1–3, and RS1–5.

Within each dataset, the four algorithms were compared to determine which achieved the highest Macro ROC AUC and Macro Average Precision. Thus, 16 comparisons were conducted for each metric within each data representation, yielding 32 descriptive comparisons of the leading algorithm per representation.

Table 18 shows the number of datasets in which each algorithm achieved the highest score, separately by metric and data representation.

**Table 18. Number of datasets in which each algorithm achieved the highest score, by metric and representation.**

| Algorithm | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---:|---:|---:|---:|
| Logistic Regression | 1 | 2 | 2 | 1 |
| Random Forest | 11 | 6 | 7 | 3 |
| XGBoost | 2 | 4 | 6 | 7 |
| MLP | 2 | 4 | 1 | 5 |
| Total datasets | 16 | 16 | 16 | 16 |

*Note: Each value represents the number of datasets in which the algorithm achieved the highest result among the four algorithms for the corresponding positional group and observation window. The comparison is descriptive and based on the final test set.*

In raw, Random Forest led in ROC AUC in 11 of the 16 datasets and in AP in six datasets. In normalized, Random Forest led in ROC AUC in seven datasets, whereas XGBoost led in AP in seven datasets.

The results indicate a descriptive advantage for tree-based models, but not the complete dominance of a single algorithm. The leading algorithm varied according to positional group, observation window, data representation, and evaluation metric.

Random Forest was particularly prominent among goalkeepers in raw, where it led in both metrics across all four observation windows. In contrast, the leading algorithm changed between observation windows for midfielders. Differences between metrics were also observed among forwards, with Random Forest prominent in ROC AUC and XGBoost in AP in the longer windows.

Logistic Regression also achieved competitive results in certain configurations. For example, among forwards after one season, it led in both primary metrics in raw, with ROC AUC of 0.7931 and AP of 0.6274.

Overall, Random Forest was the most frequent leader in ROC AUC, particularly in raw, whereas XGBoost was more prominent in AP in normalized. However, a descriptive lead does not establish the statistical superiority of an algorithm. Statistical differences between algorithms are examined in Section 6.12.

## 6.8. Importance of Performance Metrics and Developmental Features — Examination of H2

H2 examines the explanatory importance of advanced performance metrics and features describing development throughout the observation window relative to traditional performance metrics.

To examine this hypothesis, SHAP rankings from 48 nonlinear models were analyzed within each data representation. Comparisons were based on relative rank percentiles, enabling the positions of features to be compared across models with different numbers of selected features.

The analysis was conducted separately for the two data representations to examine whether the explanatory findings remained consistent after normalization of professional performance metrics.

### 6.8.1. Advanced Versus Traditional Performance Metrics

Across both representations, traditional performance metrics achieved higher mean importance rank percentiles than advanced performance metrics.

In raw, the mean percentile was 0.4442 for advanced metrics compared with 0.4785 for traditional metrics. In normalized, the corresponding means were 0.4351 and 0.4816, respectively.

For a direct comparison between feature families, the difference between their mean importance rank percentiles was calculated within each model, and these model-level differences were then averaged. The results are presented in Table 19, separately by positional group and data representation.

**Table 19. Mean difference in importance rank percentile between advanced and traditional performance metrics, by positional group and representation.**

| Positional group | raw — Advanced minus traditional | normalized — Advanced minus traditional |
|---|---:|---:|
| Goalkeepers | +0.0067 | +0.1158 |
| Defenders | +0.1192 | +0.0512 |
| Midfielders | −0.1289 | −0.1150 |
| Forwards | −0.1175 | −0.1666 |
| All models | −0.0301 | −0.0287 |

*Note: A positive value indicates a relative advantage for advanced metrics, whereas a negative value indicates an advantage for traditional metrics. Differences were calculated at the model level before averaging.*

The results show that advanced metrics did not exhibit an overall advantage in either representation, although their importance varied between positional groups.

Among defenders, advanced metrics were more prominent in both representations, with a larger advantage in raw. Notable features in this group included progressive pass accuracy, possession-adjusted interceptions, and defensive duel success rate.

Among goalkeepers, the difference was small in raw, but advanced metrics showed a clearer advantage in normalized. In contrast, traditional metrics were more important on average among midfielders and forwards in both representations. Prominent traditional metrics included shots per 90 minutes, non-penalty goals, and passes into the penalty area.

These findings indicate that the importance of advanced metrics depends on player position. Normalization changed the magnitude of the differences between feature families in some cases but did not alter the overall conclusion.

### 6.8.2. Importance of Developmental Features

The second component of H2 concerns 16 features describing changes in professional performance, participation, market value, and competitive level over the observation window. This component is distinct from the 13-feature developmental feature family used in the six-family SHAP analysis presented in Section 6.9: it additionally includes the latest change in market value, market value relative to a previous peak, and the direction of movement between competitive tiers. Consequently, the importance summaries reported for the H2 developmental component and for the developmental feature family refer to different, although overlapping, feature sets.

As with advanced metrics, the importance of developmental features was compared with that of traditional metrics. The overall comparison is presented in Table 20.

**Table 20. Mean importance rank percentile of developmental features and traditional performance metrics, by representation.**

| Data representation | Developmental features | Traditional metrics |
|---|---:|---:|
| raw | 0.4303 | 0.4785 |
| normalized | 0.4450 | 0.4816 |

*Note: Values are mean rank percentiles of features actually selected across the relevant models, calculated for the 16-feature developmental component defined above.*

Overall, developmental features achieved lower mean importance than traditional metrics in both representations. However, this comparison of aggregate means does not imply that every developmental feature or observation window was less important.

The effect of observation-window length on the relative importance of developmental features was also examined, as shown in Table 21.

**Table 21. Mean importance rank percentile of developmental features by observation window and representation.**

| Observation window | raw | normalized |
|---|---:|---:|
| RS1–2 | 0.3854 | 0.399 |
| RS1–3 | 0.4359 | 0.468 |
| RS1–5 | 0.4588 | 0.461 |

*Note: Developmental features are not available in RS1 because calculating change requires at least two observation seasons.*

In raw, the mean importance of developmental features increased at every transition between observation windows. In normalized, it increased from the two-season to the three-season window before declining slightly in the five-season window.

An important distinction must be made between these findings: an increase in the importance of developmental features as the observation window expands does not necessarily mean that they become more important than traditional metrics. Indeed, in normalized, the paired comparison with traditional metrics was negative in RS1–2 but slightly positive in RS1–3 and RS1–5. Thus, the relative importance of these information types also changes with the observation window.

Differences were also observed between positional groups. In raw, the highest mean importance values were obtained among midfielders (0.4904) and goalkeepers (0.4740). In normalized, the corresponding means were 0.511 for midfielders and 0.467 for goalkeepers, compared with 0.413 for defenders and 0.397 for forwards.

Prominent features included changes in clean-sheet rates for goalkeepers, changes in interceptions and progressive passing metrics for midfielders, and changes in xG and dribbling metrics for forwards. In contrast, features describing changes in competitive level had relatively low importance.

These findings indicate that information about player development has explanatory importance in certain positional groups and observation windows, but no general or consistent advantage over traditional metrics was established.

### 6.8.3. Summary of H2 Findings

The combined examination of advanced performance metrics and developmental features provides mixed support for H2.

Advanced performance metrics were particularly prominent among defenders and goalkeepers, whereas traditional metrics generally achieved higher average importance among midfielders and forwards. Developmental features were meaningful in some configurations, and their relative importance tended to increase with longer observation windows.

In the NBA study, advanced efficiency metrics, particularly PER and Win Shares, were consistently prominent. By contrast, the present study did not identify a general advantage for advanced metrics; their importance varied by position and feature type.

It must be emphasized that SHAP analysis describes the contributions of features to predictions generated by the trained models. Because no feature-family ablation experiments involving retraining were conducted, the rankings do not establish that these features independently improved predictive performance.

## 6.9. Importance of Market Value and Transfers — Examination of H2B

H2B examines whether market value and transfer information constitute prominent and consistent explanatory factors in predicting future career status. This analysis extends the NBA study by incorporating economic information on early-career development.

The SHAP analysis showed that the market value and transfers feature family achieved the highest mean importance rank percentile among the six feature families in both data representations, as reported in Table 22.

**Table 22. Mean importance rank percentile of the six feature families, by representation.**

| Feature family | raw | normalized |
|---|---:|---:|
| Market value and transfers | 0.6241 | 0.6263 |
| Demographic and physical features | 0.5902 | 0.5962 |
| Participation and competitive context | 0.5326 | 0.5363 |
| Traditional performance metrics | 0.4785 | 0.4816 |
| Developmental features | 0.4527 | 0.4623 |
| Advanced performance metrics | 0.4442 | 0.4351 |

*Note: Values represent mean rank percentiles of features actually selected, rather than absolute SHAP magnitudes.*

The market value feature family ranked first in both representations. In raw, it achieved an average advantage of 0.1578 over traditional metrics in paired model-level comparisons, and at least one feature from this family appeared among the three most important features in 47 of the 48 analyzed models.

Much of this prominence was attributable to the most recent market value observed within the observation window (`mv_log_last_horizon`). This feature was selected in all 16 datasets, appeared among the three most important features in 47 of the 48 models, and achieved a mean importance rank percentile of 0.9820.

These findings provide consistent support for H2B in terms of the explanatory prominence of economic information, particularly the most recently observed market value.

However, as discussed in Section 4.6.4, there is partial conceptual overlap between market value as an input feature and the market value rankings used in some criteria defining the career classes. Its high importance should therefore not be interpreted as evidence of an independent contribution to predicting professional success unrelated to market assessments.

## 6.10. Misclassification Analysis

In addition to evaluation metrics, extreme misclassification cases were analyzed, focusing on errors involving the two extreme career classes, Regular and Superstar. Following the NBA study, the analysis aimed to identify recurring error patterns and to illustrate, through individual players, the challenges of predicting future career status using early-career information.

The first analysis examined the held-out predictions generated by the 64 position-specific models in raw. Across four observation windows and four algorithms, the 421 held-out players accounted for 6,736 classification events, with each player evaluated by the model corresponding to their positional group in each observation window. The analysis focused on three non-overlapping types of misclassification involving the Superstar class, as presented in Table 23.

**Table 23. Misclassification events involving the Superstar class, by observation window, raw representation.**

| Observation window | Superstar predicted as Regular | Superstar predicted as Elite | Regular predicted as Superstar | Total |
|---|---:|---:|---:|---:|
| RS1 | 18 | 26 | 59 | 103 |
| RS1–2 | 11 | 37 | 48 | 96 |
| RS1–3 | 3 | 38 | 43 | 84 |
| RS1–5 | 6 | 29 | 24 | 59 |
| Total | 38 | 130 | 174 | 342 |

*Note: The counts represent classification events, not unique players. The same player may contribute multiple predictions across algorithms and observation windows. The three categories shown are mutually exclusive within each classification event and total 342 events out of the 6,736 held-out predictions in raw. They describe selected Superstar-related error types rather than the overall misclassification rate. The underlying error exports contain 380 rows because the 38 Superstar-to-Regular events appear both in the specific Superstar-to-Regular export and in the broader export of all incorrectly classified Superstars. After accounting for this overlap, the three categories shown in the table comprise 342 non-overlapping events.*

The results show that the number of examined errors declined with observation-window length, from 103 in RS1 to 59 in RS1–5. In particular, cases in which Superstar players were classified as Regular declined from 18 to six, while cases in which Regular players were incorrectly classified as Superstar declined from 59 to 24.

Nevertheless, errors between Elite and Superstar remained common even in longer observation windows. This finding is consistent with the difficulty of categorically identifying Superstar reported in Section 6.5.

Differences were also observed between algorithms. Logistic Regression tended to classify more Regular players as Superstar, whereas Random Forest produced fewer errors of this type but missed more Superstar players by classifying them as Regular. This illustrates the potential trade-off between identifying a rare class and the risk of incorrectly assigning players to it.

### 6.10.1. Individual Examples of Misclassification

Following the NBA study, individual players whose predictions were incorrect across several combinations of observation windows and algorithms were also examined. The examples in Table 24 were selected from misclassification records in normalized and complement the quantitative analysis of raw presented above.

**Table 24. Individual examples of misclassified players, normalized representation.**

| Player | Actual class | Examples of incorrect predictions |
|---|---|---|
| Rúben Dias | Superstar | Elite |
| Martin Ødegaard | Superstar | Regular or Elite |
| Thibaut Courtois | Superstar | Regular or Elite |
| Dan-Axel Zagadou | Regular | Superstar |
| Daniele Rugani | Regular | Superstar |

*Note: Table 24 presents documented incorrect classifications for these players, not all predictions generated for them.*

The cases of Rúben Dias, Martin Ødegaard, and Thibaut Courtois illustrate the difficulties involved in identifying players who actually belonged to Superstar. Dias was consistently classified as Elite, while Ødegaard and Courtois were classified as Regular in some predictions. Thus, the models did not always identify their subsequent career status correctly, even when different observation windows were examined.

By contrast, Dan-Axel Zagadou and Daniele Rugani illustrate errors in the opposite direction. Both belonged to Regular according to the study's classification criteria, but in some predictions they were classified as Superstar. These cases demonstrate how early-career data may lead to an overestimation of future career status.

It should be emphasized that these examples illustrate error patterns only. Possible factors, such as later professional development, limited playing time, or changes in competitive level, were not examined causally for each player.

In summary, the misclassification analysis identifies two principal difficulties: failing to identify players who ultimately reached Superstar status and overestimating the status of players who belonged to Regular. Extending the observation window reduced the frequency of the examined errors but did not eliminate the difficulty of distinguishing between career classes. The individual cases illustrate these limitations, similar to the player-level analysis presented in the NBA study.

## 6.11. Effect of Data Normalization — Examination of H3

H3 examines whether normalizing performance metrics relative to season and position improves predictive performance compared with using the original metric values.

The paired comparison provided mixed and partial evidence for H3, with no consistent overall predictive advantage for the normalized representation. The remainder of this section presents the comparison and the evidence supporting that conclusion.

A paired comparison of raw and normalized results was conducted for this purpose. The comparison included 64 matched model pairs sharing the same positional group, observation window, and algorithm, together with 16 aggregate comparisons following aggregation across the four positional groups.

For each comparison, the difference between normalized and raw performance was calculated. A positive value indicates an advantage for normalization, whereas a negative value indicates an advantage for the original representation.

### 6.11.1. Overall Comparison

Table 25 presents the mean differences in the two primary evaluation metrics at the level of position-specific models and aggregate results.

**Table 25. Mean difference between the normalized and raw representations in Macro ROC AUC and Macro Average Precision (AP), at the position-specific and aggregate levels.**

| Comparison level | Metric | Mean difference: normalized − raw | Positive comparisons |
|---|---|---:|---:|
| 16 aggregate results | Macro ROC AUC | −0.0020 | 9 of 16 |
| 16 aggregate results | Macro AP | +0.0023 | 8 of 16 |
| 64 position-specific models | Macro ROC AUC | −0.0026 | 33 of 64 |
| 64 position-specific models | Macro AP | +0.0034 | 32 of 64 |

At the aggregate level, raw achieved a small average advantage in ROC AUC, while normalized achieved a small average advantage in AP. A similar pattern was observed across the 64 position-specific models.

In 17 of the 64 position-specific comparisons, the two metrics changed in opposite directions: normalization improved one metric but reduced the other. Furthermore, there was no combination of observation window and metric for which all four algorithms showed a uniform direction of change in aggregate results.

These findings do not indicate a consistent advantage for either data representation.

### 6.11.2. Effect of Normalization by Positional Group and Algorithm

The position-specific comparison showed that the effect of normalization was not uniform, as reported in Table 26.

**Table 26. Mean change in Macro ROC AUC and Macro Average Precision (AP) under normalization, by positional group.**

| Positional group | Mean change in ROC AUC | Mean change in AP |
|---|---:|---:|
| Goalkeepers | −0.0021 | +0.0159 |
| Defenders | +0.0064 | +0.0128 |
| Midfielders | −0.0075 | +0.0056 |
| Forwards | −0.0073 | −0.0208 |

Among defenders, normalization achieved a mean advantage in both metrics, with ROC AUC improving in 13 of the 16 comparisons for this group.

By contrast, forwards exhibited an average decline in both metrics, particularly AP. For goalkeepers and midfielders, the directions differed by metric: raw had a small advantage in ROC AUC, while normalized had a small advantage in AP.

Differences were also observed between algorithms. XGBoost was the only algorithm showing an average improvement in both metrics, with increases of 0.0051 in ROC AUC and 0.0156 in AP. Random Forest, by contrast, exhibited small average declines in both. For Logistic Regression and MLP, different representations were favored by the two metrics.

These results indicate that the effect of normalization depends on both player position and algorithm and should not be regarded as a transformation that guarantees uniform improvements in predictive performance.

### 6.11.3. Consistency Between Cross-Validation and Test-Set Results

To examine the stability of the comparison, the study assessed whether the effect of normalization was similar in cross-validation and on the test set.

In cross-validation, normalized achieved a small mean advantage in both metrics: 0.0036 in ROC AUC and 0.0034 in AP. In contrast, the test set showed mean differences of −0.0026 in ROC AUC and +0.0034 in AP.

The direction of change was identical between the two evaluation stages in only 22 of the 64 datasets for ROC AUC and 26 of the 64 for AP.

This finding indicates limited stability in the effect of normalization across evaluation stages and emphasizes that an improvement observed in cross-validation does not guarantee a similar improvement on the test set.

### 6.11.4. Stability of Feature Selection and SHAP Analyses

Despite differences in predictive performance, the identities of the features selected in the two representations were relatively stable. As shown in Section 5.4.4, identical feature lists were obtained in eight of the 16 datasets, and the mean Jaccard similarity between lists was 0.9627.

SHAP rankings also showed similarities between representations. The same feature ranked first in 42 of the 48 paired models, and the mean Spearman rank correlation between rank percentiles was 0.774.

Overall, the ranking of the six feature families remained unchanged between representations: market value and transfers ranked first, followed by demographic and physical features, participation and competitive context, traditional performance metrics, developmental features, and advanced performance metrics.

However, the relative rankings changed in some positional groups. For example, among defenders, the advanced performance metrics family declined from second place in raw to fourth place in normalized.

These findings indicate that the identities of the principal features remained relatively stable between representations, even though normalization had no consistent effect on predictive performance.

### 6.11.5. Effect of Normalization on Misclassification

The comparison between representations also examined categorical predictions at the player level. A total of 6,736 matched prediction pairs were evaluated across the four observation windows and four algorithms. These pairs correspond to the same player, observation-window, and algorithm combinations that underlie the 6,736 raw classification events described in Section 6.10, with each pair comparing the raw and the normalized prediction for one such combination.

**Table 27. Outcomes of the 6,736 matched prediction pairs comparing the raw and normalized representations.**

| Outcome of representation comparison | Number of predictions |
|---|---:|
| Correct in both representations | 4,688 |
| Incorrect in raw, corrected in normalized | 266 |
| Correct in raw, incorrect in normalized | 301 |
| Same incorrect prediction in both representations | 1,366 |
| Incorrect in both representations, but with different predicted classes | 115 |
| Total matched prediction pairs | 6,736 |

Table 27 shows that normalization corrected 266 previously incorrect predictions but also changed 301 previously correct predictions into errors. Thus, the normalized representation produced 35 fewer correct predictions overall.

This comparison illustrates that normalization may improve predictions for some players while worsening them for others. Accordingly, no overall consistent advantage for normalization was found at the categorical prediction level either.

### 6.11.6. Summary of H3 Findings

The comparison provides mixed and partial support for H3.

Normalization improved predictive performance in some configurations, particularly among defenders and in XGBoost models, but it did not provide a consistent advantage across positional groups, observation windows, and algorithms.

Therefore, the present study does not establish that normalizing performance metrics relative to season and position generally improves predictive performance. Nevertheless, the results identify certain conditions under which such an adjustment may be beneficial.

Similar to the NBA study, which examined adjustment of performance metrics for different historical periods, the present study did not find a uniform and clear advantage for the adjusted representation. However, the differences between the adjustment methods and the conclusions that can be drawn from each study must be acknowledged.

The raw–normalized comparison was descriptive, and no dedicated significance test was performed to evaluate differences between representations. Consequently, the results do not establish a statistically significant advantage for either representation, nor do they demonstrate statistical equivalence between them.

## 6.12. Statistical Comparison Between Algorithms

To examine differences between the four algorithms, Friedman tests were conducted using cross-validation fold results, following the protocol described in Section 5.11 and the approach employed in the NBA study.

Tests were conducted separately for each positional group and observation window using Macro ROC AUC and Macro F1. Each data representation included 32 tests: 16 per metric. P-values were adjusted using the Holm correction separately for each metric family.

**Table 28. Number of Friedman tests significant after Holm correction, by metric and representation.**

| Metric | Tests per representation | Significant in raw | Significant in normalized |
|---|---:|---:|---:|
| Macro ROC AUC | 16 | 1 | 0 |
| Macro F1 | 16 | 0 | 0 |
| Total | 32 | 1 | 0 |

As Table 28 shows, only one comparison remained significant after Holm correction in raw: forwards in RS1–3 for Macro ROC AUC. This configuration produced a Friedman statistic of χ² = 17.16 and a Holm-adjusted p-value of 0.0105.

The Nemenyi post hoc test showed that Random Forest significantly outperformed Logistic Regression and MLP, with p-values of 0.0016 and 0.0030, respectively. No significant difference was found between Random Forest and XGBoost.

The remaining 31 tests in raw were not significant after Holm correction. No tests were significant in normalized, so no Nemenyi post hoc comparisons were performed for this representation.

These findings indicate that most datasets did not provide sufficient statistical evidence of performance differences between the four algorithms. However, a lack of significance does not establish that the algorithms are equivalent in performance.

The statistical comparisons in the NBA study likewise did not establish a consistent significant advantage for a single algorithm. The original study identified several significant Friedman test results, but subsequent tests found only a limited number of statistically significant pairwise differences.

Accordingly, a distinction must be made between the descriptive lead of Random Forest in many test-set results and the limited statistical evidence of differences between the algorithms.

Importantly, the Friedman and Nemenyi tests examined differences between algorithms within each data representation, not differences between raw and normalized. Furthermore, no separate statistical significance tests were conducted for H1, H2, H2B, or H3.

## 6.13. Summary of Findings in Relation to the Research Hypotheses

The experiment examined the ability to predict future career status using four observation windows, four positional groups, four algorithms, and two data representations.

The results indicate a clear improvement in predictive performance as observation-window length increases. Differences were also observed between algorithms, positional groups, and feature types influencing model predictions. The comparison between representations showed that normalization does not produce consistent improvements.

**Table 29. Summary of findings in relation to hypotheses H1, H2, H2B, and H3.**

| Hypothesis | Main finding | Conclusion |
|---|---|---|
| H1 — Extending the observation window | Consistent improvement in mean aggregate performance across all windows, both representations, and both primary metrics, with exceptions in some individual models | Consistent support |
| H2 — Advanced metrics and development | Importance varies by position and feature type, without a general advantage over traditional metrics | Mixed support |
| H2B — Market value and transfers | High and consistent explanatory prominence, particularly for the most recently observed market value | Consistent support for explanatory prominence |
| H3 — Seasonal and positional normalization | Improvements in some configurations and declines in others, without a consistent overall advantage | Mixed and partial support |

The findings summarized in Table 29 emphasize that observation-window length is a major factor associated with predictive performance, whereas algorithm choice and data representation do not produce a uniform advantage under all conditions.

The explainability analysis showed that the importance of professional performance metrics varies between positional groups and that early market value information plays a central role in model predictions. However, the importance of market value must be interpreted in light of its partial conceptual overlap with the definition of career classes.

Similar to the NBA study, the results support the importance of information accumulated over several seasons and the use of explainability analyses to interpret model predictions. At the same time, the division into positional groups and the inclusion of developmental and market value features reveal differences that are not apparent from aggregate evaluation alone.

These findings provide the basis for discussing the study's conclusions, contributions, and limitations in predicting future career status from information observed during the early stages of a player's career.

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

## Acknowledgment

The authors gratefully acknowledge the support of Ben-Gurion University of the Negev and the Stein
Faculty of Computer and Information Science. We also thank Dr. Armin Shmilovici Leib for his
academic supervision and guidance throughout this research.

## ORCID iDs

Ido Harel [ORCID iD to be supplied by the author]

Sagi Horowitz [ORCID iD to be supplied by the author]

## Ethical approval and informed consent statements

This study did not involve any direct interaction with human participants. It analysed existing,
publicly available records of professional footballers — competitive performance, market valuations
and transfers, publicly reported injury-related unavailability, and awards and honours. These
records concern identifiable individuals and were already in the public domain; no information was
obtained directly from the players and no new personal data were generated. Ethical approval and
informed consent were therefore not sought.

## Author contributions

Conceptualization — I.H.; Methodology — I.H. & S.H.; Data curation — I.H.; Software and execution
of the raw-representation experiment — I.H.; Software and execution of the normalized-representation
experiment — S.H.; Design, analysis and interpretation of the joint comparison of the two
representations — I.H.; Technical execution of the joint comparison pipeline — S.H.; Validation —
I.H. & S.H.; Writing, original draft — I.H. & S.H.; Writing, review and editing — I.H. & S.H. Both
authors have read and agreed to the submitted version of the manuscript.

## Funding

This research received no specific grant from any funding agency in the public, commercial, or
not-for-profit sectors.

## Declaration of conflicting interests

The authors declared no potential conflicts of interest with respect to the research, authorship, or
publication of this article. No club, agency, data provider or other external organization
commissioned, funded or influenced this work.

## Data availability statement

The third-party data underlying this study are publicly available. Player performance records were
obtained from a public repository of Wyscout-derived season files at
https://github.com/btgriff/Wyscout_Data/tree/main/Main%20App,<sup>1</sup> and market valuations and
transfer histories from the Transfermarkt-derived dataset at
https://www.kaggle.com/datasets/davidcariboo/player-scores,<sup>2</sup> both accessed in September
2026. Final league positions were reconstructed from historical match results<sup>3</sup> retrieved
in October 2026, and awards and honours were compiled from public encyclopaedic records<sup>4</sup>
and from the governing bodies' own publications,<sup>5,6</sup> with the source recorded for each
individual record. Redistribution of these third-party datasets is governed by their providers'
terms. The reference study's public implementation<sup>7</sup> was also consulted. The research
datasets and experimental outputs constructed in this study have not yet been publicly released;
they are intended for publication at [GITHUB URL FOR OUR CONSTRUCTED RESEARCH DATASETS — TO BE
ADDED AFTER PUBLICATION].

## Notes

1. https://github.com/btgriff/Wyscout_Data/tree/main/Main%20App
2. https://www.kaggle.com/datasets/davidcariboo/player-scores
3. https://www.football-data.co.uk/
4. https://en.wikipedia.org/
5. https://www.uefa.com/
6. https://fifpro.org/
7. https://github.com/DejanMilosevic/nba-player-career-ml

## References

Arndt C and Brefeld U (2016) Predicting the future performance of soccer players. *Statistical
Analysis and Data Mining: The ASA Data Science Journal* 9(5): 373–382. DOI: 10.1002/sam.11321.

Barron D, Ball G, Robins M, et al. (2018) Artificial neural networks and player recruitment in
professional soccer. *PLOS ONE* 13(10): e0205818. DOI: 10.1371/journal.pone.0205818.

Barron D, Ball G, Robins M, et al. (2020) Identifying playing talent in professional football using
artificial neural networks. *Journal of Sports Sciences* 38(11–12): 1211–1220. DOI:
10.1080/02640414.2019.1708036.

Becerra-Patiño BA, Villaseca-Vicuña R, Rada-Perdigón DA, et al. (2026) Performance of professional
soccer players: Multilevel classification using machine learning and SHAP explainability by playing
position. *Data* 11(8): 190. DOI: 10.3390/data11080190.

Bishop CM (2006) *Pattern Recognition and Machine Learning*. New York: Springer.

Breiman L (2001) Random forests. *Machine Learning* 45(1): 5–32.

Chawla NV, Bowyer KW, Hall LO, et al. (2002) SMOTE: Synthetic minority over-sampling technique.
*Journal of Artificial Intelligence Research* 16: 321–357.

Chen T and Guestrin C (2016) XGBoost: A scalable tree boosting system. In: *Proceedings of the 22nd
ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp.785–794. DOI:
10.1145/2939672.2939785.

Davis J, Bransen L, Devos L, et al. (2024) Methodology and evaluation in sports analytics:
Challenges, approaches, and lessons learned. *Machine Learning* 113(9): 6977–7010. DOI:
10.1007/s10994-024-06585-0.

Decroos T, Bransen L, Van Haaren J, et al. (2019) Actions speak louder than goals: Valuing player
actions in soccer. In: *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge
Discovery and Data Mining*, pp.1851–1861. DOI: 10.1145/3292500.3330758.

Fotache M, Cojocariu I and Bertea A (2026) Machine learning for the prediction of football players'
market value in five European leagues. *Applied Sciences* 16(10): 5035. DOI: 10.3390/app16105035.

Friedman M (1937) The use of ranks to avoid the assumption of normality implicit in the analysis of
variance. *Journal of the American Statistical Association* 32(200): 675–701.

Holm S (1979) A simple sequentially rejective multiple test procedure. *Scandinavian Journal of
Statistics* 6(2): 65–70.

Jordan MI and Mitchell TM (2015) Machine learning: Trends, perspectives, and prospects. *Science*
349(6245): 255–260.

Klaiber M and Rössle M (2026) Quantifying football player value: A novel combined rating and ML
ensemble approach for predicting top players. *Journal of Big Data* 13(1): Article 29. DOI:
10.1186/s40537-026-01369-w.

Kranzinger S, Halmich C, Hofer D, et al. (2026) A scoping review of explainable artificial
intelligence in sports science. *Discover Artificial Intelligence* 6(1): Article 5. DOI:
10.1007/s44163-025-00709-8.

Li Y, Ayanso A, Yuan S, et al. (2026) When interpretable machine learning meets the beautiful game:
A predictive analytics approach to soccer player valuation in the transfer market. *Sport, Business
and Management: An International Journal* 16(2): 240–261. DOI: 10.1108/SBM-05-2025-0108.

Lundberg SM and Lee S-I (2017) A unified approach to interpreting model predictions. *Advances in
Neural Information Processing Systems* 30: 4765–4774.

Milošević P, Milošević D, Milenković I, et al. (2026) From rookie to contract extension: Modeling
NBA player career trajectories with machine learning. *Journal of Sports Analytics* 12(0): 1–21.
DOI: 10.1177/22150218261484000.

Moustakidis S, Plakias S, Kokkotis C, et al. (2023) Predicting football team performance with
explainable AI: Leveraging SHAP to identify key team-level performance metrics. *Future Internet*
15(5): 174. DOI: 10.3390/fi15050174.

Nemenyi P (1963) *Distribution-free multiple comparisons*. PhD thesis, Princeton University, USA.

Pappalardo L, Cintia P, Ferragina P, et al. (2019) PlayeRank: Data-driven performance evaluation and
player ranking in soccer via a machine learning approach. *ACM Transactions on Intelligent Systems
and Technology* 10(5): Article 59, 1–27. DOI: 10.1145/3343172.

Phatak AA, Mehta S, Wieland F-G, et al. (2022) Context is key: Normalization as a novel approach to
sport specific preprocessing of KPI's for match analysis in soccer. *Scientific Reports* 12(1):
Article 1117. DOI: 10.1038/s41598-022-05089-y.

Rumelhart DE, Hinton GE and Williams RJ (1986) Learning representations by back-propagating errors.
*Nature* 323(6088): 533–536.

Shaikh MA (2026) Year-to-year metric stability in elite football: A positional analysis across the
big five European leagues. *SportRxiv*, version 1 [preprint]. DOI: 10.51224/SportRxiv.954.

van Arem K, Goes-Smit F and Söhl J (2025) Forecasting the future development in quality and value of
professional football players. *Applied Sciences* 15(16): 8916. DOI: 10.3390/app15168916.
