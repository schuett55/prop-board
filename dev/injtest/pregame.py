"""The only door to the saved injury looks for research. It answers what could be known at a given minute before a game, never more.
state: 'listed' (with the status), 'not listed' (his team was covered and he was not on it: this is not proof that he is healthy), or 'unknown' (no good look: failed, missing or not covered for his team and this game, or a status without a time we can use).
The untouched rows are never handed out here: they can hold words this door would not use.
It refuses any minute at or after the tip. tip = the EARLIEST tip ever written down for that game, or the real one if you pass it and it is earlier."""
import json,math,os
from datetime import datetime
def ts(s):
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'));return t.timestamp() if t.tzinfo else None
  except (AttributeError,ValueError):return None
class TooLate(ValueError):pass
def good_(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)  # a real moment. nan is never before or after anything, so it would slip past every check
class Looks:
  def __init__(self,files):  # files: {name: opened look}
    self.L=[];self.tips={};self.start=[];self.bad=0
    for f,o in sorted(files.items()):
      if not isinstance(o,dict) or o.get('file')!=f:self.bad+=1;continue  # a file under another name is not used
      if o['kind']!='look':self.start.append(o);continue
      g=ts(o.get('got'))
      if g is None:self.bad+=1;continue
      self.L.append((g,o))
      for x in o['games']:self.tips.setdefault(x['id'],set()).add(ts(x['tip']))
    self.L.sort(key=lambda x:x[0])
  def tip(self,game,real=None):
    if real is not None and not good_(real):raise ValueError('the real tip is not a moment')
    T=set(self.tips.get(game,()))|({real} if real is not None else set())
    if not all(good_(x) for x in T):raise ValueError('a saved tip of this game can not be read')
    return min(T) if T else None
  def at(self,game,player,team,when,real=None):  # team: as in cover, the 3 letter code in the NBA, the last word in small letters in football
    if not good_(when):raise ValueError('the minute asked for is not a moment')
    tip=self.tip(game,real);sp=game.split('|')[0]
    if tip is None:return dict(state='unknown',why='this game was never covered',missed=sum(o['sport']==sp and g<=when for g,o in self.L))
    if when>=tip:raise TooLate('asked for a minute at or after the tip')
    good=None;missed=0
    for g,o in self.L:
      if o['sport']!=sp or g>when:continue
      if o['result']!='ok' or [game,team] not in o.get('cover',[]):missed+=1;continue
      good=(g,o);missed=0
    if not good:return dict(state='unknown',why='no good look at his team for this game before that minute',missed=missed)
    g,o=good;R=[r for r in o['rows'] if r['game']==game and r['team']==team and r['key']==player];b=dict(got=g,age=when-g,before_tip=tip-g,missed=missed,file=o['file'])
    if not R:return dict(b,state='unknown',why='some rows of that look could not be read') if o['count'].get('broken') else dict(b,state='not listed')
    tips={x['id']:x['tip'] for x in o['games']}
    if any(x.get('tip')!=tips[game] for x in R):return dict(b,state='unknown',why='worked out for another game')
    if any((ts((x['resolved'] or {}).get('published')) or 0)>g for x in R):return dict(b,state='unknown',why='its time is later than our look, so the status is not used')
    if any(not (x['resolved'] or {}).get('by') or ts(x['resolved'].get('published')) is None for x in R):return dict(b,state='unknown',why='he is on the list, but no status with a time we can use')
    r=R[0]['resolved']
    if len({json.dumps(x['resolved'],sort_keys=True) for x in R})>1:return dict(b,state='unknown',why='two different answers for one name')
    return dict(b,state='listed',**r)
def folder(d,opener):
  F={}
  for a,_,fs in os.walk(d):
    for f in fs:
      if f.endswith('.json'):q=os.path.join(a,f);n=os.path.relpath(q,d).replace(os.sep,'/');F[n]=opener(n,open(q,'rb').read())
  return Looks(F)
