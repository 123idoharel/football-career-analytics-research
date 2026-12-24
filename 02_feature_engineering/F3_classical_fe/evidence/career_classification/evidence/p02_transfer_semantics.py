# -*- coding: utf-8 -*-
import os, numpy as np, pandas as pd
BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD  = os.path.join(BASE,'Combined Data_2026-09-01')
STG = os.path.join(BASE,'research','academic_research','full_research','feature_engineering','stage_01_data_construction')
OUT = os.path.join(BASE,'research','academic_research','full_research','feature_engineering','stage_02_classical','career_classification','evidence')
L=[]
def P(*a):
    s=' '.join(str(x) for x in a); L.append(s); print(s)

TM=['tm_prior_paid_sale','tm_prior_paid_transfer_count','tm_prior_max_fee_eur','tm_prior_max_fee_date',
    'tm_prior_last_paid_fee_eur','tm_prior_last_paid_date','tm_prior_move_count']
sp=pd.read_parquet(os.path.join(STG,'data','_core','s01_spells.parquet'),
                   columns=['pid','wy','season','comp','src_file','minutes'])
U8=['Premier League','La Liga','Serie A','Bundesliga','Ligue 1','Eredivisie','Primeira Liga','Championship']
sp=sp[sp.comp.isin(U8)].copy(); sp['wy']=sp.wy.astype(str)
fr=[]
for f in sorted(sp.src_file.unique()):
    d=pd.read_csv(os.path.join(CD,f),usecols=['Wyscout id']+TM,encoding='utf-8-sig')
    d['src_file']=f; fr.append(d)
raw=pd.concat(fr,ignore_index=True).rename(columns={'Wyscout id':'wy'})
raw['wy']=raw.wy.astype(str)
raw=raw.drop_duplicates(['src_file','wy'],keep='first')
m=sp.merge(raw,on=['src_file','wy'],how='left')
win=pd.read_csv(os.path.join(BASE,'_seasons_dates_mapping','map_season_windows.csv'),encoding='utf-8-sig')
m=m.merge(win[['file','transfer_history_cutoff']].rename(columns={'file':'src_file'}),on='src_file',how='left')
for c in ['tm_prior_paid_sale','tm_prior_paid_transfer_count','tm_prior_max_fee_eur',
          'tm_prior_last_paid_fee_eur','tm_prior_move_count']:
    m[c]=pd.to_numeric(m[c],errors='coerce')
m['cut']=pd.to_datetime(m.transfer_history_cutoff,errors='coerce')
m['lastd']=pd.to_datetime(m.tm_prior_last_paid_date,errors='coerce')
m['yrs_since_last_paid']=(m.cut-m.lastd).dt.days/365.25
cons=(m.groupby(['pid','season']).agg(
        paid_sale=('tm_prior_paid_sale','max'), paid_n=('tm_prior_paid_transfer_count','max'),
        max_fee=('tm_prior_max_fee_eur','max'), last_fee=('tm_prior_last_paid_fee_eur','max'),
        moves=('tm_prior_move_count','max'), yrs=('yrs_since_last_paid','min')).reset_index())

P('='*100); P('TRANSFER-RECORD SEMANTICS ON THE CLASSIFICATION POPULATION'); P('='*100)
for fam in ('classification_A','classification_B'):
    for st in ('single','multi'):
        ds=[]
        for pos in ('GK','DEF','MID','FWD'):
            d=pd.read_parquet(os.path.join(STG,'data',fam,'%s_%s.parquet'%(pos,st)),columns=['pid','slot_rs1'])
            d['position']=pos; ds.append(d)
        d=pd.concat(ds,ignore_index=True).dropna(subset=['slot_rs1'])
        d['season']=d.slot_rs1.astype('int64')
        j=d.merge(cons,on=['pid','season'],how='left')
        n=len(j)
        no_rec  = (j.moves==0)
        free    = (j.moves>0)&(j.paid_n==0)
        paid    = (j.paid_n>0)
        P('\n%s %s  (slot 1, n=%d)'%(fam,st,n))
        P('   no documented movement at all   (moves==0)          : %5d  %.4f'%(no_rec.sum(),no_rec.mean()))
        P('   moved, but never for a documented fee (free/undisc.): %5d  %.4f'%(free.sum(),free.mean()))
        P('   at least one documented paid transfer               : %5d  %.4f'%(paid.sum(),paid.mean()))
        P('   unjoined (should be 0)                              : %5d'%int(j.moves.isna().sum()))
        P('   moves: median %.0f  p90 %.0f  max %.0f'%(j.moves.median(),j.moves.quantile(.9),j.moves.max()))
        if paid.any():
            P('   years since last paid transfer (where any): median %.2f  p90 %.2f  max %.2f'
              %(j.loc[paid,'yrs'].median(),j.loc[paid,'yrs'].quantile(.9),j.loc[paid,'yrs'].max()))
            neg=int((j.loc[paid,'yrs']<0).sum())
            P('   NEGATIVE years-since (a fee dated after its own cutoff): %d  <-- must be 0'%neg)

P('\n'+'='*100); P('THE SINGLE-SEASON HISTORY QUESTION'); P('='*100)
P('For a single-season observation the professional block holds ONE qualifying season,')
P('but the transfer record is cumulative career-to-date at that season start + 62 days.')
for fam in ('classification_A','classification_B'):
    ds=[]
    for pos in ('GK','DEF','MID','FWD'):
        d=pd.read_parquet(os.path.join(STG,'data',fam,'%s_single.parquet'%pos),columns=['pid','slot_rs1','age'])
        ds.append(d)
    d=pd.concat(ds,ignore_index=True); d['season']=d.slot_rs1.astype('int64')
    j=d.merge(cons,on=['pid','season'],how='left')
    P('\n%s single: n=%d  median age %.0f'%(fam,len(j),j.age.median()))
    P('   share with >=1 prior documented club move : %.4f'%float((j.moves>0).mean()))
    P('   share with >=1 prior documented PAID move : %.4f'%float((j.paid_n>0).mean()))
    P('   distribution of prior moves: %s'%j.moves.value_counts().sort_index().head(10).to_dict())
open(os.path.join(OUT,'TRANSFER_SEMANTICS.txt'),'w',encoding='utf-8').write('\n'.join(L)+'\n')
