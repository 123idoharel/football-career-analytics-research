import pandas as pd, numpy as np
STG = 'research/academic_research/full_research/feature_engineering/stage_01_data_construction'
V = pd.read_parquet(STG + '/data/_core/s03_valuations.parquet',
                    columns=['pid', 'season', 'mv_start_eur'])
Vi = V.set_index(['pid', 'season'])
print('=== season-START: union coverage of s03 and the panel, per slot (MID) ===')
cols = (['split', 'pid', 'depth'] + ['slot_s%d' % k for k in range(1, 6)]
        + ['mv_start_eur_s%d' % k for k in range(1, 6)])
mm = pd.read_parquet(STG + '/data/market_value/MID_multi.parquet', columns=cols)
mm = mm[mm.split == 'development']
print('%-6s %9s %10s %10s %10s %12s' % ('slot', 'occupied', 's03', 'panel', 'UNION', 'agree(both)'))
for k in range(1, 6):
    occ = mm[(mm['slot_s%d' % k].notna()) & (mm.depth >= k)]
    if not len(occ):
        continue
    idx = pd.MultiIndex.from_arrays([occ.pid, occ['slot_s%d' % k].astype('int16')])
    s3 = Vi.reindex(idx).mv_start_eur.values
    pn = occ['mv_start_eur_s%d' % k].values
    a, b = ~pd.isna(s3), ~pd.isna(pn)
    both = a & b
    print('%-6d %9d %10.4f %10.4f %10.4f %12.4f'
          % (k, len(occ), a.mean(), b.mean(), (a | b).mean(),
             (s3[both] == pn[both]).mean() if both.sum() else float('nan')))
print()
print('=== injuries SPANNING the transfer cutoff (start before, end after) ===')
INJ = pd.read_csv('Values_Transfers_Injuries/injuries.csv', encoding='utf-8-sig', low_memory=False)
INJ['frm'] = pd.to_datetime(INJ['from'], format='%d/%m/%Y', errors='coerce')
INJ['unt'] = pd.to_datetime(INJ['until'], format='%d/%m/%Y', errors='coerce')
INJ = INJ[INJ.frm.notna()]
I = pd.concat([
    INJ.assign(pid='TM' + INJ.transfermarkt_id.astype('Int64').astype(str))[['pid', 'frm', 'unt']],
    INJ.assign(pid='WY' + INJ.wyscout_id.astype('Int64').astype(str))[['pid', 'frm', 'unt']],
]).dropna(subset=['pid'])
for pos in ['GK', 'DEF', 'MID', 'FWD']:
    d = pd.read_parquet(STG + '/data/destination_performance/%s_single.parquet' % pos,
                        columns=['split', 'pid', 'season_start_s', 'season_end_s',
                                 'transfer_cutoff'])
    d = d[d.split == 'development'].copy()
    for c in ['season_start_s', 'season_end_s', 'transfer_cutoff']:
        d[c] = pd.to_datetime(d[c])
    m = d.reset_index().merge(I, on='pid', how='inner')
    m = m[(m.frm >= m.season_start_s) & (m.frm <= m.season_end_s)]
    span = (m.frm <= m.transfer_cutoff) & (m.unt > m.transfer_cutoff)
    after = m.frm > m.transfer_cutoff
    rs = m.assign(x=span).groupby('index').x.max()
    ra = m.assign(x=after).groupby('index').x.max()
    print('  %-4s dev %5d | in-season injuries %6d | SPANNING the cutoff %4d -> rows %4d (%.4f)'
          ' | starting AFTER %4d -> rows %4d (%.4f)'
          % (pos, len(d), len(m), int(span.sum()), int(rs.sum()), rs.sum() / len(d),
             int(after.sum()), int(ra.sum()), ra.sum() / len(d)))
