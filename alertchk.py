"""Did the good price alert have anything to say? Reads what the watcher saved and the last lines of one football day. Prints counts only. python alertchk.py 2026-12-28"""
import sys,json,subprocess,zipfile,io,csv,urllib.request,time
from common import unlock
D=sys.argv[1];sh=lambda c:subprocess.run(c,shell=True,capture_output=True).stdout
sh('git fetch -q --depth 1 origin news');S=json.loads(unlock(json.loads(sh('git show FETCH_HEAD:news.json'))))
g=S.get('good');print('RB watcher good:',None if not g else (g.get('d'),'games already buzzed',len(g.get('g',[]))),'| keys',sorted(S)[:20])
sh('git fetch -q --depth 1 origin history');n=[x for x in sh('git ls-tree -r --name-only FETCH_HEAD').decode().split() if x.endswith('.json')];print('RB history files',n[:6])
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(sh('git show FETCH_HEAD:'+n[0])))));R=[r for f in z.namelist() if f.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(f).decode())) if r['date']==D and r['sport']=='nfl']
G={'player_pass_yds','player_pass_attempts','player_pass_completions','player_longest_completion','player_rush_yds','player_rush_attempts','player_rush_longest','player_reception_yds','player_receptions','player_reception_longest','player_rush_reception_yds'}
Q=[r for r in R if r['market'] in G and float(r['books'] or 0)>=3];w=lambda r,s:(float(r['fair']) if s=='o' else 1-float(r['fair']))*float(r['om' if s=='o' else 'um'] or 0)/.5373
U=sorted((round(w(r,'u'),3) for r in Q),reverse=True);O=sorted((round(w(r,'o'),3) for r in Q if r['market']=='player_pass_yds'),reverse=True)
print('RB lines that day',len(R),'full game kinds with 3+ books',len(Q),'flagged good',sum(bool(r.get('gdp')) for r in R),'| under worth, best ten',U[:10],'| passing yards over',O[:3],'| at .97+',sum(x>=.97 for x in U))
