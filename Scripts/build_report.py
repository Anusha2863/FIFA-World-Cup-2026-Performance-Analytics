"""Build the six-page report into build/."""
from model import *
from render import to_pdf
CSS=(ROOT/'Dashboard'/'style.css').read_text(encoding='utf-8')
open(BUILD/'report.html','w',encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><title>FIFA World Cup 2026 – Football Performance Analytics</title><style>{CSS}</style>'+p1()+p2()+p3()+p4()+p5()+p6())

to_pdf(BUILD/'report.html', BUILD/'FIFA_World_Cup.pdf')
print('Built build/FIFA_World_Cup.pdf')
