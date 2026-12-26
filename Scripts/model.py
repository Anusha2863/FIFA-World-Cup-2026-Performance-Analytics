"""All statistics and page components for the six-page report."""
import json,collections,re,unicodedata,math,base64,html
from data import *
AL={'Bosnia and Herzegovina':'Bosnia & Herzegovina',"Côte d'Ivoire":'Ivory Coast','Cabo Verde':'Cape Verde','Congo DR':'DR Congo'}
for m in M:
    for k in ('team1','team2'): m[k]=AL.get(m[k],m[k])
    m['st']=stage(m['round'])
def kick(m):
    t,z=m['time'].split(' UTC');h,mi=t.split(':');return (m['date'],int(h)*60+int(mi)-int(z)*60)
M.sort(key=kick)
assert sorted((m['team1'],m['team2'],tuple(final(m))) for m in M)==sorted((m['team1'],m['team2'],tuple(final(m))) for m in B)
NAVY,GREEN,GOLD,OFF,CORAL,SAGE,GREY='#101B2D','#174D3A','#D6AD52','#F4F6F8','#E65B55','#7FA895','#AEB6C2'
def flag(t,w=20):
    e=T[t]['flag_icon']
    if t=='England': c='gb-eng'
    elif t=='Scotland': c='gb-sct'
    else: c=''.join(chr(ord(ch)-0x1F1E6+97) for ch in e if 0x1F1E6<=ord(ch)<=0x1F1FF)
    d=base64.b64encode(open(ROOT/'node_modules'/'flag-icons'/'flags'/'4x3'/f'{c}.svg','rb').read()).decode()
    return f'data:image/svg+xml;base64,{d}'
def fl(t,w=20): return f'<img class="f" src="{flag(t)}" style="width:{w}px;height:{w*.75}px">'
def code(t): return T[t]['fifa_code']
SHORT={'Bosnia & Herzegovina':'Bosnia & Herz.'}
def nm(t): return SHORT.get(t,t)
# ---- stats
def new(): return dict(P=0,W=0,D=0,L=0,GF=0,GA=0,CS=0)
S={t:new() for t in T}; G={t:new() for t in T}
for m in M:
    a,b=final(m)
    for t,f,g in ((m['team1'],a,b),(m['team2'],b,a)):
        for d in [S]+([G] if m['st']=='Group' else []):
            r=d[t]; r['P']+=1;r['GF']+=f;r['GA']+=g;r['CS']+=g==0
            r['W' if f>g else 'D' if f==g else 'L']+=1
for d in (S,G):
    for r in d.values(): r['GD']=r['GF']-r['GA'];r['Pts']=3*r['W']+r['D'];r['WP']=100*r['W']/r['P']
RANK=['Spain','Argentina','England','France','Norway','Belgium','Morocco','Switzerland','Mexico','Colombia','Brazil','USA']
RL=['1','2','3','4','5','6','=7','=7','9','10','11','12']
assert (S['Spain']['Pts'],S['England']['GF'],S['Argentina']['GA'],S['Belgium']['W'])==(22,20,8,3)
ORD=['Mexico,South Africa,South Korea,Czech Republic','Switzerland,Canada,Bosnia & Herzegovina,Qatar','Brazil,Morocco,Scotland,Haiti','USA,Australia,Paraguay,Turkey','Germany,Ivory Coast,Ecuador,Curaçao','Netherlands,Japan,Sweden,Tunisia','Belgium,Egypt,Iran,New Zealand','Spain,Cape Verde,Uruguay,Saudi Arabia','France,Norway,Senegal,Iraq','Argentina,Austria,Algeria,Jordan','Colombia,Portugal,DR Congo,Uzbekistan','England,Croatia,Ghana,Panama']
ORD=[o.split(',') for o in ORD]
QUAL={t for m in M if m['st']=='Round of 32' for t in (m['team1'],m['team2'])}
assert len(QUAL)==32 and len(T)==48
# players
assert [sum(m['st']==s for m in M) for s in STAGE]==[72,16,8,4,2,1,1]
PN={}
for m in B:
    for i,t in enumerate((m['team1'],m['team2'])):
        for g in m.get('goals%d'%(i+1),[]): PN[(norm(g['name']),t)]=g['name']
apps=collections.Counter();goals=collections.Counter();pens=collections.Counter()
og=pk=0;mins=collections.Counter()
for m in M:
    for i,t in enumerate((m['team1'],m['team2'])):
        l=m['lineup'][i]
        for n in {p['name'] for p in l['starter']}|{s['on'] for s in l.get('subs',[])}: apps[(norm(n),t)]+=1
        for g in m.get('goals%d'%(i+1),[]):
            if g.get('owngoal'): og+=1
            else: goals[(norm(g['name']),t)]+=1
            if g.get('penalty'): pk+=1
            mn=g['minute'];base=int(mn.split('+')[0])
            if base>90: mins['ET']+=1
            elif '+' in mn and base==90: mins["90+"]+=1
            elif '+' in mn and base==45: mins['31–45+']+=1
            else: mins[['1–15','16–30','31–45+','46–60','61–75','76–90'][(base-1)//15]]+=1
USED=len(apps); TOTG=sum(sum(final(m)) for m in M); ATT=sum(m['attendance'] for m in M)
def P(name,team,a):
    k=(norm(name),team); return dict(n=name,t=team,g=goals[k],a=a,p=apps[k])
TOP=[P(*x) for x in [('Kylian Mbappé','France',4),('Lionel Messi','Argentina',4),('Jude Bellingham','England',1),('Erling Haaland','Norway',0),('Ousmane Dembélé','France',2),('Harry Kane','England',1),('Mikel Oyarzabal','Spain',1),('Julián Quiñones','Mexico',1),('Vinícius Júnior','Brazil',1),('Ismaïla Sarr','Senegal',1)]]
assert [p['g'] for p in TOP]==[10,8,7,7,6,6,5,4,4,4]
AST=[P(*x) for x in [('Michael Olise','France',7),('Kylian Mbappé','France',4),('Lionel Messi','Argentina',4),('Bruno Guimarães','Brazil',4),('Martin Ødegaard','Norway',4),('Brahim Díaz','Morocco',4),('Bukayo Saka','England',3),('Anthony Gordon','England',3),('Florian Wirtz','Germany',3),('Alexander Isak','Sweden',3),('Andreas Schjelderup','Norway',3),('Roberto Alvarado','Mexico',3)]]
for p in AST:
    if p['n']=='Martin Ødegaard': p['p']=apps[('martinodegaard','Norway')]
assert all(p['p'] for p in AST)
BYST={s:[m for m in M if m['st']==s] for s in STAGE}
SG={s:sum(sum(final(m)) for m in v) for s,v in BYST.items()}
def pens_(m): return m['score'].get('p')
OUT=collections.Counter()
for m in M:
    a,b=final(m)
    OUT['Penalties' if pens_(m) else 'Draw' if a==b else 'Extra time' if m['score'].get('et') else 'Won in 90 min']+=1
DIST=collections.Counter(sum(final(m)) for m in M)
# ---- components
def panel(x,y,w,h,title,body,cls=''):
    return f'<div class="pn {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><h3>{title}</h3>{body}</div>'
def note(x,y,w,h,text): return f'<div class="note" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{text}</div>'
def kpis(x,y,w,h,items):
    n=len(items);cw=(w-10*(n-1))/n
    return ''.join(f'<div class="kpi" style="left:{x+i*(cw+10)}px;top:{y}px;width:{cw}px;height:{h}px"><small>{a}</small><b>{b}</b><i>{c}</i></div>' for i,(a,b,c) in enumerate(items))
def svg(w,h,b): return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
def tx(x,y,s,size=11,fill=NAVY,a='start',wt=500): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{a}" font-weight="{wt}">{html.escape(str(s))}</text>'
def rc(x,y,w,h,c,r=2): return f'<rect x="{x}" y="{y}" width="{max(w,0)}" height="{h}" rx="{r}" fill="{c}"/>'
def im(t,x,y,w=16): return f'<image href="{flag(t)}" x="{x}" y="{y}" width="{w}" height="{w*.75}"/>'
def legend(items): return '<div class="lg">'+''.join(f'<span><i style="background:{c}"></i>{n}</span>' for n,c in items)+'</div>'
def hbar(w,h,rows,colors,lab=130,mx=None,flags=True):
    """rows: (label,team,[stack values],endtext)"""
    mx=mx or max(sum(r[2]) for r in rows);rh=h/len(rows);o=''
    for i,(l,t,vs,end) in enumerate(rows):
        y=i*rh;x=lab
        if flags and t:o+=im(t,0,y+rh/2-6)
        o+=tx(22 if flags and t else 0,y+rh/2+4,l)
        for v,c in zip(vs,colors[i] if isinstance(colors[0],list) else colors):
            bw=v/mx*(w-lab-34);o+=rc(x,y+rh*.18,bw,rh*.64,c)
            if len(vs)>1 and bw>14:o+=tx(x+bw/2,y+rh/2+4,v,10,'#fff','middle')
            x+=bw
        o+=tx(x+5,y+rh/2+4,end,11,NAVY,'start',700)
    return svg(w,h,o)
def vbar(w,h,cats,series,colors,labels=True,fmt=str,flags=None):
    mx=max(max(s) for s in series);bot=34 if flags else 20;ph=h-bot-14;cw=w/len(cats);o=f'<line x1="0" y1="{h-bot}" x2="{w}" y2="{h-bot}" stroke="{GREY}"/>'
    bw=min(cw*.78/len(series),46)
    for i,c in enumerate(cats):
        x0=i*cw+(cw-bw*len(series))/2
        for j,s in enumerate(series):
            v=s[i];bh=v/mx*ph;col=colors[j][i] if isinstance(colors[j],list) else colors[j]
            o+=rc(x0+j*bw,h-bot-bh,bw-2,bh,col)
            if labels:o+=tx(x0+j*bw+bw/2-1,h-bot-bh-3,fmt(v),10,NAVY,'middle',700)
        if flags:o+=im(flags[i],i*cw+cw/2-9,h-bot+4,18)
        o+=tx(i*cw+cw/2,h-4,c,10,NAVY,'middle')
    return svg(w,h,o)
def donut(w,h,items,center,sub):
    r=min(h/2-12,w*.22);cx=r+14;cy=h/2;C=2*math.pi*r;tot=sum(v for _,v,_ in items);off=0;o=''
    for n,v,c in items:
        L=C*v/tot
        o+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="20" stroke-dasharray="{L-1.5} {C-L+1.5}" stroke-dashoffset="{-off}" transform="rotate(-90 {cx} {cy})"/>';off+=L
    o+=tx(cx,cy+4,center,22,NAVY,'middle',800)+tx(cx,cy+18,sub,9,NAVY,'middle')
    lx=cx+r+24;step=min(30,h/len(items));y0=cy-step*len(items)/2
    for i,(n,v,c) in enumerate(items):
        y=y0+i*step;o+=rc(lx,y+4,10,10,c)+tx(lx+16,y+13,n,11)+tx(lx+16,y+25 if step>=28 else y+24,f'{v}  ({100*v/tot:.1f}%)',10,'#5b6575')
    return svg(w,h,o)
def table(head,rows,widths,cls='',hl=()):
    cg=''.join(f'<col style="width:{w}px">' for w in widths)
    h=''.join(f'<th>{c}</th>' for c in head)
    b=''.join(f'<tr class="{"hl" if i in hl else ""}">'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for i,r in enumerate(rows))
    return f'<table class="{cls}"><colgroup>{cg}</colgroup><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def dbar(v,mx,c): return f'<div class="db"><i style="width:{100*v/mx}%;background:{c}"></i><span>{v}</span></div>'
def sign(v): return f'<span style="color:{CORAL if v<0 else GREEN};font-weight:700">{v:+d}</span>'
ICON={'home':'<path d="M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10"/>','cup':'<path d="M7 4h10v5a5 5 0 01-10 0zM7 6H3c0 4 2 5 4 5M17 6h4c0 4-2 5-4 5M12 14v4M8 21h8M9 18h6"/>','team':'<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/><path d="M8 12h8M12 8v8"/>','player':'<circle cx="12" cy="7" r="4"/><path d="M4 21c0-5 4-7 8-7s8 2 8 7"/>','ball':'<circle cx="12" cy="12" r="9"/><path d="M12 8l4 3-1.5 4.5h-5L8 11zM12 8V3M16 11l5-1.5M14.5 15.5l3 4M9.5 15.5l-3 4M8 11L3 9.5"/>','trend':'<path d="M3 3v18h18M6 15l4-5 4 3 6-7M15 6h5v5"/>'}
def ico(k,s=26,c=OFF): return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg>'
NAV=['home','cup','team','player','ball','trend'];NN=['Intro','Overview','Teams','Players','Matches','Trends']
def header(n,title,sub):
    nav=''.join(f'<a href="#p{i+1}" class="{"on" if i+1==n else ""}">{ico(k,24,NAVY if i+1==n else OFF)}<span>{NN[i]}</span></a>' for i,k in enumerate(NAV))
    return f'<div class="ttl"><h1>{title}</h1><p>{sub}</p></div><nav>{nav}</nav>'
def L(u,t): return f'<a href="{u}">{t}</a>'
OF=L('https://github.com/openfootball/worldcup.json/tree/master/2026','openfootball/worldcup.json')
WK=L('https://en.wikipedia.org/wiki/2026_FIFA_World_Cup','Wikipedia')
FN=L('https://inside.fifa.com/tournament-organisation/fifa-world-cup-2026-by-the-numbers','FIFA “by the numbers”')
FS=L('https://inside.fifa.com/organisation/media-releases/world-cup-2026-48-squads-confirmed','FIFA squads release, 2 Jun 2026')
FK=L('https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/fifa-world-cup-key-statistics','FIFA key statistics')
LS=L('https://www.livescore.com/en/news/football/world-cup/world-cup-2026-stat-leaders-goals-assists-xg-chances-created-and-more/','LiveScore')
NEWFOOT={
2:(f'Sources: {FN}; {FS}; {OF}; {WK}. Claims: {L("https://www.wgcu.org/2026-07-19/spain-is-the-2026-world-cup-champion-defeating-argentina-for-its-2nd-title","NPR/WGCU, Spain’s defence, 19 Jul 2026")}; {L("https://www.foxsports.com/stories/soccer/world-cup-semifinal-argentina-spain-france-england","FOX Sports, top four, 13 Jul 2026")}.',
   'FIFA-published: 104 matches, 308 goals, attendance, 16 venues, 1,248 squad players. Project calculations: 1,039 appeared and the chart splits. Not audited by FIFA.'),
3:(f'Sources: {OF} (results); {WK} (group tables, final standings). Points are 3-1-0 and are a comparison measure in knockouts.',
   'All team records, points and rankings here are calculated for this project; they are not official FIFA statistics.'),
4:(f'Sources: {FK} (Olise, top-10 goals and assists); {LS} (other assists); {OF} (line-ups). Two Golden Boots: {L("https://www.usnews.com/news/sports/articles/2026-07-19/messi-has-work-to-catch-mbappe-for-the-golden-boot-a-3rd-golden-ball-is-in-reach-in-world-cup-final","AP, 19 Jul 2026")}. Apps, rates and shares are project calculations.',
   f'Messi: 8 appearances = 7 starts + 1 as substitute v Jordan ({L("https://www.skysports.com/football/news/12098/13556713/world-cup-2026-jordan-1-3-argentina-lionel-messi-breaks-world-cup-record-by-scoring-in-seventh-game-in-a-row","Sky Sports, 28 Jun 2026")}). {WK} cites a source giving 7; line-ups are used here.'),
5:(f'Sources: {OF} (scores, minutes, attendance); {FN} (104 matches, 308 goals).',
   'Averages, distributions, scoring-time bands and team comparisons are project calculations. Shoot-out scores are never added to match scores.'),
6:(f'Sources: {OF} (results); {WK} (final standings); {FN} (308 goals).',
   'Bracket layout, stage totals, comparisons and insights are prepared for this project from those results.')}
def foot(n,src):
    a,b=NEWFOOT[n]
    return f'<div class="ft"><span>{a}<br>{b}</span><span>FIFA WORLD CUP 2026 ANALYTICS  |  {n} / 6</span></div>'

SRC='Sources: openfootball/worldcup.json (results, goals, line-ups, attendance); Wikipedia “2026 FIFA World Cup” (standings, awards).'
def page(n,body): return f'<section id="p{n}">{body}</section>'
pages=[]
def stadium():
    o=f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050b16"/><stop offset="1" stop-color="#1c3457"/></linearGradient><radialGradient id="gl"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><rect width="640" height="640" fill="url(#sk)"/>'
    for i in range(70): o+=f'<circle cx="{(i*137)%640}" cy="{(i*53)%220}" r="{.6+(i%3)*.5}" fill="#fff" opacity=".35"/>'
    for x in (90,550):
        o+=f'<rect x="{x-3}" y="120" width="6" height="190" fill="#7d8ba3"/><circle cx="{x}" cy="112" r="85" fill="url(#gl)"/><rect x="{x-32}" y="92" width="64" height="36" rx="4" fill="#d9e1ee"/>'
        for a in range(4):
            for b_ in range(3): o+=f'<circle cx="{x-23+a*15}" cy="{101+b_*10}" r="3.6" fill="#fff6cf"/>'
    o+='<path d="M-20 300Q320 190 660 300L660 420L-20 420Z" fill="#16243b"/><path d="M-20 300Q320 190 660 300" fill="none" stroke="#D6AD52" stroke-width="6"/>'
    cols=['#D6AD52','#E65B55','#F4F6F8','#7FA895','#4a6590']
    for r in range(8):
        for i in range(76):
            x=i*8.6+(r%2)*4; y=300-55*(1-((x-320)/340)**2)+14+r*12
            o+=f'<circle cx="{x}" cy="{y}" r="2.6" fill="{cols[(i*7+r*3+i*i)%5]}" opacity=".75"/>'
    o+=f'<path d="M80 420H560L720 660H-80Z" fill="{GREEN}"/>'
    for i in range(0,6,2):
        y1=420+i*37;y2=y1+37
        o+=f'<path d="M{80-(y1-420)*.667} {y1}H{560+(y1-420)*.667}L{560+(y2-420)*.667} {y2}H{80-(y2-420)*.667}Z" fill="#1d5f48"/>'
    o+='<g fill="none" stroke="#F4F6F8" stroke-width="2.5" opacity=".8"><path d="M110 436H530L650 625H-10Z M320 436V625"/><ellipse cx="320" cy="522" rx="78" ry="34"/></g>'
    o+='<g transform="translate(320 505)"><ellipse cy="48" rx="46" ry="9" fill="#000" opacity=".35"/><circle r="46" fill="#F4F6F8"/><path d="M0-17L16-5L10 14H-10L-16-5Z" fill="#101B2D"/><g stroke="#101B2D" stroke-width="3" fill="none"><path d="M0-17V-45M16-5L43-14M10 14L27 37M-10 14L-27 37M-16-5L-43-14"/></g></g>'
    return o
# ===== PAGE 1
def p1():
    hexpts='M320 0L597 160V480L320 640L43 480V160Z'
    art=f'<svg style="position:absolute;left:965px;top:40px" width="600" height="600" viewBox="0 0 640 640"><clipPath id="hx"><path d="{hexpts}"/></clipPath><g clip-path="url(#hx)">{stadium()}</g><path d="{hexpts}" fill="none" stroke="#F4F6F8" stroke-width="10"/></svg>'
    deco=f'<svg style="position:absolute;left:0;top:0" width="1600" height="900"><path d="M1130 0H1600V430Z" fill="{GREEN}"/><path d="M1600 560V900H1110Z" fill="{GREEN}"/><path d="M0 830L70 900H0Z" fill="{GOLD}"/>'+''.join(f'<circle cx="{1500+i*18}" cy="{34+j*18}" r="2.5" fill="{GOLD}"/>' for i in range(5) for j in range(5))+'</svg>'
    champ=f'<div class="champ">{fl("Spain",74)}<div><small>WORLD CHAMPIONS</small><b>SPAIN</b><i>1–0 v Argentina (a.e.t.) · 19 July 2026</i></div></div>'
    over=f'''<div class="over"><h3>Project overview</h3><p>A data-driven review of the completed 2026 FIFA World Cup, staged by <b>Canada, Mexico and the United States</b> from 11 June to 19 July. It was the first edition with <b>48 teams</b>, 12 groups and a Round of 32, for <b>104 matches</b> in <b>16 venues</b>.</p>
<p><b>Tournament objective:</b> crown a world champion through a group stage followed by single-elimination rounds.<br><b>Report objective:</b> explain how teams, players, matches and goals shaped that result.</p></div>'''
    items=[('team','Team Performance Analysis','Records, goals for and against, goal difference, win rate and group tables for all 48 teams.'),('player','Player Performance Analysis','Scorers, assist providers, appearances, goal involvements and the Golden Boot race.'),('ball','Match Analysis','All 104 results, how matches were decided, and group versus knockout football.'),('cup','Goal Analysis','Goals by stage, per match and by time of scoring, plus penalties and own goals.'),('trend','Tournament Trend Analysis','Progression from 48 teams to one champion and how scoring changed along the way.')]
    rows=''.join(f'<div class="item" style="top:{452+i*79}px"><em>{ico(k,34,GOLD)}</em><div><b>{t}</b>: {d}</div></div>' for i,(k,t,d) in enumerate(items))
    h=deco+art+'<div class="hero"><h1>FIFA WORLD CUP 2026</h1><h2>FOOTBALL PERFORMANCE ANALYTICS</h2></div><div class="by">Presented by: <b>Chukka Anusha</b></div>'+over+rows+champ
    return page(1,h+f'<div class="ft" style="left:100px;right:auto"><span>Data as of the final, 19 July 2026. Original illustration.</span></div>')
# ===== PAGE 2
def p2():
    h=header(2,'Tournament Overview','The 2026 World Cup at a glance · 11 June – 19 July 2026')
    h+=kpis(16,100,1568,88,[('TOTAL MATCHES','104','72 group · 32 knockout'),('TOTAL TEAMS','48','12 groups of 4'),('TOTAL GOALS',str(TOTG),f'{TOTG/104:.2f} per match'),('PLAYERS',f'<span class="two"><span>1,248<em>Registered<br>named in squads</em></span><span>{USED:,}<em>Appeared<br>played 1+ match</em></span></span>',''),('TOTAL VENUES','16','host cities'),('HOST COUNTRIES',f'<span class="hosts">{fl("Canada",38)}{fl("Mexico",38)}{fl("USA",38)}</span>','Canada · Mexico · USA')])
    champ=f'<div class="cp">{fl("Spain",92)}<b>SPAIN</b><i>2nd world title</i><p>Final: Spain 1–0 Argentina (a.e.t.)<br>Ferran Torres, 106’</p><ul><li><span>Golden Ball</span>Rodri</li><li><span>Golden Boot</span>Mbappé (10)</li><li><span>Golden Glove</span>Unai Simón</li><li><span>Young Player</span>Pau Cubarsí</li></ul></div>'
    h+=panel(16,198,270,390,'Tournament champion',champ,'gold')
    conf=collections.Counter(t['confed'] for t in T.values())
    cq=collections.Counter(T[t]['confed'] for t in QUAL)
    cats=[c for c,_ in conf.most_common()]
    h+=panel(296,198,450,190,'Team participation by confederation',legend([('Teams (total 48)',GREEN),('Reached Round of 32 (total 32)',GOLD)])+vbar(426,128,cats,[[conf[c] for c in cats],[cq[c] for c in cats]],[GREEN,GOLD]))
    h+=panel(756,198,400,190,'Match outcome distribution',donut(376,155,[('Won in 90 minutes',OUT['Won in 90 min'],GREEN),('Drawn (group)',OUT['Draw'],GREY),('Won in extra time',OUT['Extra time'],GOLD),('Penalty shoot-out',OUT['Penalties'],CORAL)],104,'matches'))
    h+=panel(1166,198,418,190,'Goals by tournament stage',vbar(394,152,['Group','R32','R16','QF','SF','3rd','Final'],[[SG[s] for s in STAGE]],[GREEN]))
    for x,title,lst,k,c in ((296,'Top goal scorers',TOP[:6],'g',GOLD),(727,'Top assist providers',AST[:6],'a',GREEN)):
        w=431 if x==296 else 429
        h+=panel(x,398,421,190,title,hbar(397,154,[(p['n'],p['t'],[p[k]],p[k]) for p in lst],[c],150))
    gp=[sum(G[t]['GF'] for t in o) for o in ORD]
    h+=panel(1158,398,426,190,'Group-stage goals by group (A–L)',vbar(402,152,list('ABCDEFGHIJKL'),[gp],[[GOLD if v==max(gp) else GREEN for v in gp]]))
    kc={s:len(BYST[s]) for s in STAGE[1:]}
    h+=panel(16,598,400,246,'Knockout-stage distribution (32 matches)',hbar(376,208,[(s,None,[n],n) for s,n in kc.items()],[GREEN],100,flags=False))
    rows=[['Attendance',f'{ATT:,}'],['Average per match',f'{round(ATT/104):,}'],['Goals per match',f'{TOTG/104:.2f}'],['Penalty goals (excl. shoot-outs)',pk],['Own goals',og],['Matches to extra time',OUT['Extra time']+OUT['Penalties']],['Penalty shoot-outs',OUT['Penalties']],['Highest-scoring match','France 4–6 England']]
    h+=panel(426,598,440,246,'Overall tournament statistics',table(['Measure','Value'],rows,[270,140],'t2'))
    qg=sum(G[t]['P'] for t in T)//2
    ins=f'<ul class="ins"><li><b>Spain</b> won while conceding just <b>1 goal in 8 matches</b>, a first for a champion (NPR, 19 Jul 2026).</li><li><b>{TOTG/104:.2f} goals per match</b> was the highest World Cup average since 1970.</li><li>Europe supplied 3 of the 4 semi-finalists; Argentina was the other.</li><li>Attendance of <b>{ATT/1e6:.2f} million</b> set a World Cup record.</li><li>The world’s top four ranked teams all reached the semi-finals (FOX Sports, 13 Jul 2026).</li><li>France’s 10 group goals and 3 wins did not carry through: they finished 4th.</li></ul>'
    h+=panel(876,598,708,246,'Key tournament insights',ins)
    return page(2,h+foot(2,SRC+' Assists: FIFA key statistics; LiveScore.'))
# ===== PAGE 3
def p3():
    h=header(3,'Team Performance Analysis','Pts: 3 win, 1 draw, 0 loss (knockouts: comparison only) · extra-time wins are wins · shoot-outs count as draws')
    cs=S['Spain']['CS']
    h+=kpis(16,100,1568,82,[('MOST GOALS SCORED',f'{fl("England",30)} 20 · {fl("France",30)} 20','England & France · total, not per match'),('STRONGEST DEFENCE',f'{fl("Spain",30)} 1 conceded',f'Spain · {cs} clean sheets · Colombia also conceded 1'),('BEST GOAL DIFFERENCE',f'{fl("Spain",30)} +13','Spain · 14 for, 1 against'),('MOST WINS',f'{fl("Spain",30)} 7 · {fl("Argentina",30)} 7','Spain & Argentina · 87.5% win rate'),('MOST CONCEDED',f'<span style="color:{CORAL}">{max(r["GA"] for r in S.values())}</span>',', '.join(t for t,r in S.items() if r['GA']==max(x['GA'] for x in S.values())))])
    rows=[[RL[i],f'{fl(t,18)} {t}',r['P'],r['W'],r['D'],r['L'],r['GF'],r['GA'],sign(r['GD']),f"<b>{r['Pts']}</b>",f"{r['WP']:.1f}",['Champion','Runner-up','3rd place','4th place','QF','QF','QF','QF','R16','R16','R16','R16'][i]] for i,t in enumerate(RANK) for r in [S[t]]]
    h+=panel(16,192,790,292,'Team Performance Ranking (top 12): stage reached, then points, goal difference, goals',table(['#','Team','P','W','D','L','GF','GA','GD','Pts','Win %','Finish'],rows,[34,150,34,34,34,34,40,40,44,44,56,82],'t3',hl=(0,)),)
    top=RANK[:8]
    h+=panel(816,192,380,292,'Wins, draws and losses (top 8)',legend([('Won',GREEN),('Drawn',GREY),('Lost',CORAL)])+hbar(356,224,[(t,t,[S[t]['W'],S[t]['D'],S[t]['L']],'') for t in top],[GREEN,GREY,CORAL],105))
    h+=panel(1206,192,378,292,'Goals scored v conceded (top 8)',legend([('Scored',GOLD),('Conceded',CORAL)])+vbar(354,224,[code(t) for t in top],[[S[t]['GF'] for t in top],[S[t]['GA'] for t in top]],[GOLD,CORAL],flags=top))
    # group tables
    gt=''
    for i,o in enumerate(ORD):
        rr=''.join(f'<tr class="{"q" if t in QUAL else ""}"><td>{fl(t,15)} {nm(t)}</td><td>{G[t]["W"]}-{G[t]["D"]}-{G[t]["L"]}</td><td>{G[t]["GF"]}:{G[t]["GA"]}</td><td><b>{G[t]["Pts"]}</b></td></tr>' for t in o)
        gt+=f'<table class="gt"><tr><th>Group {"ABCDEFGHIJKL"[i]}</th><th>W-D-L</th><th>GF:GA</th><th>Pts</th></tr>{rr}</table>'
    h+=panel(16,494,1190,350,'Group-wise performance · green edge = advanced to Round of 32',f'<div class="gg">{gt}</div>')
    gd=sorted(T,key=lambda t:(-S[t]['GD'],t))
    sel=gd[:5]+gd[-4:]
    o='';mx=13;W=354;zero=190
    for i,t in enumerate(sel):
        v=S[t]['GD'];y=i*34+3;bw=abs(v)/mx*130
        o+=im(t,0,y+7)+tx(22,y+17,t)+rc(zero if v>=0 else zero-bw,y+5,bw,17,GREEN if v>=0 else CORAL)+tx(zero+bw+5 if v>=0 else zero+5,y+18,f'{v:+d}',11,NAVY,'start',700)
    h+=panel(1216,494,368,350,'Goal difference: five best and four worst',svg(W,310,o+f'<line x1="{zero}" y1="0" x2="{zero}" y2="310" stroke="{GREY}"/>'))
    return page(3,h+foot(3,SRC+' Ranking and points are calculated for this project.'))
# ===== PAGE 4
def p4():
    h=header(4,'Player Performance Analysis','Scoring, creating and appearances')
    h+=kpis(16,100,1568,82,[('TOTAL GOALS',str(TOTG),f'{og} of them own goals'),('MOST ASSISTS',f'{fl("France",30)} 7','Michael Olise (France)'),('GOLDEN BOOT',f'{fl("France",30)} 10','Kylian Mbappé'),('MOST GOALS + ASSISTS',f'{fl("France",30)} 14','Mbappé · 10 goals, 4 assists'),('BEST SCORING RATE',f'{fl("Norway",30)} 1.40','Haaland · 7 goals in 5 apps')])
    h+=panel(16,192,520,330,'Top 10 goal scorers',hbar(496,292,[(p['n'],p['t'],[p['g']],p['g']) for p in TOP],[[GOLD]]*1+[[GREEN]]*9,150))
    h+=panel(546,192,520,330,'Top assist providers (top 10 places include ties: 12 players)',hbar(496,292,[(p['n'],p['t'],[p['a']],p['a']) for p in AST],[GREEN],150))
    h+=panel(1076,192,508,330,'Goals and assists: player contributions',legend([('Goals',GOLD),('Assists',GREEN)])+hbar(484,270,[(p['n'],p['t'],[p['g'],p['a']] if p['a'] else [p['g']],p['g']+p['a']) for p in sorted(TOP,key=lambda p:(-p['g']-p['a'],-p['g']))],[GOLD,GREEN],150) if False else '')
    # stacked contributions (zero assists keep colour order)
    h=h[:h.rfind('<div class="pn')]
    st=sorted(TOP,key=lambda p:(-p['g']-p['a'],-p['g']))
    h+=panel(1076,192,508,330,'Player contributions: goals + assists',legend([('Goals',GOLD),('Assists',GREEN)])+hbar(484,270,[(p['n'],p['t'],[p['g'],p['a']],p['g']+p['a']) for p in st],[GOLD,GREEN],150))
    rows=[[i+1,f'{fl(p["t"],18)} <b>{p["n"]}</b>',p['t'],p['p'],p['g'],p['a'],p['g']+p['a'],f"{p['g']/p['p']:.2f}",f"{(p['g']+p['a'])/p['p']:.2f}",f"{100*p['g']/S[p['t']]['GF']:.0f}%"] for i,p in enumerate(TOP)]
    h+=panel(16,532,900,312,'Player performance ranking · Golden Boot order (goals, then assists)',table(['#','Player','Nation','Apps','Goals','Assists','G+A','Goals/App','G+A/App','Team goal share'],rows,[30,180,100,55,55,60,55,80,75,120],'t4',hl=(0,)))
    cmpn=[TOP[0],TOP[1],TOP[3],TOP[2]]
    h+=panel(926,532,378,312,'Head-to-head: the four leading scorers',legend([('Goals',GOLD),('Assists',GREEN),('Appearances',GREY)])+vbar(354,250,[p['n'].split()[-1] for p in cmpn],[[p[k] for p in cmpn] for k in 'gap'],[GOLD,GREEN,GREY],flags=[p['t'] for p in cmpn]))
    h+=panel(1314,532,270,312,'Golden Boot analysis','<ul class="ins sm"><li><b>Mbappé</b> moved from 8 to 10 with two goals in the third-place match.</li><li><b>Messi</b> stayed on 8 after not scoring in the final.</li><li>Mbappé is the first to win two World Cup Golden Boots (AP, 19 Jul 2026).</li><li><b>Haaland</b> had the best rate: 1.40 goals per appearance.</li><li><b>Olise</b> made 7 assists without scoring.</li></ul>')
    return page(4,h+foot(4,'Sources: openfootball line-ups and goals (apps, goals); assists: FIFA (Olise, top-10 scorers), LiveScore (other players). See Supplement: Methodology and Match Results, page 1.'))
# ===== PAGE 5
def p5():
    h=header(5,'Match & Goal Analysis','Results, scoring patterns and stage comparison')
    gg=SG['Group'];kg=TOTG-gg
    ko=[m for m in M if m['st']!='Group'];d0=sum(1 for m in M if sum(final(m))==0)
    both=sum(1 for m in M if min(final(m))>0)
    h+=kpis(16,100,1568,76,[('GOALS PER MATCH',f'{TOTG/104:.2f}',f'{TOTG} goals in 104'),('GROUP-STAGE AVERAGE',f'{gg/72:.2f}',f'{gg} goals in 72'),('KNOCKOUT AVERAGE',f'{kg/32:.2f}',f'{kg} goals in 32'),('BOTH TEAMS SCORED',f'{both}',f'{100*both/104:.0f}% of matches'),('GOALLESS MATCHES',f'<span style="color:{CORAL}">{d0}</span>','0–0 after all play'),('PENALTY GOALS',str(pk),'excluding shoot-outs')])
    def key(m): return m['st'] in ('Quarter-final','Semi-final','Third place','Final') or bool(pens_(m)) or abs(final(m)[0]-final(m)[1])>=5
    sel=[m for m in M if key(m)]; assert len(sel)==16
    short={'Group':'Group','Round of 32':'R32','Round of 16':'R16','Quarter-final':'QF','Semi-final':'SF','Third place':'3rd place','Final':'Final'}
    def row(m):
        x,y=final(m);p=pens_(m)
        note=f'{p[0]}–{p[1]} on penalties' if p else 'After extra time' if m['score'].get('et') else '90 minutes'
        d=f"{int(m['date'][8:])} {'Jun' if m['date'][5:7]=='06' else 'Jul'}"
        return [d,short[m['st']],f'{fl(m["team1"],17)} {nm(m["team1"])}',f'<b>{x}–{y}</b>',f'{fl(m["team2"],17)} {nm(m["team2"])}',note]
    km=''.join(table(['Date','Stage','Team 1','Score','Team 2','Decided / shoot-out'],[row(m) for m in part],[54,68,160,52,160,130],'km') for part in (sel[:8],sel[8:]))
    h+=panel(16,186,1568,250,'Key matches: quarter-finals onward, all shoot-outs and wins by 5+ goals (all 104: Supplement pages 2–3)',f'<div class="kmw">{km}</div>')
    ks=sorted(DIST); h+=panel(16,446,400,196,'Goals per match distribution (matches)',vbar(376,156,[str(k) for k in range(max(ks)+1)],[[DIST.get(k,0) for k in range(max(ks)+1)]],[GREEN]))
    res=collections.Counter()
    for m in M: a,b=final(m);res['Level (draw or shoot-out)' if a==b else 'Decided by 1 goal' if abs(a-b)==1 else 'Decided by 2 goals' if abs(a-b)==2 else 'Decided by 3+ goals']+=1
    h+=panel(426,446,380,196,'Match outcome by winning margin',donut(356,160,[(k,res[k],c) for k,c in (('Decided by 1 goal',GREEN),('Decided by 2 goals',GOLD),('Decided by 3+ goals',CORAL),('Level (draw or shoot-out)',GREY))],104,'matches'))
    order=['1–15','16–30','31–45+','46–60','61–75','76–90','90+','ET']
    h+=panel(816,446,388,196,'When goals were scored (minute)',vbar(364,156,order,[[mins[k] for k in order]],[[GOLD if k in('76–90','90+') else GREEN for k in order]]))
    days=sorted({m['date'] for m in M});weeks=[('11–17 Jun','11','17'),('18–23 Jun','18','23'),('24–27 Jun','24','27')]
    md=[]
    for _,a,b_ in weeks:
        v=[m for m in BYST['Group'] if f'2026-06-{a}'<=m['date']<=f'2026-06-{b_}'];md.append(sum(sum(final(m)) for m in v)/len(v))
    seq=md+[SG[s]/len(BYST[s]) for s in ['Round of 32','Round of 16','Quarter-final','Semi-final']]+[(SG['Third place']),SG['Final']]
    h+=panel(1214,446,370,196,'Trend: average goals per match',vbar(346,156,['MD1','MD2','MD3','R32','R16','QF','SF','3rd','Fin'],[seq],[[CORAL if v<2 else GREEN for v in seq]],fmt=lambda v:f'{v:.1f}'))
    top=sorted(T,key=lambda t:(-S[t]['GF'],S[t]['P'],t))[:10]
    h+=panel(16,652,520,192,'Team scoring comparison: total goals (top 10)',vbar(496,154,[code(t) for t in top],[[S[t]['GF'] for t in top]],[GOLD],flags=top))
    pm=sorted(T,key=lambda t:(-S[t]['GF']/S[t]['P'],t))[:5]
    h+=panel(546,652,330,192,'Scoring pattern: goals per match',hbar(306,154,[(t,t,[round(S[t]['GF']/S[t]['P'],2)],f"{S[t]['GF']/S[t]['P']:.2f}") for t in pm],[GREEN],100))
    def st(v):
        g=sum(sum(final(m)) for m in v);return [len(v),g,f'{g/len(v):.2f}',sum(1 for m in v if final(m)[0]==final(m)[1]),sum(1 for m in v if m['score'].get('et') or m['score'].get('p')),f"{sum(m['attendance'] for m in v)/len(v):,.0f}"]
    a=st(BYST['Group']);b_=st(ko)
    rows=[[n,x,y] for n,x,y in zip(['Matches','Goals','Goals per match','Level after play','Went to extra time','Avg attendance'],a,b_)]
    h+=panel(886,652,330,192,'Group v knockout statistics',table(['Measure','Group','Knockout'],rows,[140,80,80],'t5'))
    late=mins['76–90']+mins['90+']
    h+=panel(1226,652,358,192,'Observations',f'<ul class="ins sm"><li><b>{late} goals ({100*late/TOTG:.0f}%)</b> came from the 76th minute to the end of stoppage time.</li><li>Only <b>{d0}</b> of 104 matches finished goalless.</li><li>The third-place match produced <b>10 goals</b>; the final, one.</li></ul>')
    return page(5,h+foot(5,SRC))
# ===== PAGE 6
def p6():
    h=header(6,'Tournament & Trend Analysis','Road to the title: group stage to final')
    def box(x,y,m,w=196,big=False):
        a,b=final(m);p=pens_(m);win=0 if (a>b or (p and p[0]>p[1])) else 1
        o=rc(x,y+3,w,32,'#fff',4)+f'<rect x="{x}" y="{y+3}" width="{w}" height="32" rx="4" fill="none" stroke="{GOLD if big else "#d5dbe3"}" stroke-width="{2 if big else 1}"/>'
        for i,(t,s) in enumerate(((m['team1'],a),(m['team2'],b))):
            yy=y+i*15+4
            if i==win:o+=rc(x+2,yy,3,14,GREEN)
            o+=im(t,x+9,yy+1,16)+tx(x+29,yy+11.8,t,13.2,NAVY,'start',800 if i==win else 400)
            o+=tx(x+w-8,yy+11,f'{s}'+(f' ({p[i]})' if p else ('*' if m['score'].get('et') and i==win else '')),13.2,NAVY,'end',800 if i==win else 400)
        return o
    # bracket ordering traced back from the final
    def feeder(t,s): return next(m for m in BYST[s] if t in (m['team1'],m['team2']))
    cols={'Final':BYST['Final']};chain=['Semi-final','Quarter-final','Round of 16','Round of 32'];prev=BYST['Final']
    for s in chain:
        cur=[feeder(t,s) for m in prev for t in (m['team1'],m['team2'])];cols[s]=cur;prev=cur
    xs=[0,222,444,666,888];H=560;o='';pos={}
    for ci,s in enumerate(['Round of 32','Round of 16','Quarter-final','Semi-final','Final']):
        o+=tx(xs[ci]+98,12,s.upper(),12.5,GREEN,'middle',800)
        for i,m in enumerate(cols[s]):
            y=20+(i+.5)*(H-20)/len(cols[s])-19;pos[(ci,i)]=y
            if ci:
                for k in (0,1):
                    y0=pos[(ci-1,2*i+k)]+19;o+=f'<path d="M{xs[ci-1]+196} {y0}H{xs[ci]-13}V{y+19}H{xs[ci]}" fill="none" stroke="{GREY}" stroke-width="1.3"/>'
            o+=box(xs[ci],y,m,big=s=='Final')
    o+=tx(xs[4]+98,pos[(4,0)]-52,'CHAMPION',12,GOLD,'middle',800)+im('Spain',xs[4]+40,pos[(4,0)]-42,30)+tx(xs[4]+76,pos[(4,0)]-24,'SPAIN',18,NAVY,'start',800)
    o+=tx(xs[4]+98,pos[(4,0)]+100,'THIRD-PLACE MATCH',11,GREEN,'middle',800)+box(xs[4],pos[(4,0)]+108,BYST['Third place'][0])
    h+=panel(16,100,1108,600,'Tournament progression and knockout results (* extra time, brackets = shoot-out)',svg(1084,H,o))
    pod=''.join(f'<div class="pd">{fl(t,44)}<div><small>{a}</small><b>{t}</b></div></div>' for a,t in (('CHAMPION','Spain'),('RUNNER-UP','Argentina'),('THIRD PLACE','England')))
    h+=panel(1134,100,450,110,'Final standings',f'<div class="pods">{pod}</div>')
    srows=[[ 'Group' if s=='Group' else s,len(BYST[s]),dbar(SG[s],SG['Group'],GREEN),f'{SG[s]/len(BYST[s]):.2f}'] for s in STAGE]
    h+=panel(1134,220,450,232,'Stage-by-stage analysis: goals and trend',table(['Stage','Matches','Goals','Per match'],srows,[130,70,140,80],'t6'))
    top=RANK[:4]
    crows=[[f'{fl(t,18)} {t}',dbar(S[t]['GF'],20,GOLD),dbar(S[t]['GA'],20,CORAL),dbar(S[t]['CS'],8,GREEN),f"{S[t]['GF']/S[t]['P']:.2f}",f"{S[t]['WP']:.0f}%"] for t in top]
    h+=panel(1134,458,450,158,'Semi-finalists compared',table(['Team','GF','GA','Clean sheets','GF/match','Win %'],crows,[112,70,70,70,56,46],'t6'))
    stages=[('Group stage','72 matches · 48 teams. Mexico, Argentina and France won all three.'),('Round of 32','Germany and the Netherlands went out on penalties.'),('Round of 16','Norway beat Brazil 2–1; all three hosts were eliminated.'),('Quarter-finals','Spain, France, England and Argentina advanced.'),('Semi-finals','Spain 2–0 France; Argentina 2–1 England.'),('Third place','England 6–4 France.'),('Final','Spain 1–0 Argentina after extra time.')]
    h+=panel(1134,622,450,222,'Round-by-round summary',''.join(f'<div class="rr"><b>{a}</b><span>{b_}</span></div>' for a,b_ in stages))
    h+=panel(16,710,1108,134,'Final tournament insights','<div class="fi"><div><b>Defence won it</b>Spain conceded 1 goal in 8 matches and kept 7 clean sheets.</div><div><b>Attack alone was not enough</b>England and France led with 20 goals, yet finished 3rd and 4th.</div><div><b>A higher-scoring Cup</b>308 goals in 104 matches, 2.96 per match across the expanded format.</div><div><b>Tight at the top</b>Argentina won 7 of 8 and lost only the final, decided in the 106th minute.</div></div>')
    return page(6,h+foot(6,SRC))
