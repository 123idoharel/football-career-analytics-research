import pandas as pd, numpy as np
STG = 'research/academic_research/full_research/feature_engineering/stage_01_data_construction'
V = pd.read_parquet(STG + '/data/_core/s03_valuations.parquet',
                    columns=['pid', 'season', 'mv_end_eur', 'mv_start_eur'])
Vi = V.set_index(['pid', 'season'])
print('=== per-slot coverage: s03_valuations (authoritative) vs the panel path now in the files ===')
print('%-4s %-6s %8s | %-22s %-22s | %-22s %-22s'
      % ('pos', 'slot', 'occupied', 's03 end non-null', 'panel end non-null',
         's03 start non-null', 'panel start non-null'))
for pos in ['GK', 'MID']:
    cols = (['split', 'pid', 'depth'] + ['slot_s%d' % k for k in range(1, 6)]
            + ['mv_end_eur_s%d' % k for k in range(1, 6)]
            + ['mv_start_eur_s%d' % k for k in range(1, 6)])
    mm = pd.read_parquet(STG + '/data/market_value/%s_multi.parquet' % pos, columns=cols)
    mm = mm[mm.split == 'development']
    for k in range(1, 6):
        occ = mm[(mm['slot_s%d' % k].notna()) & (mm.depth >= k)]
        if not len(occ):
            continue
        idx = pd.MultiIndex.from_arrays([occ.pid, occ['slot_s%d' % k].astype('int16')])
        sub = Vi.reindex(idx)
        print('%-4s %-6d %8d | %-22.4f %-22.4f | %-22.4f %-22.4f'
              % (pos, k, len(occ),
                 sub.mv_end_eur.notna().mean(), occ['mv_end_eur_s%d' % k].notna().mean(),
                 sub.mv_start_eur.notna().mean(), occ['mv_start_eur_s%d' % k].notna().mean()))
print()
print('=== where BOTH are present, do they agree? (MID, all slots pooled) ===')
cols = (['split', 'pid', 'depth'] + ['slot_s%d' % k for k in range(1, 6)]
        + ['mv_end_eur_s%d' % k for k in range(1, 6)])
mm = pd.read_parquet(STG + '/data/market_value/MID_multi.parquet', columns=cols)
mm = mm[mm.split == 'development']
agree = tot = 0
for k in range(1, 6):
    occ = mm[(mm['slot_s%d' % k].notna()) & (mm.depth >= k)]
    if not len(occ):
        continue
    idx = pd.MultiIndex.from_arrays([occ.pid, occ['slot_s%d' % k].astype('int16')])
    s3 = Vi.reindex(idx).mv_end_eur.values
    pn = occ['mv_end_eur_s%d' % k].values
    both = ~pd.isna(s3) & ~pd.isna(pn)
    agree += int((s3[both] == pn[both]).sum())
    tot += int(both.sum())
print('  agree on %s of %s slot-observations (%.4f)' % (format(agree, ',d'), format(tot, ',d'),
                                                        agree / tot))
