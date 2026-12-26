"""Esports, behind the scenes (started Dec 26, 2026). pull: saves every number Underdog posted on finished esports matches, plus Courtside's per-map kill lines, one request a match (Hobby plan, kept about 30 days by PropLine). test: grades the Dota 2 ones with OpenDota and tries a simple projection. The log prints totals only.
Saved locked in the "esports" branch as esp.json: {id: {t, g (game), a, h, r: [[player, bet, book, [[hours before start, number, over price, under price], ...]], ...]}}"""
import os,re,sys,json,gzip,time,collections,random,statistics as st,urllib.request,urllib.parse
from datetime import datetime,timezone,timedelta
from common import api,lock,unlock,LEFT
HERE=os.path.dirname(os.path.abspath(__file__));F=os.environ.get('ESP_STATE','research/esp.json');FLOOR=int(os.environ.get('FLOOR') or 1200)
MK='player_kills_maps_1_2,player_headshots_maps_1_2,player_kills_maps_1_3,player_headshots_maps_1_3,player_kills,player_headshots'
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
def load():return json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else {}
def compact(d):
  t0=T(d['commence_time']);R=[]
  for b in d.get('bookmakers') or []:
    O={}
    for m in b['markets']:
      if (m.get('line_type') or 'main')!='main':continue
      mk=m['key']+(f"@{m['period']}" if m.get('period') else '')
      for o in m['outcomes']:
        if o['name'] not in('Over','Under'):continue
        for s in o.get('snapshots') or []:
          h=(t0-T(s['recorded_at'])).total_seconds()/3600
          if s.get('point') is None or s.get('price') is None or h<-.1:continue
          O.setdefault((re.sub('^None ','',o.get('description') or ''),mk),{}).setdefault((-round(h,2),s['point']),{})[o['name'][0]]=s['price']
    for (p,mk),S in O.items():
      seg=[]
      for (h,pt),x in sorted(S.items()):
        if not seg or seg[-1][1]!=pt:seg.append([-h,pt,x.get('O'),x.get('U')])
        else:
          for i,z in((2,'O'),(3,'U')):
            if z in x:seg[-1][i]=x[z]
      R.append([p,mk,b['key'],seg])
  return dict(t=d['commence_time'],g=d.get('tour') or '',e=d.get('tournament') or '',a=d['away_team'],h=d['home_team'],r=R)
def pull():
  from concurrent.futures import ThreadPoolExecutor
  S=load();now=datetime.now(timezone.utc);I=[i for i,t in json.load(open(HERE+'/espids.json')) if T(t)<now-timedelta(hours=4) and i not in S];n=e=0
  def one(i):
    if LEFT[0] is not None and LEFT[0]<=FLOOR:return i,None
    d=api(f'/sports/esports/events/{i}/odds/history',ok404=True,bookmakers='underdog,courtside',markets=MK,period='all',changes_only='true');return i,compact(d) if d else dict(r=[])
  with ThreadPoolExecutor(6) as P:
    for i,c in P.map(one,I):
      if c is None:continue
      n+=1;e+=not c['r']
      if c['r']:S[i]=c
  os.makedirs(os.path.dirname(F) or '.',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'))
  print(f'Esports matches pulled {n}, empty {e}, saved {len(S)}. Requests left {LEFT[0]}')
nick=lambda s:re.sub('[^a-z0-9]','',(s or '').lower());team=lambda s:re.sub('(team|esports|gaming|club|esport)','',nick(s)) or nick(s)
dec=lambda a:1+(a/100 if a>0 else 100/-a);BEV=1/.5373/1.87
def rows(S):
  for i,g in S.items():
    for p,mk,b,seg in g['r']:
      if b=='underdog':yield i,g,p,mk,seg
def show(n,Q,least=25):
  if len(Q)<least:return
  G=collections.defaultdict(list);[G[q['i']].append(q['y']*q['d']*BEV) for q in Q];v=[(sum(z),len(z)) for z in G.values()];b=sorted((lambda s:sum(z for z,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(400));Q=sorted(Q,key=lambda q:q['t']);c=len(Q)//2;w=lambda z:f"{st.mean(q['y']*q['d']*BEV for q in z):.2f}"
  print(f"{n:46} n {len(Q):4} matches {len(G):3} hit {100*st.mean(q['y'] for q in Q):4.1f} needs {100*st.mean(1/(q['d']*BEV) for q in Q):4.1f} worth {w(Q)} [{b[10]:.2f} to {b[-11]:.2f}] | 1st half {w(Q[:c])} | 2nd half {w(Q[c:])}")
def explorer(q):
  for n in range(3):
    try:return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.opendota.com/api/explorer?sql='+urllib.parse.quote(q),headers={'User-Agent':'prop-board/1.0'}),timeout=120).read())['rows']
    except Exception as x:print('  free Dota site, try',n+1,type(x).__name__);time.sleep(20)
  return []
def test():
  random.seed(7);S=load();C=collections.Counter(g['g'] for g in S.values());B=collections.Counter((g['g'],mk) for i,g,p,mk,seg in rows(S));print('Matches by game',dict(C));print('Underdog bets',{f'{a} {b[7:]}':n for (a,b),n in B.most_common()})
  X=[(g['g'],seg) for i,g,p,mk,seg in rows(S)];print('Numbers posted per bet',round(st.mean(len(s) for _,s in X),2));P=[(1/dec(s[-1][2]),1/dec(s[-1][3])) for _,s in X if s[-1][2] and s[-1][3]];print('Both sides priced',len(P),'of',len(X),'| total book cut',round(st.mean(a+b for a,b in P),3) if P else '')
  cs=[(i,p,mk) for i,g in S.items() for p,mk,b,seg in g['r'] if b=='courtside'];print('Courtside kill lines',len(cs),'on',len({i for i,_,_ in cs}),'matches',dict(collections.Counter(S[i]['g'] for i,_,_ in cs)))
  D={i:g for i,g in S.items() if 'dota' in g['g'].lower()}
  if not D:return print('No Dota matches saved')
  t1=max(T(g['t']) for g in D.values());K=[]
  for m in range(5):  # a month at a time, five months back
    b=int((t1-timedelta(days=30*m)).timestamp())+86400;a=b-30*86400;K+=explorer(f"SELECT m.match_id,m.start_time,m.duration,rt.name rn,dt.name dn,pm.account_id,np.name,pm.kills,pm.player_slot FROM matches m JOIN player_matches pm USING(match_id) LEFT JOIN teams rt ON rt.team_id=m.radiant_team_id LEFT JOIN teams dt ON dt.team_id=m.dire_team_id LEFT JOIN notable_players np ON np.account_id=pm.account_id WHERE m.start_time>={a} AND m.start_time<{b}");time.sleep(2)
  seen=set();M=collections.defaultdict(lambda:dict(p={}));H=collections.defaultdict(list)
  for r in K:
    k=(r['match_id'],r['account_id'],r['player_slot'])
    if k in seen:continue
    seen.add(k);x=M[r['match_id']];s=r['player_slot']<128;x.update(t=r['start_time'],d=r['duration'],r=r['rn'],q=r['dn']);x['p'][nick(r['name']) or str(r['account_id'])]=(r['kills'],s,r['account_id']);H[r['account_id']].append((r['start_time'],r['kills'],team(r['dn'] if s else r['rn'])))
  for v in H.values():v.sort()
  TK=collections.defaultdict(list)  # kills a team gives up per map
  for x in M.values():
    for s,op in((True,x['q']),(False,x['r'])):TK[team(op)].append((x['t'],sum(k for k,z,_ in x['p'].values() if z==s)))
  print('Dota maps on the free site',len(M),'| players',len(H));Q=[];why=collections.Counter()
  for i,g in D.items():
    t=T(g['t']).timestamp();a,h=team(g['a']),team(g['h']);Z=sorted((x for x in M.values() if t-5400<x['t']<t+6*3600 and {team(x['r']),team(x['q'])}=={a,h}),key=lambda x:x['t']);why['match found' if len(Z)>1 else 'match missing']+=1
    if len(Z)<2:continue
    for p,mk,b,seg in g['r']:
      if b!='underdog' or mk!='player_kills_maps_1_2':continue
      v=[x['p'].get(nick(p)) for x in Z[:2]]
      if None in v:why['name differs']+=1;continue
      why['graded']+=1;y=v[0][0]+v[1][0];s=seg[-1];w=[z for z in H[v[0][2]] if z[0]<Z[0]['t']];op=team(Z[0]['q'] if v[0][1] else Z[0]['r']);l20=[k for _,k,_ in w[-20:]];l6=[k for _,k,_ in w[-6:]];ga=[k for tt,k in TK[op] if tt<Z[0]['t']][-20:];al=[k for z in TK.values() for tt,k in z if tt<Z[0]['t']]
      pr=2*st.mean(l20) if len(l20)>=10 else None;adj=pr*(st.mean(ga)/st.mean(al))**.5 if pr and len(ga)>=8 and al else None
      for sd,px,hit in(('o',s[2],y>s[1]),('u',s[3],y<s[1])):
        if px:Q.append(dict(i=i,t=t,s=sd,d=dec(px),y=int(hit),l=s[1],pr=pr,adj=adj,l6=2*st.mean(l6) if len(l6)>=5 else None,mv=seg[-1][1]-seg[0][1],first=seg[0][1],a=y))
  print('Dota grading',dict(why));o=[q for q in Q if q['s']=='o'];u=[q for q in Q if q['s']=='u'];show('all overs',o);show('all unders',u)
  if o:
    k=[q for q in o if q['pr']];print('Average miss, kills: line',round(st.mean(abs(q['a']-q['l']) for q in k),2),'his last 20',round(st.mean(abs(q['a']-q['pr']) for q in k),2),'| with opponent',round(st.mean(abs(q['a']-(q['adj'] or q['pr'])) for q in k),2),'| actual minus line',round(st.mean(q['a']-q['l'] for q in k),2))
  for nm,ky in(('last 20 maps','pr'),('last 20 with opponent','adj'),('last 6 maps','l6')):
    for c in(1.05,1.1,1.2):show(f'over, {nm} {int(100*c-100+.5)}%+ above line',[q for q in o if q[ky] and q[ky]>=c*q['l']]);show(f'under, {nm} {int(100*c-100+.5)}%+ below line',[q for q in u if q[ky] and q[ky]<=q['l']/c])
  for a,b in((0,9),(9,13),(13,99)):show(f'overs, line {a} to {b}',[q for q in o if a<=q['l']<b]);show(f'unders, line {a} to {b}',[q for q in u if a<=q['l']<b])
  show('overs after Underdog raised it',[q for q in o if q['mv']>0]);show('overs after a drop',[q for q in o if q['mv']<0]);show('unders after a raise',[q for q in u if q['mv']>0]);show('unders after a drop',[q for q in u if q['mv']<0])
# --- Courtside keeps moving each player's kill line while a map is played, so its last line is close to what he finished with. Checked by hand on magic against fnatic, Dec 18, 2026: 64, 71 and 56 against 65, 69 and 55 real kills over four maps.
CF=os.environ.get('CS_STATE','research/cs.json')
imp=lambda a:100/(a+100) if a>0 else -a/(100-a)
def kills(d):  # {map: {player: [line before the match, over chance, kills at the end, minutes the last line was from the first]}}
  t0=T(d['commence_time']);P=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(list)))
  for b in d.get('bookmakers') or []:
    for m in b['markets']:
      if m['key']!='player_kills' or m.get('period') not in('map1','map2','map3'):continue
      for o in m['outcomes']:
        if o['name'] not in('Over','Under'):continue
        for s in o.get('snapshots') or []:
          if s.get('point') is not None and s.get('price') is not None:P[m['period'],re.sub(' Kills [0-9.]+$','',o.get('description') or '')][s['point']][o['name'][0]].append(((T(s['recorded_at'])-t0).total_seconds()/60,s['price']))
  out={}
  end={k:max(h for x in L.values() for v in x.values() for h,_ in v) for k,L in P.items()}
  for (mp,p),L in P.items():
    def near(hi,back):  # the line closest to even that was up at that moment
      c=[]
      for pt,x in L.items():
        a=[z for z in x['O'] if hi-back<=z[0]<=hi];u=[z for z in x['U'] if hi-back<=z[0]<=hi]
        if a and u:q=imp(a[-1][1])/(imp(a[-1][1])+imp(u[-1][1]));c.append((abs(q-.5),-a[-1][0],pt,q))
        elif a and back<9:q=imp(a[-1][1])/1.07;c.append((abs(q-.5)+.05,-a[-1][0],pt,q))
      return min(c)[2:] if c else None
    for x in L.values():
      for v in x.values():v.sort()
    pre=near(0,1e6);fin=near(end[mp,p],4);first=min(h for x in L.values() for v in x.values() for h,_ in v)
    if fin and end[mp,p]>15:out.setdefault(mp,{})[p]=[pre and pre[0],pre and round(pre[1],3),round(fin[0]+(fin[1]-.5)*1.5,2),round(end[mp,p],1)]
  return out
def cs():
  from concurrent.futures import ThreadPoolExecutor
  S=load();C=json.loads(gzip.decompress(unlock(json.load(open(CF))))) if os.path.exists(CF) else {};I=[i for i,g in S.items() if i not in C and any(b=='courtside' for _,_,b,_ in g['r'])]
  def one(i):
    if LEFT[0] is not None and LEFT[0]<=FLOOR:return i,None
    d=api(f'/sports/esports/events/{i}/odds/history',ok404=True,bookmakers='courtside',markets='player_kills',period='all',changes_only='true');return i,kills(d) if d else {}
  with ThreadPoolExecutor(5) as P:
    for i,c in P.map(one,I):
      if c is not None:C[i]=c
  json.dump(lock(gzip.compress(json.dumps(C,separators=(',',':')).encode())),open(CF,'w'));print('Courtside matches saved',len(C),'with kills on both maps',sum('map1' in c and 'map2' in c for c in C.values()),'| Requests left',LEFT[0])
def cstest():
  random.seed(7);S=load();C=json.loads(gzip.decompress(unlock(json.load(open(CF)))));N=st.NormalDist(0,1.5);Q=[];why=collections.Counter()
  for i,c in C.items():
    g=S[i];hs=any(mk.startswith('player_headshots') for _,mk,_,_ in g['r']);M=[{nick(p):v for p,v in (c.get(m) or {}).items()} for m in('map1','map2')]
    for p,mk,b,seg in g['r']:
      if b!='underdog' or mk!='player_kills_maps_1_2':continue
      a,z=M[0].get(nick(p)),M[1].get(nick(p))
      if not a or not z:why['no end line']+=1;continue
      why['graded']+=1;s=seg[-1];k=a[2]+z[2];up=N.cdf(k-s[1]);pre=a[0]+z[0]+(a[1]-.5)*10+(z[1]-.5)*10 if a[0] and z[0] else None  # his kills swing about 4 a map, so each point of chance is worth a tenth of a kill
      for sd,px,y in(('o',s[2],up),('u',s[3],1-up)):
        if px:Q.append(dict(i=i,t=T(g['t']).timestamp(),s=sd,d=dec(px),y=y,l=s[1],pre=pre,k=k,mv=s[1]-seg[0][1],cs=hs,n=len(seg)))
  o=[q for q in Q if q['s']=='o'];u=[q for q in Q if q['s']=='u'];print('Graded from live lines',dict(why),'matches',len({q['i'] for q in Q}),'CS2',len({q['i'] for q in Q if q['cs']}))
  if not o:return
  print('Kills minus Underdog line: average',round(st.mean(q['k']-q['l'] for q in o),2),'usual miss',round(st.mean(abs(q['k']-q['l']) for q in o),2));k=[q for q in o if q['pre']];print('With Courtside before the match',len(k),': Courtside misses by',round(st.mean(abs(q['k']-q['pre']) for q in k),2),'Underdog',round(st.mean(abs(q['k']-q['l']) for q in k),2),'| Courtside minus Underdog',round(st.mean(q['pre']-q['l'] for q in k),2))
  show('all overs',o);show('all unders',u);show('CS2 overs',[q for q in o if q['cs']]);show('CS2 unders',[q for q in u if q['cs']]);show('other games overs',[q for q in o if not q['cs']]);show('other games unders',[q for q in u if not q['cs']])
  for c in(.5,1,1.5,2,3):show(f'Courtside {c}+ kills higher: over',[q for q in o if q['pre'] and q['pre']-q['l']>=c]);show(f'Courtside {c}+ kills lower: under',[q for q in u if q['pre'] and q['l']-q['pre']>=c])
  for c in(1,2):show(f'Courtside {c}+ higher, 1.8x or better: over',[q for q in o if q['pre'] and q['pre']-q['l']>=c and q['d']>=1.8]);show(f'Courtside {c}+ lower, 1.8x or better: under',[q for q in u if q['pre'] and q['l']-q['pre']>=c and q['d']>=1.8])
  for a,b in((0,22),(22,26),(26,30),(30,34),(34,99)):show(f'overs, line {a} to {b}',[q for q in o if a<=q['l']<b]);show(f'unders, line {a} to {b}',[q for q in u if a<=q['l']<b])
  show('overs after Underdog raised it',[q for q in o if q['mv']>0]);show('overs after a drop',[q for q in o if q['mv']<0]);show('unders after a raise',[q for q in u if q['mv']>0]);show('unders after a drop',[q for q in u if q['mv']<0])
if __name__=='__main__':(pull if 'pull' in sys.argv else cs if 'cs' in sys.argv else test)()
if __name__=='__main__' and len(sys.argv)<2 and os.path.exists(CF):cstest()
