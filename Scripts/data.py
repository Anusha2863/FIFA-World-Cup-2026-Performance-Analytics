"""Load raw data and shared cleaning helpers."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'Data'/'raw'; BUILD=ROOT/'build'; BUILD.mkdir(exist_ok=True)
import json,collections,re,unicodedata
M=json.load(open(RAW/'worldcup-full.json',encoding='utf-8'))['matches']; B=json.load(open(RAW/'worldcup.json',encoding='utf-8'))['matches']
T={t['name']:t for t in json.load(open(RAW/'worldcup.teams.json',encoding='utf-8'))}
STAGE=['Group','Round of 32','Round of 16','Quarter-final','Semi-final','Third place','Final']
def stage(r):
    r=r.lower()
    if 'group' in r or 'first stage' in r: return 'Group'
    if 'bronze' in r: return 'Third place'
    for k,v in (('32','Round of 32'),('16','Round of 16'),('quarter','Quarter-final'),('semi','Semi-final'),('third','Third place')):
        if k in r: return v
    return 'Final'
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if c.isalpha()).lower()
def final(m): s=m['score']; return s.get('et') or s['ft']
