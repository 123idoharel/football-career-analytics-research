# Step 4.7 — supplementary results (E17, post-hoc)

Frozen indices — classical `68bd05f42e02ee12…` (output `bf2f1363922b…`), LLM `24985fd1c654e52d…` (baseline, `claude-haiku-5-5`). Hashes re-verified at run time.

Headline results with and without goalkeepers, tier reliance by configuration, recognition, goalkeeper scores by league and reference-rating descriptives. `agreement` = Spearman between indices [95% CI, 10,000 player-clustered resamples]; suffix `_w` = weighted core, `_unw` = unweighted full sample.

```json
{
 "all": {
  "n_all": 5633,
  "n_core": 4500,
  "agreement_all": [
   0.4733889357559952,
   0.4506344175427495,
   0.4954014341893634
  ],
  "agreement_core": [
   0.4712065697475954,
   0.44752291302866865,
   0.4943051169259705
  ],
  "mean_w_classical": 47.59975466373565,
  "sd_w_classical": 12.415778293685605,
  "mean_unw_classical": 50.229908508078104,
  "sd_unw_classical": 13.594358245821816,
  "eta2_tier_w_classical": 0.17865176732113863,
  "within_cell_rho_classical": 0.5965618403011874,
  "mv_rho_classical": 0.557973277506277,
  "mean_w_llm": 40.07991971103263,
  "sd_w_llm": 5.2525278108811735,
  "mean_unw_llm": 41.325789847355345,
  "sd_unw_llm": 6.184134748488509,
  "eta2_tier_w_llm": 0.22720902742320048,
  "within_cell_rho_llm": 0.42292592659037154,
  "mv_rho_llm": 0.41265006565939294
 },
 "without_GK": {
  "n_all": 4460,
  "n_core": 3600,
  "agreement_all": [
   0.5288709031236595,
   0.504339828197592,
   0.5523189465470629
  ],
  "agreement_core": [
   0.5321536593631355,
   0.5080724181845707,
   0.5555281798993281
  ],
  "mean_w_classical": 47.872014669584864,
  "sd_w_classical": 12.151528337672568,
  "mean_unw_classical": 50.917343862399356,
  "sd_unw_classical": 12.838092550341692,
  "eta2_tier_w_classical": 0.1963456446016929,
  "within_cell_rho_classical": 0.6333596963220918,
  "mv_rho_classical": 0.6006762957255791,
  "mean_w_llm": 39.899875769018784,
  "sd_w_llm": 5.122454805753203,
  "mean_unw_llm": 40.626569506726455,
  "sd_unw_llm": 5.73740029712256,
  "eta2_tier_w_llm": 0.2312242663783984,
  "within_cell_rho_llm": 0.3995474711524662,
  "mv_rho_llm": 0.43664837577293053
 },
 "GK_only": {
  "n_all": 1173,
  "n_core": 900,
  "agreement_all": [
   0.49564831085403177,
   0.44700763477151506,
   0.5414669084890602
  ],
  "agreement_core": [
   0.48207266392161563,
   0.4290104724076824,
   0.5326451388527148
  ],
  "mean_w_classical": 44.42618719990047,
  "sd_w_classical": 14.79487018783796,
  "mean_unw_classical": 47.61613043452924,
  "sd_unw_classical": 15.886541322355788,
  "eta2_tier_w_classical": 0.07073724516108618,
  "within_cell_rho_classical": 0.4494521892309503,
  "mv_rho_classical": 0.4142071267262514,
  "mean_w_llm": 42.17858122634986,
  "sd_w_llm": 6.207831249341104,
  "mean_unw_llm": 43.98211243611584,
  "sd_unw_llm": 7.042746376430626,
  "eta2_tier_w_llm": 0.2528171824639351,
  "within_cell_rho_llm": 0.5163877962187975,
  "mv_rho_llm": 0.47730052674995593
 },
 "eta2_tier_by_configuration": {
  "baseline": 0.27608473695222385,
  "E1": 0.3384887387551633,
  "E1_version1": 0.3197379488458813,
  "E2": 0.1543246283618776,
  "classical_same_rows": 0.24455934568904714
 },
 "recognition": {
  "believes": 0.027156549520766772,
  "believes_n": 153,
  "believes_t1": 0.1729957805907173,
  "correct": 0.003727369542066028,
  "correct_n": 21,
  "correct_t1": 0.02250351617440225,
  "resid_believed": 2.3999698590044694,
  "resid_correct": 5.104265380286047,
  "rho_with_without_believed": [
   0.4733889357559953,
   0.46352808703205695
  ]
 },
 "gk_population": {
  "eta2_competition": 0.12930099012093885,
  "eta2_tier": 0.10103695349765936,
  "uzbek": 39.56091396757759,
  "min_league": [
   "K4 League",
   34.656326831773455
  ],
  "max_league": [
   "Bundesliga",
   58.11005141235144
  ],
  "tier_means": [
   55.8,
   51.4,
   53.8,
   50.3,
   43.4,
   44.2,
   42.1,
   39.7
  ],
  "n_ge90": 27
 },
 "reference_ratings": {
  "n": 96,
  "r2_tier": 0.7368146486514685,
  "r2_slot": 0.049466260629140724,
  "r2_tier_slot": 0.7862809092806093
 },
 "llm_shape": {
  "top_single_pass_values": {
   "38.0": 0.248,
   "40.0": 0.195,
   "42.0": 0.111,
   "33.0": 0.101,
   "50.0": 0.092,
   "48.0": 0.037
  },
  "share_35_50": 0.798,
  "iqr_unw": [
   38.0,
   44.0
  ],
  "hist_by_tier": {
   "1": [
    0,
    1,
    1,
    3,
    30,
    36,
    166,
    55,
    43,
    32,
    90,
    43,
    33,
    17,
    10,
    1,
    2,
    0
   ],
   "2": [
    0,
    0,
    0,
    4,
    25,
    32,
    149,
    100,
    39,
    53,
    115,
    29,
    13,
    3,
    1,
    0,
    0,
    0
   ],
   "3": [
    0,
    0,
    0,
    1,
    25,
    50,
    186,
    92,
    59,
    59,
    76,
    11,
    3,
    1,
    0,
    0,
    0,
    0
   ],
   "4": [
    0,
    1,
    0,
    6,
    32,
    39,
    188,
    109,
    59,
    58,
    66,
    2,
    0,
    1,
    1,
    0,
    0,
    0
   ],
   "5": [
    0,
    0,
    0,
    5,
    41,
    49,
    229,
    124,
    54,
    33,
    24,
    2,
    1,
    0,
    0,
    0,
    0,
    0
   ],
   "6": [
    0,
    1,
    1,
    7,
    45,
    68,
    238,
    109,
    45,
    28,
    18,
    1,
    1,
    0,
    0,
    0,
    0,
    0
   ],
   "7": [
    0,
    0,
    3,
    15,
    81,
    54,
    274,
    77,
    26,
    13,
    16,
    3,
    0,
    0,
    0,
    0,
    0,
    0
   ],
   "8": [
    7,
    5,
    14,
    55,
    164,
    102,
    183,
    19,
    7,
    6,
    0,
    1,
    0,
    0,
    0,
    0,
    0,
    0
   ]
  }
 },
 "award_columns": [
  "award",
  "edition",
  "rank",
  "player",
  "wyscout_id",
  "season",
  "pid",
  "position_group",
  "tier",
  "classical_score",
  "pct_pos_season",
  "pct_t1_regulars",
  "in_eval",
  "eval_llm",
  "eval_pct_llm",
  "eval_classical",
  "eval_pct_classical",
  "llm_recognised"
 ]
}
```