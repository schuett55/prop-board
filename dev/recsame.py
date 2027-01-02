"""After a release: is every settled slip and graded line in the backup still the same now? Counts only. python dev/recsame.py BEFORE.json NOW.json"""
import sys,os,io,json,csv,zipfile,hashlib
sys.path.insert(0,'.');os.environ.setdefault('PROPLINE_KEY','none')
from common import unlock
A,B=[zipfile.ZipFile(io.BytesIO(unlock(json.load(open(f))))) for f in sys.argv[1:3]];bad=0
gone=set(A.namelist())-set(B.namelist());print('REC files',len(A.namelist()),'->',len(B.namelist()),'gone',len(gone));bad+=len([g for g in gone if 'log/' in g])
J=lambda x:json.dumps(x,sort_keys=True)
for pre in('','pp/'):
  n=pre or 'ud/';f=pre+'log/slips.json';a,b=[json.loads(Z.read(f)) for Z in(A,B)];now={}
  for s in b:now[J(s)]=now.get(J(s),0)+1
  ch=0
  for s in a:
    if s.get('res'):
      if now.get(J(s),0):now[J(s)]-=1
      else:ch+=1
  old=sum('fb' in s or 'fv' in s for s in b if s['date']<'2027-01-03');new=[s for s in b if 'fb' in s]
  print('REC',n,'slips',len(a),'->',len(b),'settled before',sum(bool(s.get('res')) for s in a),'changed',ch,'| stamped before Jan 3:',old,'| stamped in all',len(new),'| stamped and not a 4 leg basketball slip',sum(len(s['legs'])!=4 or s['sport']!='nba' for s in new));bad+=ch+old
  tot=dif=0
  for f in sorted(x for x in A.namelist() if x.startswith(pre+'log/lines-')):
    R=[list(csv.DictReader(io.StringIO(Z.read(f).decode()))) for Z in(A,B)];k=next((c for c in('res','hit','grade','result') if R[0] and c in R[0][0]),None)
    if not k:print('REC no result column in',f,list(R[0][0]) if R[0] else '');bad+=1;continue
    key=lambda r:J({c:v for c,v in r.items()});S={}
    for r in R[1]:S[key(r)]=S.get(key(r),0)+1
    for r in R[0]:
      if r[k] in('',None):continue
      tot+=1
      if S.get(key(r),0):S[key(r)]-=1
      else:dif+=1
  print('REC',n,'graded lines before',tot,'changed',dif);bad+=dif
  if not pre:
    g='log/star.json';x,y=[json.loads(Z.read(g)) for Z in(A,B)];print('REC prop of the day entries',len(x),'->',len(y))
print('REC RESULT','PASS' if not bad else 'FAIL');sys.exit(bool(bad))
