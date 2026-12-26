"""Check the data, the cross-reference lists and the two final PDFs. Exit code 1 on any failure."""
import sys,re,json,collections,csv
import pypdf,pypdfium2
from model import *
REF=ROOT/'Data'/'reference'; fails=[]
def check(name,ok):
    print(('PASS ' if ok else 'FAIL ')+name)
    if not ok: fails.append(name)
def ref(n): return (REF/n).read_text(encoding='utf-8')
# --- dataset
check('48 teams, 104 matches, 308 goals', (len(T),len(M),TOTG)==(48,104,308))
check('stage goal totals add to 308', sum(SG.values())==308)
check('scoring-time bands add to 308', sum(mins.values())==308)
check('goals-per-match distribution covers 104 matches', sum(DIST.values())==104 and sum(k*v for k,v in DIST.items())==308)
check('goals for equal goals against', sum(S[t]['GF'] for t in T)==sum(S[t]['GA'] for t in T)==308)
check('no duplicate matches', len({(m['date'],m['team1'],m['team2']) for m in M})==104)
conf=collections.Counter(t['confed'] for t in T.values()); cq=collections.Counter(T[t]['confed'] for t in QUAL)
check('confederations 48 teams, 32 in Round of 32', dict(conf)=={'UEFA':16,'CAF':10,'AFC':9,'CONCACAF':6,'CONMEBOL':6,'OFC':1} and {k:cq[k] for k in conf}=={'UEFA':13,'CAF':9,'AFC':2,'CONCACAF':3,'CONMEBOL':5,'OFC':0})
check('1,039 players appeared, 3,288 appearances', USED==1039 and sum(apps.values())==3288)
check('goal events match every score', all(len(m.get('goals%d'%(i+1),[]))==final(m)[i] for m in B for i in (0,1)))
# --- independent published lists (transcribed by hand)
bad=0
for o,row in zip(ORD,ref('wikipedia_group_records.txt').split('|')):
    for t,c in zip(o,row.split(',')):
        wdl,g=c.split(); r=G[t]; bad+=(f"{r['W']}{r['D']}{r['L']}",f"{r['GF']}{r['GA']}")!=(wdl,g)
check('group records for 48 teams match Wikipedia', bad==0)
bad=0
for e in ref('wikipedia_team_totals.txt').split(';'):
    t,wdl,f,a=e.rsplit(' ',3); r=S[t.strip()]; bad+=(f"{r['W']}{r['D']}{r['L']}",r['GF'],r['GA'])!=(wdl,int(f),int(a))
check('tournament totals for 48 teams match Wikipedia', bad==0)
ko=[m for m in M if m['st']!='Group']; n=0
for e in ref('worldcupranking_knockout.txt').split(';'):
    p=e.split(','); m=next(m for m in ko if {m['team1'],m['team2']}=={p[0],p[1]}); i=0 if m['team1']==p[0] else 1
    f=final(m); ok=f'{f[i]}{f[1-i]}'==p[2]
    if len(p)>3: q=m['score']['p']; ok&=f'{q[i]}{q[1-i]}'==p[3]
    n+=ok
check('32 knockout results match World Cup Ranking', n==32)
rows=[r.split() for r in ref('footgoal_results.txt').strip().split(';')]; used=set(); bad=0
for r in rows:
    h=[(i,m) for i,m in enumerate(M) if {T[m['team1']]['fifa_code'],T[m['team2']]['fifa_code']}=={r[2],r[3]} and m['date']==f'2026-{r[1][:2]}-{r[1][2:]}']
    if len(h)!=1: bad+=1; continue
    i,m=h[0]; used.add(i); k=0 if T[m['team1']]['fifa_code']==r[2] else 1
    f=final(m); p=m['score'].get('p')
    bad+=f'{f[k]}{f[1-k]}'!=r[4] or (f'{p[k]}{p[1-k]}' if p else None)!=(r[5] if len(r)>5 else None)
check('104 scores, dates and shoot-outs match FootGoal', len(rows)==104 and len(used)==104 and bad==0)
# --- final PDFs
MAIN=ROOT/'Reports'/'FIFA_World_Cup.pdf'; SUPP=ROOT/'Reports'/'FIFA_World_Cup_2026_Supplement.pdf'
check('main report has 6 pages', len(pypdf.PdfReader(MAIN).pages)==6)
check('supplement has 3 pages', len(pypdf.PdfReader(SUPP).pages)==3)
def pages(f):
    d=pypdfium2.PdfDocument(f); return [d[i].get_textpage().get_text_range().replace('\r','') for i in range(len(d))]
mp,sp=pages(MAIN),pages(SUPP)
got={}
for t in sp[1:]:
    for l in t.split('\n'):
        x=re.match(r'(\d+) (\d+) (Jun|Jul) (.*?) (\d+)–(\d+) (.*)',l)
        if x: got[int(x[1])]=(int(x[2]),x[4],int(x[5]),int(x[6]),x[7])
short={'Bosnia & Herzegovina':'Bosnia & Herz.'}; bad=0
for i,m in enumerate(M):
    g=got.get(i+1); a,b_=final(m); p=m['score'].get('p')
    bad+=not g or g[0]!=int(m['date'][8:]) or m['st'] not in g[1] or short.get(m['team1'],m['team1']) not in g[1] or (g[2],g[3])!=(a,b_) or not g[4].startswith(short.get(m['team2'],m['team2'])) or bool(p and f'{p[0]}–{p[1]}' not in g[4])
check('supplement lists all 104 matches once with matching date, stage, teams and scores', len(got)==104 and bad==0)
check('page 4 player table matches data', all(f"{p['n']} {p['t']} {p['p']} {p['g']} {p['a']} {p['g']+p['a']}" in mp[3] for p in TOP))
check('page 3 ranking rows match data', all(f"{t} {S[t]['P']} {S[t]['W']} {S[t]['D']} {S[t]['L']} {S[t]['GF']} {S[t]['GA']}" in mp[2] for t in RANK))
check('Messi explanation in both reports', '7 starts' in mp[3] and 'Messi' in sp[0])
check('no claim of a FIFA audit', 'Not audited by FIFA' in mp[1] and 'not a FIFA audit' in sp[0].replace('\n',' '))
print(f'{len(fails)} failure(s)'); sys.exit(1 if fails else 0)
