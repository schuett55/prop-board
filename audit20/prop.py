"""Before and after for the engine findings: 1 record money, 2 grading, 7 prop of the day, 8 expected. Runs both engines."""
import sys,json,os,csv,glob,shutil,collections,re,subprocess
sys.path.insert(0,'/home/claude/fx');import run
import pandas as pd
O=run.O
run.C=O+'cache_before28'  # the day's own results are not in yet, like at 2 PM
print('\n== 7 Prop of the day: board at 1:30 PM Central, then the first board after the 2 PM cutoff with his price worse')
E={k:O+f'e_{k}/engine.py' for k in('old','new')};F=sorted(glob.glob(O+'d28/odds-*.json'))
def fresh(n,cache=None):
  w=O+n;shutil.rmtree(w,ignore_errors=True);os.makedirs(w+'/log');json.dump({'games':{}},open(w+'/notes.json','w'));return w
def setp(files,Q,out):  # Q: {(player, market): (over price at every book)}; Underdog pays 0.88 on those overs
  os.makedirs(out,exist_ok=True);o=[]
  for f in files:
    d=json.load(open(f))
    for b in d['bookmakers']:
      for m in b['markets']:
        for x in m['outcomes']:
          q=Q.get((x.get('description'),m['key']))
          if q is None or m.get('period') or x['name'] not in('Over','Under') or m.get('line_type')=='alternate':continue
          if b['key']=='underdog':
            if x['name']=='Over':x['payout_multiplier']=.88
          else:x['price']=q if x['name']=='Over' else -q-25 if q<0 else -q
    g=out+'/'+os.path.basename(f);json.dump(d,open(g,'w'));o.append(g)
  return o
R0=run.go(E['old'],fresh('pick'),'2026-12-28T15:00:00Z',F)
for sp in('nba','nfl'):
  MK={(r['player'],float(r['line'])):r['market'] for r in csv.DictReader(open(glob.glob(O+'pick/log/lines-*.csv')[0])) if r['sport']==sp and '@' not in r['market']}
  C_=[]
  for r in sorted(R0['sports'][sp]['rows'],key=lambda r:-r['n']):
    k=MK.get((r['p'],float(r['l'])))
    if k and r['om'] and not any(r.get(q) for q in('ru','cu','tp','wx','q','pd','td','tm','sk','z','mb')) and r['p'] not in [c[0] for c in C_] and r['l']%1:C_.append((r['p'],k))
  A,B_=C_[:2]
  G1=setp(F,{A:-300,B_:-250},O+'s1');G2=setp(F,{A:-230,B_:-300},O+'s2')
  for k in E:
    w=fresh(f'star_{k}');P=lambda:next((e for e in json.load(open(w+'/log/star.json')) if e['sport']==sp),{});T=[]
    for now,g,out in(('2026-12-28T19:30:00Z',G1,None),('2026-12-28T20:20:00Z',G2,None),('2026-12-28T21:20:00Z',G2,None),('2026-12-28T22:20:00Z',G2,A[0])):
      if out:json.dump({'games':{},sp:{'out':[out],'q':[]}},open(w+'/notes.json','w'))
      run.go(E[k],w,now,g);e=P();T.append(f"{e.get('p')} ({'locked' if e.get('lock') else 'open'})")
    print(sp,'before' if k=='old' else 'after ','| 1:30 PM',T[0],'| 2:20 PM, prices changed',T[1],'| 3:20 PM',T[2],'| ruled out, 4:20 PM',T[3])
