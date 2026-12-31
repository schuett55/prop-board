"""Phone alerts for the day: players ruled out, NFL inactives, and small early lines. No AI involved.
Runs next to the hourly board. Asks PropLine for the injury list every 10 minutes in the 4 hours before a game (every 30 earlier), and for NFL inactives in the last 100 minutes.
The public log only ever shows counts, never names."""
import os,re,json,time,subprocess,shutil,urllib.request,statistics as st
from datetime import datetime
from zoneinfo import ZoneInfo
from common import BOOKS,LEFT,SP,api,lock,unlock
from live import key
import alerts,nbastatus,injlog,quotelog
CT=ZoneInfo('America/Chicago');REPO=os.environ.get('GITHUB_REPOSITORY','schuett55/prop-board');BOARD=os.environ.get('BOARD_URL','https://schuett55.github.io/prop-board/board.json')
KEYFILE=os.environ.get('ALERT_KEY','/tmp/a/alerts.json');SAVED=os.environ.get('NEWS_STATE','/tmp/n/news.json');LONG={'nfl':'the Hail Mary','nba':'the Buzzer Beater'};SPORT={v:k for k,v in SP.items()}
STOP=time.time()+float(os.environ.get('NEWS_HOURS','5.3'))*3600;ts=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp();when=lambda t:datetime.fromtimestamp(t,CT).strftime('%-I:%M %p' if datetime.fromtimestamp(t,CT).date()==datetime.now(CT).date() else '%a %-I:%M %p')+' CT'
NAME=dict(player_pass_yds='pass yards',player_rush_yds='rush yards',player_reception_yds='receiving yards',player_receptions='catches',player_pass_attempts='pass attempts',player_pass_completions='completions',player_longest_completion='longest completion',player_rush_attempts='rush attempts',player_rush_longest='longest rush',player_rush_reception_yds='rush + rec yards',player_reception_longest='longest reception',player_kicking_points='kicking points',player_field_goals_made='field goals',player_solo_tackles='solo tackles',player_tackles_assists='tackles + assists')
MKS=','.join(NAME);LOWS={a+b for a in list(NAME)[:4] for b in('','@q1','@h1')}|set(NAME)  # same bets as LOWS in engine.py; the numbers behind the rules are above low() there
def fresh():return dict(st={},rel={},ina=[],early='',redo=0)
def load():
  try:return {**fresh(),**json.loads(unlock(json.load(open(SAVED))))}
  except FileNotFoundError:return fresh()
def save(S):  # locked, on its own branch, so the next run knows what was already sent
  url=os.environ.get('NEWS_PUSH');d=os.path.dirname(SAVED);os.makedirs(d,exist_ok=True);json.dump(lock(json.dumps(S).encode()),open(SAVED,'w'))
  if not url:return
  shutil.rmtree(d+'/.git',ignore_errors=True);g=lambda *a:subprocess.run(['git','-C',d,'-c','user.name=board','-c','user.email=board@users.noreply.github.com',*a],check=True,capture_output=True,timeout=90)
  try:g('init','-q','-b','news');g('add','news.json');g('commit','-qm','Alert notes');g('push','-qf',url,'news')
  except Exception as e:print('could not save this time:',type(e).__name__)  # never print the address, it holds a token
def board(old=None):
  try:
    x=json.loads(urllib.request.urlopen(urllib.request.Request(BOARD+f'?{int(time.time())}',headers={'User-Agent':'prop-board/1.0'}),timeout=60).read())
    return old if old and x['iv']==old['iv'] else dict(json.loads(unlock(x)),iv=x['iv'],at=x.get('at'))
  except Exception as e:print('board not read:',type(e).__name__);return old
def main_(sp,z):return f'Overs + unders {z-600}' if z>600 else f'Overs only {z}' if sp=='nba' else f'Best {z}'  # the two kinds of NBA main slip, 603 to 605 are the ones with unders
def learn(S,B,now):  # who matters: everyone with a line today, and which of today's slips he is in. He stays known after his lines come down.
  for sp,D in B['sports'].items():
    G={g['k']:g for g in D['games']};P={}
    for s in D['rec']['slips']:
      if not s['res']:
        for l in s['legs']:P.setdefault(key(l[0]),set()).add(main_(sp,s['z']) if s['z']>600 or s['z']<9 else 'Game story' if s['z']>400 else 'Game + Players' if s['z']>200 else 'Price + Hot' if s['z']>100 else LONG[sp])
    for r in D['rows']:
      g=G.get(r['g'])
      if g and not r.get('tm') and ts(g['t'])>now:S['rel'][sp+'|'+key(r['p'])]=dict(n=r['p'],t=r['t'],g=g['n'],t0=ts(g['t']),k=sorted(P.get(key(r['p']),[])))
  # PrizePicks: which of its slips he is in, and players only it has a line on. Those alerts go to PP_PHONES only
  for sp,D in ((B.get('pp') or {}).get('sports') or {}).items():
    G={g['k']:g for g in D['games']};P={}
    for s in D['rec']['slips']:
      if not s['res']:
        for l in s['legs']:P.setdefault(key(l[0]),set()).add(main_(sp,s['z']) if s['z']>600 or s['z']<9 else 'Price + Hot' if s['z']>100 else LONG[sp])
    for r in D['rows']:
      g=G.get(r['g']);i=sp+'|'+key(r['p'])
      if g and ts(g['t'])>now:S['rel'].setdefault(i,dict(n=r['p'],t=r['t'],g=g['n'],t0=ts(g['t']),k=[],po=1))['pk']=sorted(P.get(key(r['p']),[]))
  S['rel']={k:v for k,v in S['rel'].items() if v['t0']>now}
KEEP={x.lower():x for x in 'ACL MCL PCL LCL UCL AC SI SC TFCC CMC MCP MRI GI COVID Achilles Jones Lisfranc Bennett Baker'.split()}
def soft(o):  # sentence case that keeps IT, ACL, MCL, L5 and names like Achilles as they are written
  loud=o.isupper() and len(o)>5
  def w(m):
    x=m[0]
    if x.lower() in KEEP:return KEEP[x.lower()]
    if any(c.isdigit() for c in x) or not loud and len(x)>1 and x.isupper():return x
    return x.lower()
  o=re.sub(r"[A-Za-z0-9']+",w,o);o=re.sub(r"\bit(?=[ -]?band)",'IT',o,flags=re.I);o=re.sub(r' - |(?<=\w)- ',', ',o);o=re.sub(r'/ ',', ',o);return o[:1].upper()+o[1:]
def why(p):
  o=p.get('official_reason') or ''
  if o.startswith('G League'):return 'G League'
  o=o.split(' - ',1)[-1].split(' / ')[0].replace(';','').strip() or p.get('injury_type') or ''
  return soft(o) if o else ''
SAID={'out':'OUT','injured reserve':'OUT','questionable':'QUESTIONABLE','doubtful':'DOUBTFUL','day-to-day':'DAY-TO-DAY','probable':'PROBABLE','available':'AVAILABLE'}
def said(p):  # (the status as reported, what to add). Words only: who gets a buzz and when still goes by status_code in reports(). ESPN's list and the league's own report can disagree, then both are named (Dec 30, 2026)
  a=(p.get('status') or '').strip();b=(p.get('official_status') or '').strip();x=SAID.get(a.lower());y=SAID.get(b.lower());src='ESPN' if 'espn' in (p.get('status_source') or p.get('source') or '').lower() else 'One list'
  ir=' On injured reserve.' if a.lower()=='injured reserve' else ''
  if y and (not x or x==y or (x,y)==('DAY-TO-DAY','QUESTIONABLE')):return y,ir
  if not x:return 'STATUS UNCLEAR',f' Listed as {a}.' if a else ' The list gives no status.'
  if not y:return x,ir
  return ('OUT (league report)',f' {src} says {a.lower()}.') if y=='OUT' else (f'{x} ({src})',f" The league report says {b.lower()}.")
def reason(p,lg):  # words only, and never an error
  p={k:v if isinstance(v,str) else '' for k,v in p.items()};return why(p if lg else dict(p,official_reason=''))
def league(d,S,now):  # the NBA half of reports(). The status, its source and when that source published it
  R={}
  for n,a in nbastatus.read(d['players'],lambda p:(S['rel'].get('nba|'+key(p['player_name'])) or {}).get('t0'),now).items():
    if not a['c']:continue
    w='OUT' if a['c']=='out' else a['word'].upper();src=f" League report, {when(a['pub'])}."+(f" ESPN still says {a['other']}." if a['other'] else '') if a['by']=='league' else (f" From ESPN, after the last league report said {a['other']}." if a['other'] else ' From ESPN. No league report for this game yet.')
    R[key(n)]=[a['c'],reason(a['p'],a['by']=='league'),'' if a['by']=='league' or (nbastatus.ts(a['p'].get('status_since')) or 9e99)>now+60 else a['p']['status_since'],w if a['by']=='league' else w+' (ESPN)',src]
  return R
def once(S,A,B,now):  # NBA: one buzz per player, game and status. A second OUT only when a board made after the first one had him back in a slip
  T={k:v for k,v in (S.get('told') or {}).items() if v[0]>now};K=[];In={key(l[0]) for D in((B or {}).get('sports'),((B or {}).get('pp') or {}).get('sports')) for z in (D or {}).values() for s in z['rec']['slips'] if not s['res'] for l in s['legs']}
  for a in A:
    if a['sp']=='nba':
      w=T.get(a['key'])
      if w and w[0]==a['t0'] and (w[1]==a['c']=='q' or w[1]=='out' and not (a['key'] in In and made(B)>w[2])):continue
      T[a['key']]=[a['t0'],a['c'],now]
    K.append(a)
  if T or 'told' in S:S['told']=T
  return K
def reports(sp,S=None,now=None):  # {name: [out or q, why, since, the status in words, what to add]}
  t_=time.time();d=api(f'/sports/{SPORT[sp]}/injuries');injlog.saw(sp,d,t_)
  if not d or not d.get('players'):return None
  if sp=='nba':return league(d,S or fresh(),now or time.time())
  R={}
  for p in d['players']:
    c=(p.get('status_code') or '').lower()
    if c in('probable','available'):continue
    R[key(p['player_name'])]=['q' if c in('questionable','doubtful','day_to_day') else 'out',why(p),p.get('status_since') or '',*said(p)]
  return R
def changes(S,sp,R,now):  # injury list: what is new since the last look. The very first look only takes notes.
  was=S['st'].get(sp);A=[]
  if sp=='nba' and S.get('src')!='league':was=None;S['src']='league'  # the first look under the new rule only takes notes, so nobody gets old news twice
  for k,(c,y,since,*sd) in (R.items() if was is not None else ()):
    m=S['rel'].get(sp+'|'+k);o=was.get(k)
    if not m or o==c or (o=='out' and c=='q') or (since and now-(nbastatus.ts(since) or now)>30*3600):continue
    if c=='out' or m['k'] or m.get('pk'):A.append(dict(m,c=c,y=y,key=k,sp=sp,sd=sd))
  S['st'][sp]={k:v[0] for k,v in R.items()}
  if sp=='nfl':S['st'][sp].update({x.split('|')[1]:'out' for x in S['ina']})
  return A
def inactives(S,now):  # today's official NFL inactives, each game counted once
  day=str(datetime.fromtimestamp(now,ZoneInfo('America/New_York')).date());X=set();A=[];st=S['st'].setdefault('nfl',{})
  for g in (api('/sports/football_nfl/lineups') or {}).get('games',[]):
    if g['game_date']!=day:continue
    for t in g['teams']:
      for p in t['players'] if t['status']=='confirmed' else ():
        if p['role']!='inactive':continue
        k=key(p['player_name']);x=f"{g['event_id']}|{k}";X.add(x);m=S['rel'].get('nfl|'+k)
        if m and x not in S['ina'] and st.get(k)!='out':A.append(dict(m,c='out',y='Officially inactive',key=k,sp='nfl',sd=['OUT','']))
        st[k]='out'
  if X:S['ina']=sorted(X)
  return A
def start(now):  # ask GitHub for a fresh board. True only when it took the request
  tok=os.environ.get('GH_TOKEN')
  if not tok:return False
  try:urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/repos/{REPO}/actions/workflows/refresh.yml/dispatches',data=b'{"ref":"main"}',method='POST',headers={'Authorization':'Bearer '+tok,'Accept':'application/vnd.github+json','User-Agent':'prop-board'}),timeout=30);return True
  except Exception as e:print('no fresh board this time:',type(e).__name__);return False
def redo(S,now,news=None):  # a fresh board because of news, at most every 25 minutes. When it is too soon it is remembered and asked for as soon as it can be, it used to be dropped. want: when the news came. A retry never moves it (Audit 21 review)
  if LEFT[0] is not None and LEFT[0]<120:return False
  S['want']=news or now  # let go in later(), once a board made after the news is up
  if now-S['redo']<1500 or not start(now):return False
  S['redo']=now;return True
def later(S,B,now):  # the board that had to wait. Not needed any more when a board made after the news is up
  w=S.get('want') or 0
  if not w:return False
  if B and B.get('at') and ts(B['at'])>w:S['want']=0;return False
  return redo(S,now,w)
def priced(B,g):  # when the prices of this game were last seen. at is only when the board was built, and a board built now can hold old prices (Audit 21 review)
  return min(made(B),ts(g.get('pa') or B.get('asof') or '1970-01-01T00:00:00Z'))
def made(B):  # when the board that is up was built. asof is only when Underdog last changed a price
  return ts(B['at']) if B and B.get('at') else 0
def tell(S,A,now,B=None):
  inn=lambda Z:{key(l[0]) for D in Z.values() for s in D['rec']['slips'] if not s['res'] for l in s['legs']}
  live=inn((B or {'sports':{}})['sports']);plive=inn(((B or {}).get('pp') or {}).get('sports') or {});PH=alerts.ppphones()
  picks=[a for a in A if a['k']];pp=[a for a in A if a.get('pk') and not a['k']];rest=[a for a in A if not a['k'] and a['c']=='out' and not a.get('po')];again=bool([a for a in picks+pp if a['c']=='out' and a['key'] in live|plive]) and redo(S,now);n=0
  st=lambda a:(a.get('sd') or ['OUT' if a['c']=='out' else 'QUESTIONABLE',''])[0];ad=lambda a:(a.get('sd') or ['',''])[1]
  ln=lambda a:f"{a['g']}, {when(a['t0'])}. "+(f"Reason: {a['y']}." if a['y'] else 'No reason listed.')+ad(a)
  low1=lambda y:y if y[:3].upper()==y[:3] and y or y.split(' ')[0] in KEEP.values() or y.startswith('G League') else y[:1].lower()+y[1:]
  up=f", updated {when(made(B))}," if made(B) else ''
  def slot(a,where,now_in,seen):  # only what is known for sure: which slip, whether the board that is up still has him, and whether GitHub took the request
    if not seen:return f" He was in our {where}. Check the app before you play it."
    if a['key'] not in now_in:return f" He was in our {where}. The board that is up{up} doesn't have him in a slip."
    return f" He's in our {where}."+(' A fresh board was requested.' if a['c']=='out' and again else '')+' Check the app before you play it.'
  for a in picks:
    alerts.send(KEYFILE,f"{a['n']}: {st(a)}",ln(a)+slot(a,' and '.join(a['k'][:2]).replace('the ',''),live,bool(B)),a['key'],'./?go=picks&b=ud&s='+a['sp']);n+=1
  for a in pp if PH else ():
    alerts.send(KEYFILE,f"{a['n']}: {st(a)}",ln(a)+slot(a,'PrizePicks '+' and '.join(a['pk'][:2]).replace('the ',''),plive,bool((B or {}).get('pp'))),'pp'+a['key'],'./?go=picks&b=pp&s='+a['sp'],only=PH);n+=1
  not_={1,2,3,4}-PH if PH and rest and all(a in pp for a in rest) else None  # that phone just got the PrizePicks one
  if len(rest)==1:alerts.send(KEYFILE,f"{rest[0]['n']}: {st(rest[0])}",ln(rest[0]),rest[0]['key'],'./?go=injuries&s='+rest[0]['sp'],only=not_);n+=1
  elif rest:  # one line a game
    J={}
    for a in rest[:8]:J.setdefault((a['g'],a['t0']),[]).append(f"{a['n']} ({', '.join(x for x in ('' if st(a)=='OUT' else st(a).replace(' (ESPN)',' per ESPN'),low1(a['y'])) if x)})".replace(' ()',''))
    alerts.send(KEYFILE,f'{len(rest)} players OUT' if all(st(a)=='OUT' for a in rest) else f'{len(rest)} injury updates','\n'.join(f"{g}, {when(t)}: {', '.join(v)}" for (g,t),v in J.items())+(f'\nand {len(rest)-8} more' if len(rest)>8 else ''),'outs'+str(int(now)),'./?go=injuries&s='+rest[0]['sp'],only=not_);n+=1
  return n
def early(S,B,now):  # only the two kinds that beat Underdog's price in testing (Dec 26, 2026): Underdog looks low, and 1st quarter over .5 catches for a player who usually has one: buzz for ones not sent yet today, or sent and since dropped to a lower number. 3 buzzes a day at most.
  d=datetime.fromtimestamp(now,CT).date();E=S['early']
  if datetime.fromtimestamp(now,CT).hour<8 or not B.get('asof') or datetime.fromtimestamp(ts(B['asof']),CT).date()!=d:return 0
  if not isinstance(E,dict):E=dict(d=E,n=1,sent={})  # notes from before Dec 25, 2026 only held the day
  if E['d']!=str(d):E=dict(d=str(d),n=0,sent={})
  S['early']=E
  if E['n']>=3 or now-made(B)>1800:return 0  # these move in minutes, so never from a board over 30 minutes old
  D=B['sports']['nfl'];G={g['k'] for g in D['games'] if ts(g['t'])>now and datetime.fromtimestamp(ts(g['t']),CT).date()==d and now-priced(B,g)<=1800};k=lambda r:key(r['p'])+'|'+r['m']
  R=sorted((r for r in D['rows'] if (r.get('lo') or r.get('sm') and r.get('uc')) and r['om'] and r['g'] in G and r['l']<E['sent'].get(k(r),1e9)),key=lambda r:-r['f']*r['om'])
  if not R:return 0
  R.sort(key=lambda r:not r.get('lo'));n=len(R);E['n']+=1;E['sent'].update({k(r):r['l'] for r in R})
  lo=sum(bool(r.get('lo')) for r in R);w=lambda r:f"{r['p']} over {r['l']:g} {r['m'][:2]+r['m'][2:].lower()}"+(f" (books near {r['lo'][0]:g})" if r.get('lo') else '')
  alerts.send(KEYFILE,f"{n} lower number{'s' if n>1 else ''} on Underdog" if lo==n else f"{n} early line{'s' if n>1 else ''} to review",'; '.join(map(w,R[:3]))+(f'; and {n-3} more' if n>3 else '')+'.'+(" A lower number isn't always a good price, so check what it pays." if lo else ' These are 1st quarter lines. Check the number and what it pays.')+' They move fast.','early','./?go=low&b=ud&s=nfl');return 1
def good(S,B,now):  # good prices on either side, once per group of games, about 30 minutes before kickoff (was up to 90 until Dec 28, 2026, base4.py), so after the inactives (his yes, Dec 28, 2026; buzz.py). gdp comes from goodp() in engine.py. No daily cap needed: a Sunday has 3 or 4 kickoff times
  d=str(datetime.fromtimestamp(now,CT).date());E=S.get('good') or {}
  if E.get('d')!=d:E=dict(d=d,g=[])
  S['good']=E;D=B['sports']['nfl'];G={g['k']:ts(g['t']) for g in D['games'] if 900<=ts(g['t'])-now<=5400 and g['k'] not in E['g'] and now-priced(B,g)<=1500}
  if not G or not made(B):return 0
  t0=min(G.values());w=t0-now
  if w>2040:return 0  # about 30 minutes out, on the board checks() asked for. Prices over 25 minutes old are never sent, no alert is better than a stale one (Dec 30, 2026, outside audit 20)
  G={k:t for k,t in G.items() if t-t0<=3000}  # games kicking off soon after go in the same buzz
  R=sorted((r for r in D['rows'] if r.get('gdp') and r['g'] in G and S['st'].get('nfl',{}).get(key(r['p']))!='out'),key=lambda r:(not r.get('gdm'),not r.get('gds'),-((1-r['f'])*r['um'] if r['gdp']=='u' else r['f']*r['om'])));P={};[P.setdefault(key(r['p']),r) for r in R];R=list(P.values())
  if not R:return 0
  hd=sum(bool(r.get('gds') and r.get('gdm')) for r in R);E['g']+=sorted(G);n=len(R);alerts.send(KEYFILE,'Kickoff picks to review',f"{n} close to a fair price"+(f", {hd} held {'their' if hd>1 else 'its'} price" if hd else '')+': '+'; '.join(f"{r['p']} {'under' if r['gdp']=='u' else 'over'} {r['l']:g} {r['m'].lower()}" for r in R[:3])+(f'; and {n-3} more' if n>3 else '')+f". First game {when(min(G.values()))}. Check the number and price first.",'good','./?go=good&b=ud&s=nfl');return 1
def gaps(S,L,O,now):  # O: every NFL game's odds. Returns lines where Underdog just fell out of step. L keeps the last look, in memory only.
  F=[]
  for d in O:
    t0=ts(d['commence_time'])
    if not 60<t0-now<48*3600:continue
    U={};K={}
    for b in d.get('bookmakers') or []:
      if b.get('last_update') and now-ts(b['last_update'])>1800:continue  # prices nobody has seen for 30 minutes cannot show that Underdog is behind
      for m in b['markets']:
        mk=m['key']+(f"@{m['period']}" if m.get('period') else '')
        if m.get('suspended_at') or mk not in LOWS or (m.get('line_type') or 'main')!='main':continue
        G={}
        for o in m['outcomes']:
          if o['name'] in('Over','Under') and o.get('point') is not None:G.setdefault((o.get('description') or '',o['point']),{})[o['name']]=o
        for (p,pt),x in G.items():
          if b['key']=='underdog':
            if (x.get('Over') or {}).get('payout_multiplier') and pt<U.get((key(p),mk),(1e9,))[0]:U[key(p),mk]=(pt,p)
          elif len(x)==2:
            a,z=[(lambda q:100/(q+100) if q>0 else -q/(100-q))(x[y]['price']) for y in('Over','Under')]
            if 1<=a+z<1.25 and abs(a/(a+z)-.5)<=.1:K.setdefault((key(p),mk),{}).setdefault(b['key'],[]).append((abs(a/(a+z)-.5),pt))
    for k,(pt,p) in U.items():
      N=[min(v)[1] for v in K.get(k,{}).values()];i=f"{d['id']}|{k[0]}|{k[1]}";was=L.get(i);z=st.median(N) if N else 0;L[i]=(pt,z);e='@' in k[1]
      if not N or min(N)<=pt or S['st'].get('nfl',{}).get(k[0]):continue
      if e and z-pt>=.3*max(1,z):y=1
      elif not e and len(N)>=3 and z-pt>=.1*max(1,z) and (t0-now<3*3600 or (was and was[0]==pt and was[1]<z and was[1]-pt<.1*max(1,was[1]))):y=2  # the sportsbooks went up and Underdog has not followed, or it is the last 3 hours
      else:continue
      F.append(dict(i=i,p=p,mk=k[1],l=pt,z=z,n=len(N),y=y,g=(z-pt)/max(1,z)))
  return F
def checks(S,B,now):  # asks for a fresh football board about 80 and 40 minutes before each kickoff, so the good prices are current and engine.py can tell which held. True while one is on its way. Its own clock (kick) since Dec 30, 2026 (outside audit 20): it shared redo()'s 25 minutes, so a scratch 46 to 51 minutes out could cost the 40 minute board
  T=[ts(g['t']) for g in B['sports']['nfl']['games'] if ts(g['t'])>now+900 and g['k'] not in (S.get('good') or {}).get('g',[])]
  if not T or not made(B):return False
  t0=min(T);w=(t0-now)/60;bm=(t0-made(B))/60  # minutes to kickoff now, and when the board was made
  slot='a' if 66<=w<=84 and bm>100 else 'b' if 22<=w<=42 and bm>45 else ''
  if not slot:return False
  K=S.get('kick') or {};k=f'{int(t0)}{slot}';n,at=K.get(k,[0,0])
  if n<3 and now-at>=300 and (LEFT[0] is None or LEFT[0]>=60) and start(now):S['kick']={**{a:v for a,v in K.items() if int(a[:-1])>now-86400},k:[n+1,now]}  # a build takes about a minute. If none is up after 5, ask again, 3 times at most
  return True
def hourly(S,B,now):  # GitHub starts the hourly board 30 to 45 minutes late and some hours never (his yes, Dec 29, 2026), so this asks for one when the board is 55 minutes old, or 30 in the last 3 hours before a game. Its own clock (hr), so it never uses up the 25 minutes in redo(). Leaves the 80 and 40 minute boards before a football kickoff to checks()
  left=LEFT[0]
  if not B or not B.get('at') or now-S.get('hr',0)<1200:return False
  T={sp:[ts(g['t'])-now for g in D['games'] if ts(g['t'])>now] for sp,D in B['sports'].items()};al=sum(T.values(),[]);near=bool(al) and min(al)<=3*3600
  if not al and datetime.fromtimestamp(now,CT).hour>=12 or any(1500<t<6000 for t in T.get('nfl',[])):return False  # every game has started, or a kickoff is 25 to 100 minutes away
  if left is not None and left<(1500 if near else 800):near=False
  if left is not None and left<800 or now-ts(B['at'])<(1800 if near else 3300):return False
  if start(now):S['hr']=now;return True
  return False
def newface(S,B,O,now):  # a player Underdog just put up for a game in the next 12 hours who is not on the board yet, like a backup after the starter is ruled out: ask for a fresh board
  D=B['sports']['nfl'];have={key(r['p']) for r in D['rows']};day=str(datetime.fromtimestamp(now,CT).date());A=S.get('faces') or {}
  if A.get('d')!=day:A=dict(d=day,n=[])
  S['faces']=A;M=set()
  for d in O:
    if not 300<ts(d['commence_time'])-now<12*3600:continue
    P={}
    for b in d.get('bookmakers') or []:
      for m in b['markets'] if b['key']=='underdog' else ():
        for o in m['outcomes'] if not m.get('suspended_at') and not m.get('period') else ():P.setdefault(key(o.get('description') or ''),set()).add(m['key'])
    M|={k for k,v in P.items() if k and len(v)>=2 and k not in have and k not in A['n'] and S['st'].get('nfl',{}).get(k)!='out'}
  if M and redo(S,now):A['n']+=sorted(M);return len(M)
  return 0
def lows(S,F,now):  # buzz once per line, again only if it falls lower. 5 buzzes a day at most, apart from the 3 for early catches
  d=str(datetime.fromtimestamp(now,CT).date());E=S.get('low') or {}
  if E.get('d')!=d:E=dict(d=d,n=0,sent={})
  S['low']=E;R=sorted((f for f in F if f['l']<E['sent'].get(f['i'],1e9)),key=lambda f:-f['g'])
  if not R or E['n']>=5:return 0
  E['n']+=1;E['sent'].update({f['i']:f['l'] for f in R});nm=lambda f:f"{f['p']} over {f['l']:g} "+({'q1':'1Q ','h1':'1H '}.get(f['mk'].partition('@')[2],''))+NAME[f['mk'].partition('@')[0]]+f" ({'books' if f['n']>1 else 'a book'} at {f['z']:g})"
  alerts.send(KEYFILE,f"{len(R)} lower number{'s' if len(R)>1 else ''} on Underdog",'; '.join(map(nm,R[:3]))+(f'; and {len(R)-3} more' if len(R)>3 else '')+". A lower number isn't always a good price. Check the number and what it pays first.",'low','./?go=low&b=ud&s=nfl');redo(S,now);return 1
def main():
  L={};lt=looks=faces=hrs=0
  S=load();B=None;bt=0;seen={};sent=0;ina=0
  while time.time()<STOP:
    now=time.time();h=datetime.fromtimestamp(now,CT).hour
    if h>=22 or h<8:break
    before=json.dumps(S,sort_keys=True)
    if now-bt>(60 if B and checks(S,B,now) else 300):
      b=board(B);bt=now
      if b:B=b;learn(S,B,now);sent+=early(S,B,now)+good(S,B,now)
      if hourly(S,B,now):hrs+=1;print('asked for a fresh board',datetime.fromtimestamp(now,CT).strftime('%-I:%M %p'),flush=True)
    if B:later(S,B,now)
    A=[];RS={};low=LEFT[0] is not None and LEFT[0]<45
    for sp in SPORT:
      T=[v['t0'] for k,v in S['rel'].items() if k.startswith(sp+'|') and v['t0']>now]
      if not T or (low and now-seen.get(sp,0)<1800):continue
      if now-seen.get(sp,0)>=(600 if min(T)-now<4*3600 else 1800):
        seen[sp]=now;R=RS[sp]=reports(sp,S,now)
        if R is not None:A+=changes(S,sp,R,now)
      if sp=='nfl' and any(0<t-now<6000 for t in T) and now-ina>=300 and not low:
        ina=now;A+=inactives(S,now)
    if now-lt>=float(os.environ.get('LOW_EVERY','300')) and (LEFT[0] is None or LEFT[0]>400) and any(k.startswith('nfl|') and 0<v['t0']-now<48*3600 for k,v in S['rel'].items()):  # one request brings every game. Pauses when requests run short, as on the free plan
      lt=now;t_=time.time();O=api('/sports/football_nfl/odds',ok404=True,markets=MKS,bookmakers=BOOKS,period='all');quotelog.saw(O,t_);O=O or [];sent+=lows(S,gaps(S,L,O,now),now);looks+=1;faces+=newface(S,B,O,now) if B else 0
    A=list({a['key']:a for a in A}.values())
    A=once(S,A,B,now)
    if A:sent+=tell(S,A,now,B)
    if json.dumps(S,sort_keys=True)!=before:save(S)
    injlog.keep(S,B,now,RS)  # research notes, after everything that matters
    time.sleep(float(os.environ.get('NEWS_TICK','30')))
  injlog.done(time.time());quotelog.done()
  print('Done. Boards asked for on time:',hrs,'| line checks:',looks,'| new players that started a fresh board:',faces,'| alerts sent:',sent,'| players watched:',len(S['rel']))
if __name__=='__main__':main()
