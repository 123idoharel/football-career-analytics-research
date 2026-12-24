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
