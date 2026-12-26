"""Clean the raw data and write the processed CSV files to Data/processed/."""
import csv
from model import *
P=ROOT/'Data'/'processed'
def save(name,head,rows):
    with open(P/name,'w',newline='',encoding='utf-8') as f:
        c=csv.writer(f); c.writerow(head); c.writerows(rows)
save('all_104_results.csv',['row','date','stage','team1','team2','team1_goals','team2_goals','extra_time','team1_pens','team2_pens','attendance'],
     [[i+1,m['date'],m['st'],m['team1'],m['team2'],*final(m),'yes' if m['score'].get('et') else 'no',*(m['score'].get('p') or ['','']),m['attendance']] for i,m in enumerate(M)])
K=['P','W','D','L','GF','GA','GD','Pts','WP','CS']
save('team_standings.csv',['team','confederation','reached_round_of_32',*K],
     [[t,T[t]['confed'],'yes' if t in QUAL else 'no',*[round(S[t][k],1) for k in K]] for t in sorted(T,key=lambda t:(-S[t]['Pts'],-S[t]['GD'],-S[t]['GF'],t))])
save('top_scorers.csv',['player','team','goals','assists','appearances','assist_source'],[[p['n'],p['t'],p['g'],p['a'],p['p'],'FIFA key statistics'] for p in TOP])
src={'Michael Olise','Kylian Mbappé','Lionel Messi'}|{p['n'] for p in TOP}
save('assist_leaders.csv',['player','team','assists','appearances','source'],[[p['n'],p['t'],p['a'],p['p'],'FIFA key statistics' if p['n'] in src else 'LiveScore'] for p in AST])
print('Processed CSVs written to Data/processed/')
