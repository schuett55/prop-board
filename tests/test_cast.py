"""The family on the Prop of the day card: every move is there for all five, every file is there, no number on the clothes, reactions only for graded picks, and the old drawing steps in when a picture is missing. Made-up data. python tests/test_cast.py"""
import json,os,re,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));s=open(H+'/cast/cast.js').read();p=open(H+'/index.html').read();R=json.loads(s[s.index('/*REG*/')+7:s.index('/*END*/')]);n=bad=0
def ck(w,ok):
  global n,bad;n+=1
  if not ok:bad+=1;print('FAIL',w)
need=['nfl/'+m for m in('throw','catch','run','kick','tackle')]+['nba/'+m for m in('shoot','pass','rebound','catch','dribble')]+['wait','under','win1','win2','loss1','loss2']
ck('five people',sorted(R)==['dale','deb','gene','randy','uncle'])
for c,q in R.items():
  for k in need:ck(f'{c} {k}',k in q)
  for k,d in q.items():
    for e in('.webp','.m.webp'):ck(f'{c} {k}{e}',os.path.getsize(f'{H}/cast/{d["n"]}{e}')>500 if os.path.exists(f'{H}/cast/{d["n"]}{e}') else False)
    ck(f'{c} {k} poses',8<=len(d['d'])<=16 and all(50<=x<=400 for x in d['d']) and len(d['g'])==len(d['d']));ck(f'{c} {k} carries no number','a' not in d and 's' not in d)
b=s[s.index('function pose'):s.index('function wrap')];ck('nothing is written on the shirt','fillText' not in b and 'strokeText' not in b)
ck('no background number',s.count('fillText')==0);ck('fallback has no jersey or background number', 'fillText(o.n' not in p);ck('the featured player number is still read out loud',"featured player number ${esc(e.num)}" in p)
ck('win and loss only when graded',"e.res==='won'?'win':e.res==='lost'?'loss'" in p);ck('no outside address',not re.search(r'https?://',s));ck('old drawing as the fallback','window.PPCast?.wrap' in p and "state==3)return old(t)" in s)
have={f for f in os.listdir(H+'/cast') if f.endswith('.webp')};used={d['n']+e for q in R.values() for d in q.values() for e in('.webp','.m.webp')};ck('no left over files',have==used)
print('CAST TESTS',n,'failed',bad);sys.exit(bool(bad))
