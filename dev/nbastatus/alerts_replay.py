import sys,os;os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here');sys.path[:0]=['/tmp/ns','/tmp'];import io,contextlib,importlib.util
with contextlib.redirect_stdout(io.StringIO()):exec(open('/tmp/truth.py').read().split("R=collections.defaultdict(list)")[0])
def load(d,n):
  s=importlib.util.spec_from_file_location(n,d+'/news.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M);return M
NEW=load('/tmp/ns','nn');OLD=load('/tmp/rel','oo');iso=lambda t:datetime.utcfromtimestamp(t).strftime('%Y-%m-%dT%H:%M:%SZ')
def row(k,L,TT,x):
  e,et,o,ot,rp=at(L,x)
  if not e and not o:return None
  gm=min((z for z in TT if rp<z+4.6*3600),default=None) if rp and o else None
  return dict(player_name=k,status=e or o,status_code=(e or o).lower().replace('-','_'),official_status=o,official_report_at=iso(rp) if rp else None,official_game_at=iso(gm) if gm else None,status_source='espn' if e else 'nba_official',source='espn',status_since=iso(et) if et else None,source_updated_at=iso(et) if et else None,injury_type='Knee')
for slip,name in((0,'he has a line, not in a slip'),(1,'he is in one of our slips')):
  for M,nm in((OLD,'now'),(NEW,'test')):
    K=collections.Counter()
    for k,L in P.items():
      L=sorted(L,key=lambda c:c['changed_at']);TT=sorted(tips.get(L[-1]['team'],()))
      S=M.fresh();S['st']['nba']={};S['src']='league'
      for i,t in enumerate(TT):
        if t<lo or i==0:continue
        d0=datetime.fromtimestamp(t,ET).replace(hour=9,minute=15).timestamp();got=[]
        x=max(TT[i-1]+3600,d0-86400*2)
        while x<t:
          S['rel']={'nba|'+M.key(k):dict(n=k,t='',g='',t0=t,k=['Best 3'] if slip else [])} if x>=d0 else {}
          if d0<=x or not int(x/600)%6:
            p=row(k,L,TT,x);M.api=lambda *a,p=p,**q:dict(players=[p] if p else [dict(player_name='Nobody',status='Out',status_code='out')])
            R=M.reports('nba',S,x) if M is NEW else M.reports('nba');A=M.changes(S,'nba',R,x)
            if M is NEW:A=M.once(S,A,None,x)
            for a in A:got.append((a['c'],x))
          x+=600
        done=(nk(k),t) in play;K['player games']+=1;n=sum(c=='out' for c,_ in got);K['OUT alerts']+=n;K['OUT, but he played']+=bool(n) and done;K['second OUT for the same game']+=max(0,n-1);K['questionable alerts']+=len(got)-n
        e,et,o,ot,rp=at(L,t-60);le=[T(c['changed_at']) for c in L if c['change_type']=='official' and c['new_status']=='Out' and d0<T(c['changed_at'])<t]
        if le and not done:K['league turned him Out that day']+=1;K['  of those, an alert before tip']+=bool(n)
    print(name,'|',nm,dict(K))
