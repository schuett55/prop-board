"""Is he out tonight? One answer for the board (run.py) and the alerts (news.py), NBA only. Test copy, December 30, 2026.
No made up time limits. The rules, and what they rest on (injury changes of Dec 19 to 29, 2026 against the box scores):
1. The league's report counts only for the game it names. Out for that game at tip: 298, none played. A report about his last game says nothing about tonight.
2. When it was PUBLISHED counts, not when we fetched it. A newer report with the same status is not a change (190 of 192 were not).
3. ESPN is used when the league has nothing for this game, or when ESPN's status CHANGED to Out after the league's report was published. The next league report, 15 minutes later at most, decides again.
4. No status is not Out. Neither is one we don't know."""
from datetime import datetime
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York')
# One team, one code, however it is written. The schedule says Los Angeles Clippers, the injury list LA Clippers (found Dec 30, 2026: no Clippers injury reached the board). The last word is different for all 30
TEAMS=dict(hawks='ATL',celtics='BOS',nets='BKN',hornets='CHA',bulls='CHI',cavaliers='CLE',mavericks='DAL',nuggets='DEN',pistons='DET',warriors='GSW',rockets='HOU',pacers='IND',clippers='LAC',lakers='LAL',grizzlies='MEM',heat='MIA',bucks='MIL',timberwolves='MIN',pelicans='NOP',knicks='NYK',thunder='OKC',magic='ORL',suns='PHX',blazers='POR',kings='SAC',spurs='SAS',raptors='TOR',jazz='UTA',wizards='WAS',**{'76ers':'PHI','sixers':'PHI'})
def team(x):  # the code, or for a name we don't know the name itself, so two equal new names still meet
  w=x.strip().lower().split() if isinstance(x,str) else []
  return TEAMS.get(w[-1],' '.join(w)) if w else ''
OUT={'out','injured reserve','injured list','suspension','suspended'};Q={'questionable','doubtful','day-to-day','day to day'};OK={'probable','available','active'}
def ts(s):  # a time we can use, or None. Never an error: missing, broken, without a zone and absurd years all give None
  if not isinstance(s,str):return None
  try:t=datetime.fromisoformat(s.strip().replace('Z','+00:00'));return t.timestamp() if t.tzinfo and 2000<t.year<2100 else None
  except (ValueError,OverflowError):return None
day=lambda t:datetime.fromtimestamp(t,ET).date()
low=lambda s:s.strip().lower() if isinstance(s,str) else ''
code=lambda s:'out' if s in OUT else 'q' if s in Q else ''
def say(rows,tip,now):  # rows: everything listed for one player. tip: his next game, or None when we don't follow one. now: this moment
  L=None;E=None
  for p in rows:
    g,pub=ts(p.get('official_game_at')),ts(p.get('official_report_at'));o=low(p.get('official_status'))
    if o in OUT|Q|OK and g and pub and pub<=now+60 and (day(g)==day(tip) if tip else g>now) and (not L or pub>L[1]):L=(o,pub,p)
    s=low(p.get('status'))
    if s and low(p.get('status_source') or p.get('source'))=='espn':  # both times can only be late, so the earlier one is nearest to the real change. Edits to his note move source_updated_at without a change
      T=[x for x in(ts(p.get('source_updated_at')),ts(p.get('status_since'))) if x and x<=now+60];c=min(T) if T else None
      if not E or (c or 0)>(E[1] or 0):E=(s,c,p)
  # a time in the future proves nothing, so it is not used. With no usable ESPN time the league's report stands
  newer=L and E and E[0] in OUT and L[0] not in OUT and E[1] is not None and E[1]>L[1]
  if L and not newer:return dict(c=code(L[0]),by='league',word=L[0],pub=L[1],p=L[2],other=E[0] if E and code(E[0])!=code(L[0]) else '')
  if E and E[0] in OUT|Q|OK:return dict(c=code(E[0]),by='espn',word=E[0],pub=E[1],p=E[2],other=L[0] if L else '')
  return dict(c='',by='',word='',pub=None,p=rows[0],other='')  # nothing we can use: not Out, not anything
def read(players,tip_of,now):  # {name: answer}
  N={}
  for p in players:
    if isinstance(p,dict) and isinstance(p.get('player_name'),str) and p['player_name'].strip():N.setdefault(p['player_name'],[]).append(p)
  return {n:say(r,tip_of(r[0]),now) for n,r in N.items()}
