---

## Acknowledgements

The authors gratefully acknowledge the support of ⟨DEPARTMENT / FACULTY / INSTITUTION⟩, and the
guidance of ⟨SUPERVISOR⟩ throughout the design and execution of this study. We also thank the
Editor and the anonymous reviewers for their comments and suggestions.

This research reuses publicly available data. We acknowledge the maintainers of the public
player–league–season performance repository derived from Wyscout data, the maintainer of the
public Transfermarkt-derived market-value and transfer dataset, and the volunteer editors whose
public award and honours records made the construction of the career-outcome classes possible.

## ORCID iDs

⟨AUTHOR 1⟩ https://orcid.org/0000-0000-0000-0000
⟨AUTHOR 2⟩ https://orcid.org/0000-0000-0000-0000
⟨AUTHOR 3⟩ https://orcid.org/0000-0000-0000-0000

*(Remove this section if no author holds an ORCID iD.)*

## Ethical approval and informed consent statements

This study did not involve human participants, interventions, or the collection of any new
personal data. It uses only publicly available records of professional football players'
competitive performance, publicly reported market valuations and transfer histories, and
publicly announced awards and honours, all relating to individuals acting in their public
professional capacity. Ethical approval and informed consent were therefore not required.

No attempt was made to infer, record or model health information, and the injury variable used
in this study is restricted to the number of publicly reported days of unavailability. Player
names appear in this article only where they are already matters of public record — published
award results and benchmark coverage — and the misclassification examples are drawn from the
same public record. No prediction reported here was produced for, communicated to, or used in
any decision concerning an individual player, club or employer.

## Author contributions

Conceptualization — ⟨A1⟩; Methodology — ⟨A1⟩ and ⟨A2⟩; Study protocol and pre-registration of
the analysis plan — ⟨A1⟩; Data collection and curation — ⟨A1⟩; Construction of the study
population, the research-season clock and the career-outcome classes — ⟨A1⟩; Feature
engineering — ⟨A1⟩; Software and execution of the original-representation experiment — ⟨A1⟩;
Software and execution of the context-adjusted-representation experiment — ⟨A2⟩; Joint paired
comparison and the representation hypothesis — ⟨A1⟩; Validation and verification gates — ⟨A1⟩
and ⟨A2⟩; Writing, original draft — ⟨A1⟩ and ⟨A2⟩; Writing, review and editing — all authors;
Supervision — ⟨SUPERVISOR⟩. All authors have read and agreed to the submitted version of the
manuscript.

The two data representations were executed independently, by two authors, on two separate
computing environments, against a single pre-registered protocol and a single shared set of
frozen inputs; neither author had access to the other's results before both arms were sealed.

## Funding

⟨Either:⟩ This research received no specific grant from any funding agency in the public,
commercial or not-for-profit sectors. ⟨Or:⟩ This study was supported by ⟨FUNDER⟩ (grant number
⟨NUMBER⟩).

## Declaration of conflicting interests

The authors declare no potential conflicts of interest with respect to the research, authorship
or publication of this article. No club, agency, data vendor or other commercial party
commissioned, funded, reviewed or influenced this work.

## Data availability statement

The study is built from three public sources and one set of derived artefacts.

**Primary performance data.** Player–league–season records derived from Wyscout and distributed
as public CSV files at ⟨REPOSITORY URL⟩. The 2015/16–2025/26 subset used here comprises 2,044
league–season files, from which 533,198 qualifying senior player–league–season rows covering
150,238 players across 217 senior leagues were retained before the eight-competition universe
was applied.

**Market values and transfers.** The public Transfermarkt-derived dataset maintained by
*dcaribou* and distributed through Kaggle at ⟨DATASET URL⟩, from which market valuations and
permanent fee-paying transfer histories were taken.

**Awards, honours and final league standings.** Publicly reported individual awards, team
selections and honours, compiled from public and secondary sources including Wikipedia and
cross-checked against the awarding bodies' published results. Final domestic league standings
for the five major leagues were reconstructed from match results for 1,072 club–seasons and
validated against published final tables, with complete club-name reconciliation.

**Derived artefacts.** The constructed datasets, the frozen result sets of both experiments, the
joint comparison tables, the complete parameter grids and selected configurations, the
cross-validation plan, the split manifest, and the appendix tables of this article are available
from the corresponding author on reasonable request, and are being prepared for deposit at
⟨ARCHIVE / DOI⟩. Each result set is content-addressed: the original representation is frozen at
root digest `01075d51…60b4a5` (249 artefacts), the context-adjusted representation at
`5b236cb6…071e10f` (168 artefacts) and the joint comparison at `1a88227d…62d19d41`
(97 artefacts).

Redistribution of the raw third-party source data is governed by the terms of the respective
providers and is not undertaken here.

## Notes

1. Player–league–season performance repository: ⟨REPOSITORY URL⟩.
2. Transfermarkt-derived market value and transfer dataset: ⟨DATASET URL⟩.
3. Throughout this article, *Europe's five major leagues* denotes the Premier League, La Liga,
   Serie A, the Bundesliga and Ligue 1; the *eight-competition universe* adds the Eredivisie, the
   Portuguese Primeira Liga and the EFL Championship.
4. Research Season 1 is a player's first *observed qualifying* season inside the
   eight-competition universe. It is not necessarily the player's professional debut, nor
   necessarily their first appearance in one of the eight competitions, because the data begin
   with the 2015/16 season.
5. The two reference groups of 81 Superstars and 294 Elites are external benchmark lists
   compiled on the all-senior-career chronology. They were used only as a coverage yardstick for
   the choice of input competitions, never to construct the study population and never as
   model targets. The study's own outcome classes contain 74 Superstars and 374 Elites.
6. The reference study's public implementation, `github.com/DejanMilosevic/nba-player-career-ml`,
   was consulted only where the published paper is silent on an implementation detail.
7. All differences between the two data representations are defined as context-adjusted minus
   original, so that a positive value favours the context-adjusted representation.

## References

Abadi M, Barham P, Chen J, et al. (2016) TensorFlow: A system for large-scale machine learning.
In: *Proceedings of the 12th USENIX Symposium on Operating Systems Design and Implementation
(OSDI '16)*, pp.265–283.

Adadi A and Berrada M (2018) Peeking inside the black-box: A survey on explainable artificial
intelligence (XAI). *IEEE Access* 6: 52138–52160.

Barron D, Ball G, Robins M, et al. (2018) Artificial neural networks and player recruitment in
professional soccer. *PLoS ONE* 13(10): e0205818.

Bauer E and Kohavi R (1999) An empirical comparison of voting classification algorithms:
Bagging, boosting, and variants. *Machine Learning* 36(1): 105–139.

Breiman L (1996) Bagging predictors. *Machine Learning* 24(2): 123–140.

Breiman L (2001) Random forests. *Machine Learning* 45(1): 5–32.

Chawla NV, Bowyer KW, Hall LO, et al. (2002) SMOTE: Synthetic minority over-sampling technique.
*Journal of Artificial Intelligence Research* 16: 321–357.

Chen T and Guestrin C (2016) XGBoost: A scalable tree boosting system. In: *Proceedings of the
22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp.785–794.
DOI: 10.1145/2939672.2939785.

Chollet F (2015) *Keras*. Available at: https://keras.io (accessed ⟨DATE⟩).

Davis J and Goadrich M (2006) The relationship between Precision-Recall and ROC curves. In:
*Proceedings of the 23rd International Conference on Machine Learning*, pp.233–240.

Decroos T, Bransen L, Van Haaren J, et al. (2019) Actions speak louder than goals: Valuing
player actions in soccer. In: *Proceedings of the 25th ACM SIGKDD International Conference on
Knowledge Discovery and Data Mining*, pp.1851–1861.

Demšar J (2006) Statistical comparisons of classifiers over multiple data sets. *Journal of
Machine Learning Research* 7: 1–30.

Dwivedi R, Dave D, Naik H, et al. (2023) Explainable AI (XAI): Core ideas, techniques, and
solutions. *ACM Computing Surveys* 55(9): 1–33.

Frank E and Hall M (2001) A simple approach to ordinal classification. In: *Machine Learning:
ECML 2001*. Lecture Notes in Computer Science, vol. 2167. Berlin: Springer, pp.145–156.

Friedman JH (2001) Greedy function approximation: A gradient boosting machine. *The Annals of
Statistics* 29(5): 1189–1232.

Friedman M (1937) The use of ranks to avoid the assumption of normality implicit in the analysis
of variance. *Journal of the American Statistical Association* 32(200): 675–701.

Goes FR, Meerhoff LA, Bueno MJO, et al. (2021) Unlocking the potential of big data to support
tactical performance analysis in professional soccer: A systematic review. *European Journal of
Sport Science* 21(4): 481–496.

Harris CR, Millman KJ, van der Walt SJ, et al. (2020) Array programming with NumPy. *Nature*
585: 357–362.

Holm S (1979) A simple sequentially rejective multiple test procedure. *Scandinavian Journal of
Statistics* 6(2): 65–70.

Jordan MI and Mitchell TM (2015) Machine learning: Trends, perspectives, and prospects.
*Science* 349(6245): 255–260.

Kingma DP and Ba J (2015) Adam: A method for stochastic optimization. In: *Proceedings of the
3rd International Conference on Learning Representations (ICLR)*.

Kotsiantis SB (2007) Supervised machine learning: A review of classification techniques.
*Emerging Artificial Intelligence Applications in Computer Engineering* 160(1): 3–24.

Lemaître G, Nogueira F and Aridas CK (2017) Imbalanced-learn: A Python toolbox to tackle the
curse of imbalanced datasets in machine learning. *Journal of Machine Learning Research*
18(17): 1–5.

Linardatos P, Papastefanopoulos V and Kotsiantis S (2020) Explainable AI: A review of machine
learning interpretability methods. *Entropy* 23(1): 18.

Lundberg SM and Lee S-I (2017) A unified approach to interpreting model predictions. *Advances
in Neural Information Processing Systems* 30: 4765–4774.

Lundberg SM, Erion G, Chen H, et al. (2020) From local explanations to global understanding
with explainable AI for trees. *Nature Machine Intelligence* 2(1): 56–67.

McHale IG and Holmes B (2023) Estimating transfer fees of professional footballers using
advanced performance metrics and machine learning. *European Journal of Operational Research*
306(1): 389–399.

McKinney W (2010) Data structures for statistical computing in Python. In: *Proceedings of the
9th Python in Science Conference*, pp.56–61.

Milošević P, Milošević D, Milenković I, et al. (2026) From rookie to contract extension:
Modeling NBA player career trajectories with machine learning. *Journal of Sports Analytics*
12(0): 1–21. DOI: 10.1177/22150218261484000.

Molnar C (2022) *Interpretable Machine Learning: A Guide for Making Black Box Models
Explainable*. 2nd edn.

Müller O, Simons A and Weinmann M (2017) Beyond crowd judgments: Data-driven estimation of
market value in association football. *European Journal of Operational Research* 263(2):
611–624.

Nemenyi P (1963) *Distribution-free multiple comparisons*. PhD thesis, Princeton University,
USA.

Niculescu-Mizil A and Caruana R (2005) Predicting good probabilities with supervised learning.
In: *Proceedings of the 22nd International Conference on Machine Learning*, pp.625–632.

Pappalardo L, Cintia P, Rossi A, et al. (2019) A public data set of spatio-temporal match events
in soccer competitions. *Scientific Data* 6: 236.

Pedregosa F, Varoquaux G, Gramfort A, et al. (2011) Scikit-learn: Machine learning in Python.
*Journal of Machine Learning Research* 12: 2825–2830.

Rein R and Memmert D (2016) Big data and tactical analysis in elite soccer: Future challenges
and opportunities for sports science. *SpringerPlus* 5: 1410.

Rumelhart DE, Hinton GE and Williams RJ (1986) Learning representations by back-propagating
errors. *Nature* 323(6088): 533–536.

Saito T and Rehmsmeier M (2015) The precision-recall plot is more informative than the ROC plot
when evaluating binary classifiers on imbalanced datasets. *PLoS ONE* 10(3): e0118432.

Sarmento H, Marcelino R, Anguera MT, et al. (2014) Match analysis in football: A systematic
review. *Journal of Sports Sciences* 32(20): 1831–1843.

Shapley LS (1953) A value for n-person games. In: Kuhn HW and Tucker AW (eds) *Contributions to
the Theory of Games, Volume II*. Princeton, NJ: Princeton University Press, pp.307–317.

Terpilowski MA (2019) scikit-posthocs: Pairwise multiple comparison tests in Python. *Journal of
Open Source Software* 4(36): 1169.

Virtanen P, Gommers R, Oliphant TE, et al. (2020) SciPy 1.0: Fundamental algorithms for
scientific computing in Python. *Nature Methods* 17: 261–272.

> **Note for the author.** Chapter 3 (the literature review) is not yet written. When it is, the
> references it introduces must be merged into the single alphabetical list above. The entries
> above cover only the works actually cited in Chapters 1, 2 and 4 to 7 and the methods and
> software actually used, so the list is complete with respect to the current manuscript body but
> is expected to grow. Four items need an explicit value before submission: the two data-source
> URLs, the Keras access date, and the archive or DOI for the derived artefacts.
