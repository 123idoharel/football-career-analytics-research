import pandas as pd, numpy as np
STG = 'research/academic_research/full_research/feature_engineering/stage_01_data_construction'
V = pd.read_parquet(STG + '/data/_core/s03_valuations.parquet')
print('s03_valuations: rows %s' % format(len(V), ',d'))
print('cols:', list(V.columns))
P = pd.read_parquet(STG + '/data/_core/s02_player_seasons.parquet',
                    columns=['pid', 'season', 'mv_end_eur', 'mv_start_eur'])
d = pd.read_parquet(STG + '/data/market_value/MID_single.parquet',
                    columns=['split', 'pid', 'season', 'mv_anchor_eur', 'mv_end_eur'])
d = d[d.split == 'development']
diff = d[(d.mv_anchor_eur != d.mv_end_eur) & d.mv_end_eur.notna()].copy()
m = diff.merge(V[['pid', 'season', 'mv_end_eur']].rename(columns={'mv_end_eur': 'v_end'}),
               on=['pid', 'season'], how='left')
m = m.merge(P.rename(columns={'mv_end_eur': 'p_end'}).drop(columns=['mv_start_eur']),
            on=['pid', 'season'], how='left')
print()
print('genuinely-different MID rows: %d' % len(m))
print('  mv_anchor_eur == s03_valuations value :', float((m.mv_anchor_eur == m.v_end).mean()))
print('  dataset mv_end_eur == s02 panel value :', float((m.mv_end_eur == m.p_end).mean()))
print(m[['mv_anchor_eur', 'mv_end_eur', 'v_end', 'p_end']].head(10).to_string(index=False))
print()
print('=== does s03_valuations cover the multi slot seasons? ===')
mm = pd.read_parquet(STG + '/data/market_value/MID_multi.parquet',
                     columns=['split', 'pid', 'depth'] + ['slot_s%d' % k for k in range(1, 6)])
mm = mm[mm.split == 'development']
vk = set(zip(V.pid, V.season))
for k in range(1, 6):
    occ = mm[(mm['slot_s%d' % k].notna()) & (mm.depth >= k)]
    if not len(occ):
        continue
    hit = np.mean([(p, s) in vk for p, s in zip(occ.pid, occ['slot_s%d' % k].astype(int))])
    print('  slot %d: occupied %6d | present in s03_valuations: %.4f' % (k, len(occ), hit))
