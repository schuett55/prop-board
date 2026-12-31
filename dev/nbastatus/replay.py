import sys;sys.path[:0]=['/tmp/ns','/tmp'];import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('/tmp/truth.py').read().split("R=collections.defaultdict(list)")[0])
import nbastatus as N
iso=lambda t:datetime.utcfromtimestamp(t).strftime('%Y-%m-%dT%H:%M:%SZ')
def old_board(p):
  s=(p.get('official_status') or p.get('status') or '').lower();return '' if s in('probable','available') else 'q' if s in('questionable','doubtful','day-to-day') else 'out'
def old_alert(p):
  c=p['status_code'];return '' if c in('probable','available') else 'q' if c in('questionable','doubtful','day_to_day') else 'out'
print('SAVED LISTS (what each rule says at that moment; games of that evening unknown, so the next game the league names is used)')
for f,m,J,Pl in lists() if 'lists' in globals() else ():pass
from inj import lists
for f,m,J,Pl in lists():
  if not Pl:continue
  A=N.read(Pl,lambda p:None,m);B={};D={}
  for p in Pl:B[p['player_name']]=old_board(p);D[p['player_name']]=old_alert(p)
  print(f0(m),'players',len(A),'| from',dict(collections.Counter(a['by'] or 'nothing' for a in A.values())),'| board and alerts disagree before',sum(B[k]!=D[k] for k in A),'now 0, one rule | board answer changes',dict(collections.Counter(B[k]+'>'+(A[k]['c'] or 'plays') for k in A if B[k]!=A[k]['c'])),'| alert answer changes',dict(collections.Counter(D[k]+'>'+(A[k]['c'] or 'plays') for k in A if D[k]!=A[k]['c'])))
print('\nAGAINST THE BOX SCORES, Dec 19 to 29, players listed by either source')
for name,h in(('20 min before tip',1/3),('1 hour',1),('3 hours',3),('7 hours',7)):
  C_=collections.defaultdict(collections.Counter);W=collections.Counter();by=collections.defaultdict(collections.Counter)
  for k,L in P.items():
    L=sorted(L,key=lambda c:c['changed_at']);tm=L[-1]['team'];TT=sorted(tips.get(tm,()))
    for i,t in enumerate(TT):
      if t<lo or i==0:continue
      x=t-h*3600;e,et,o,ot,rp=at(L,x);gm=max((z for z in TT if rp and z-30*3600<rp<z+4.6*3600),default=None) if rp else None
      if rp:gm=min((z for z in TT if rp<z+4.6*3600),default=None)
      if not e:
        if not(o and gm==t):continue  # the feed drops him when neither lists him now
      p=dict(player_name=k,status=e or o,status_code=(e or o).lower().replace('-','_'),official_status=o if gm else None,official_report_at=iso(rp) if rp else None,official_game_at=iso(gm) if gm else None,status_source='espn' if e else 'nba_official',status_since=iso(et) if et else None,source_updated_at=iso(et) if et else None)
      done=(nk(k),t) in play;W['n']+=1
      a=N.say([p],t,x);by[a['by'],a['word']]['played' if done else 'sat']+=1
      for nm,v in(('board now',old_board(p)),('alerts now',old_alert(p)),('new rule',a['c'])):
        C_[nm]['said out']+=v=='out';C_[nm]['said out, played']+=v=='out' and done;C_[nm]['sat, not called out']+=v!='out' and not done;C_[nm]['sat, called fine']+=v=='' and not done;C_[nm]['played, called fine']+=v=='' and done
  print(name,'player games',W['n']);[print('   ',k,dict(v)) for k,v in C_.items()];print('     by source and word',{' '.join(k):dict(v) for k,v in by.items()})
