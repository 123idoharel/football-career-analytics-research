import os, pandas as pd, numpy as np
BASE=(r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
      r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD=os.path.join(BASE,'Combined Data_2026-09-01')
STG=os.path.join(BASE,'research','academic_research','full_research','feature_engineering','stage_01_data_construction')
INJ=['inj_count','inj_days_out','inj_games_missed','inj_max_days']
sp=pd.read_parquet(os.path.join(STG,'data','_core','s01_spells.parquet'),
                   columns=['pid','wy','season','comp','src_file'])
U8=['Premier League','La Liga','Serie A','Bundesliga','Ligue 1','Eredivisie','Primeira Liga','Championship']
sp=sp[sp.comp.isin(U8)].copy(); sp['wy']=sp.wy.astype(str)
fr=[]
for f in sorted(sp.src_file.unique()):
    d=pd.read_csv(os.path.join(CD,f),usecols=['Wyscout id']+INJ,encoding='utf-8-sig')
    d['src_file']=f; fr.append(d)
raw=pd.concat(fr,ignore_index=True).rename(columns={'Wyscout id':'wy'})
raw['wy']=raw.wy.astype(str); raw=raw.drop_duplicates(['src_file','wy'],keep='first')
m=sp.merge(raw,on=['src_file','wy'],how='left')
for c in INJ: m[c]=pd.to_numeric(m[c],errors='coerce')
print('join: %d/%d'%(m.inj_days_out.notna().sum(),len(m)))
cons=m.groupby(['pid','season'])[INJ].sum().reset_index()
print('\ninjury on the classification cells (slot 1):')
for fam in ('classification_A','classification_B'):
    for st in ('single','multi'):
        ds=[pd.read_parquet(os.path.join(STG,'data',fam,'%s_%s.parquet'%(p,st)),columns=['pid','slot_rs1'])
            for p in ('GK','DEF','MID','FWD')]
        d=pd.concat(ds,ignore_index=True).dropna(subset=['slot_rs1'])
        d['season']=d.slot_rs1.astype('int64')
        j=d.merge(cons,on=['pid','season'],how='left')
        print('  %-18s %-6s n=%-5d joined %.4f | days_out>0 %.3f | median days (where>0) %.0f | p90 %.0f'
              %(fam,st,len(j),j.inj_days_out.notna().mean(),(j.inj_days_out>0).mean(),
                j.loc[j.inj_days_out>0,'inj_days_out'].median(),j.loc[j.inj_days_out>0,'inj_days_out'].quantile(.9)))
