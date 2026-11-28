"""Build the analysis panel from raw Card Ladder Pro sales (cardladder_raw_sales.csv).
Filter rule, fixed before looking at outcomes:
  keep a sale if the listing title (1) names PSA 10, (2) names the card's set year,
  (3) carries no other card number, and (4) names no parallel, autograph, serial number,
  other grader, lower grade or lot. 'Silver' parallels are kept separately as tier='Silver'.
"""
import os, re, pandas as pd
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
CARDS={ # pull -> (case, set year, card number)
 'kawhi2019':('kawhi2019','2012','209'),'lebron2020':('lebron2020','2012','1'),'giannis2021':('giannis2021','2013','290'),
 'curry2022':('curry2022','2012','72'),'jokic2023':('jokic2023','2015','335'),'brown2024':('brown2024','2016','44'),
 'sga2025':('sga2025','2018','184'),'tatum2024':('tatum2024','2017','16'),'butler2020':('butler2020','2012','205'),
 'booker2021':('booker2021','2015','308'),'tatum2022':('tatum2022','2017','16'),'butler2023':('butler2023','2012','205'),
 'hali2025':('hali2025','2020','262'),
 **{f'lukaC{y}':(f'ctrl_luka_{y}','2018','280') for y in (2019,2020,2021,2022,2023,2025)},
 **{f'zionC{y}':(f'ctrl_zion_{y}','2019','248') for y in (2020,2021,2022,2023,2024,2025)},'curry2019':('curry2019','2012','72'),'luka2024':('luka2024','2018','280'),'luka2024a':('luka2024','2018','280'),'luka2024b':('luka2024','2018','280')}
PSA10=re.compile(r'psa\s*-?\s*10|psa10|gem\s*mint\s*10',re.I)
OTHER=re.compile(r'bgs|sgc|cgc|beckett|\blot\b|reprint|custom|psa\s*-?\s*(9|8|7)\b',re.I)
PAR=re.compile(r'silver|hyper|starburst|mojo|\bred\b|blue|green|gold|orange|purple|pink|neon|disco|snakeskin|tiger|camo|\bice\b|fast\s*break|flash|white|black|zebra|wave|shimmer|cracked|laser|choice|sparkle|premier|/\s?\d{1,4}\b|auto|patch|jersey|logoman|1/1|die[- ]?cut|refractor|\bsp\b|\bssp\b|rated|emergent|checkerboard|elephant|velocity|sensational|lazer|holo|dragon|scope|power\s*plan|no\s*huddle|pulsar|cosmic|color\s*blast|kaboom|stained|marble|nebula|pandora|splash|fotl|case\s*hit',re.I)
SILVER_BAD=re.compile(r'\bred\b|blue|green|gold|orange|purple|pink|mojo|hyper|disco|\bice\b|wave|shimmer|snakeskin|tiger|camo|/\s?\d{2,4}\b|auto',re.I)
def num_ok(t,n):
    m=re.search(r'#\s*(\d+)',t); return (m is None) or m.group(1)==n
def tier(t,y,n):
    if not PSA10.search(t) or OTHER.search(t) or y not in t or not num_ok(t,n): return None
    if not PAR.search(t): return 'Base'
    if re.search('silver',t,re.I) and not SILVER_BAD.search(t): return 'Silver'
    return None
raw=pd.read_csv(os.path.join(ROOT,'data','panel','cardladder_raw_sales.csv'))
raw['case']=raw.pull.map(lambda p:CARDS[p][0])
raw['tier']=[tier(str(t),CARDS[p][1],CARDS[p][2]) for t,p in zip(raw.listing_title,raw.pull)]
p=raw.dropna(subset=['tier']).drop_duplicates(subset=['case','date','price_usd','seller','listing_title'])
p['platform']=p.seller.str.extract(r'^(EBAY|FANATICS|GOLDIN|PWCC|HERITAGE|ALT)',flags=re.I)[0].str.upper().fillna('OTHER')
p[['case','tier','date','price_usd','platform','sale_type','seller','listing_title']].sort_values(['case','date']).to_csv(os.path.join(ROOT,'data','panel','panel_sales.csv'),index=False)
print(p.groupby(['case','tier']).size().unstack())
