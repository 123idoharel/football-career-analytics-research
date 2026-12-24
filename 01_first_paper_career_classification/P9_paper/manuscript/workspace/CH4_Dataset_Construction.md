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
