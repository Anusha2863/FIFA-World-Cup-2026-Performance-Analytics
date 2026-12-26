"""Build the three-page methodology and results supplement into build/."""
from model import *
from render import to_pdf
import csv
def res(m):
    a,b=final(m);p=m['score'].get('p')
    return f'{a}–{b}', (f'{p[0]}–{p[1]} pens' if p else 'a.e.t.' if m['score'].get('et') else '')
LS='https://www.livescore.com/en/news/football/world-cup/world-cup-2026-stat-leaders-goals-assists-xg-chances-created-and-more/'
def a_(u,t): return f'<a href="{u}">{t}</a>'
F='https://inside.fifa.com/'
src=[
['FIFA (official)','FIFA World Cup 2026™ squads confirmed (media release, 2 June 2026): 1,248 players',F+'organisation/media-releases/world-cup-2026-48-squads-confirmed'],
['FIFA (official)','FIFA World Cup 2026™ by the numbers: 104 matches, 308 goals, 6,810,966 attendance, 16 venues',F+'tournament-organisation/fifa-world-cup-2026-by-the-numbers'],
['FIFA (official)','FIFA key statistics: Olise 7 assists; goals and assists of the top 10 scorers','https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/fifa-world-cup-key-statistics'],
['FIFA (official)','FIFA match schedule, fixtures and results (reference page for results)','https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/match-schedule-fixtures-results-teams-stadiums'],
['Open dataset','openfootball/worldcup.json: scores, scorers, minutes, line-ups, substitutions, attendance','https://github.com/openfootball/worldcup.json/tree/master/2026'],
['Publisher','LiveScore, “World Cup 2026 Stat Leaders: Goals, Assists, XG, Chances Created &amp; More”','https://www.livescore.com/en/news/football/world-cup/world-cup-2026-stat-leaders-goals-assists-xg-chances-created-and-more/'],
['Encyclopaedia','Wikipedia, “2026 FIFA World Cup”: group tables, team totals, awards','https://en.wikipedia.org/wiki/2026_FIFA_World_Cup'],
['Cross-check','FootGoal.pro, World Cup 2026 Results, Fixtures and Dates (says it uses FIFA match data)','https://footgoal.pro/world-cup-2026-fixtures-and-dates/'],
['Cross-check','World Cup Ranking, completed knockout results','https://worldcupranking.com/blog/world-cup-2026-bracket/']]
src=[[x,y,a_(u,u.replace('https://','').replace('-stat-leaders-goals-assists-xg-chances-created-and-more/','-stat-leaders-…').replace('articles/match-schedule-fixtures-results-teams-stadiums','…/match-schedule-fixtures-results').replace('articles/fifa-world-cup-key-statistics','…/fifa-world-cup-key-statistics'))] for x,y,u in src]
defs=[['Registered players','1,248: players named in the 48 final squads (48 × 26).'],['Unique players who appeared','1,039: each player counted once if he started or came on. Unused substitutes excluded.'],['Total player appearances','3,288: one per player per match (starts plus substitute entries).'],['Comparison points','3 per win, 1 per draw, 0 per loss in all matches. FIFA awards no points in knockouts.'],['Team ranking','Stage reached (final placings 1–4), then points, goal difference, goals scored. Equal on all: shared rank.'],['Penalty shoot-outs','Match counts as a draw for both teams. Shoot-out kicks are not goals; the score is shown separately.'],['Extra time','Its goals count; a win in extra time is a win.'],['Matches to extra time','9: five won in extra time plus four that went on to shoot-outs. Some sources count only the five.'],['Own goals','14: counted for the benefiting team, never credited to a player.'],['Clean sheet','A match with no goal conceded in 90 or 120 minutes; a shoot-out does not remove it.'],['Player goals and apps','Counted from match events and line-ups. Rate = goals ÷ appearances, not per 90 minutes.'],['Player assists','Olise and top-10 scorers: FIFA. Other leaderboard players: LiveScore.'],['Team goal share; averages','Player goals ÷ team goals × 100; totals ÷ number of matches.'],['Minute bands (page 5)','First-half stoppage in 31–45+; second-half stoppage in 90+; extra time shown as ET.'],['Key matches (page 5)','Quarter-finals onward, all shoot-outs, and wins by five or more goals.']]
official=['<b>FIFA-published:</b> squad size 1,248; total matches, goals, attendance, venues; Olise’s 7 assists; top-10 scorers’ goals and assists.','<b>Calculated for this project:</b> team records, points, ranking, win %, clean sheets, appearances, rates, shares, stage and minute totals, charts and written insights.']
miss=['Nothing is estimated. Tournament-wide total assists: no sourced total found, so not reported.','FIFA values are preferred where found. Assist tables differ: another also gives Cucurella, Olmo and Dumfries 3; LiveScore is followed.','Wikipedia cites a source giving Messi 7 appearances; line-ups list him in all 8, which is used.','World Cup Ranking’s summary counts 4 extra-time wins; the match data and FootGoal show 5.','All 104 scores, shoot-outs and dates matched FootGoal; 32 knockout scores also matched World Cup Ranking.','FIFA pages do not load their text to automated tools; FIFA figures were read from search-result extracts. This is not a FIFA audit.']
ul=lambda x:'<ul class="ins sm">'+''.join(f'<li>{i}</li>' for i in x)+'</ul>'
def sh(t,sub): return f'<div class="ttl" style="width:1568px"><h1>{t}</h1><p>{sub}</p></div>'
def sf(t): return f'<div class="ft"><span>{t}</span><span>SUPPLEMENT TO FIFA WORLD CUP 2026 ANALYTICS · Chukka Anusha</span></div>'
out=page(1,sh('Data Methodology','Sources, definitions, calculations, and missing or conflicting statistics · accessed December 2026')+panel(16,100,1568,270,'Data sources',table(['Type','Source and what it supports','Link (clickable)'],src,[130,700,720],'km src'))+panel(16,380,900,490-26,'Definitions and calculations',table(['Measure','Method'],defs,[210,660],'km defs'))+panel(926,380,658,128,'Official FIFA statistics v project calculations',ul(official))+panel(926,518,658,326,'Missing values, conflicts and verification',ul(miss))+sf('Methodology'))
for k in (0,1):
    part=M[k*52:(k+1)*52]; cols=''
    for j in (0,1):
        rows=[[k*52+j*26+i+1,f"{int(m['date'][8:])} {'Jun' if m['date'][5:7]=='06' else 'Jul'}",m['st'],f'{fl(m["team1"],16)} {nm(m["team1"])}',f'<b>{res(m)[0]}</b>',f'{fl(m["team2"],16)} {nm(m["team2"])}','a.e.t.' if m['score'].get('et') and not m['score'].get('p') else ('a.e.t.' if m['score'].get('et') else ''), '–'.join(map(str,m['score']['p'])) if m['score'].get('p') else ''] for i,m in enumerate(part[j*26:(j+1)*26])]
        cols+=table(['#','Date','Stage','Team 1','Score','Team 2','AET','Shoot-out'],rows,[32,52,104,180,48,180,48,66],'km all')
    out+=page(k+2,sh(f'All match results ({k+1} of 2)',f'Matches {k*52+1}–{k*52+52} of 104, in kick-off order · # is a row number, not the FIFA match number')+panel(16,100,1568,752,'Score after 90 minutes, or 120 where marked a.e.t.; penalty shoot-out score is in its own column',f'<div class="kmw">{cols}</div>')+sf('Source: openfootball/worldcup.json.'))
CSS=(ROOT/'Dashboard'/'supplement.css').read_text(encoding='utf-8')+'.src td{padding:3px 6px;font-size:11.5px}.defs td{padding:4.6px 6px;font-size:12px;white-space:normal}.all td{padding:4.3px 5px;font-size:12px}.wrap td{white-space:normal;padding:4.6px 6px;line-height:1.3}a{color:#174D3A}'
open(BUILD/'supplement.html','w',encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><title>WC2026 Analytics – Methodology and all results</title><style>{CSS}</style>'+out)
with open(BUILD/'all_104_results.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['row','date','stage','team1','team2','team1_goals','team2_goals','extra_time','team1_pens','team2_pens','attendance'])
    for i,m in enumerate(M):
        p=m['score'].get('p') or ['','']
        w.writerow([i+1,m['date'],m['st'],m['team1'],m['team2'],*final(m),'yes' if m['score'].get('et') else 'no',*p,m['attendance']])
to_pdf(BUILD/'supplement.html', BUILD/'FIFA_World_Cup_2026_Supplement.pdf')
print('Built build/FIFA_World_Cup_2026_Supplement.pdf')
