"""A made-up basketball board, locked with a made-up word, so the impact check can be repeated without real lines. python tests/made_up_board.py OUT.json   then   BOARD_PASS=made-up-board-only PROPLINE_KEY=none python dev/livecheck_flex.py OUT.json MAIN_INDEX.html"""
import os,sys,json,random
os.environ.update(BOARD_PASS='made-up-board-only',PROPLINE_KEY='none');H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..'))
from common import lock
T=open(H+'/test_page.py').read();N={};exec('import json,math\n'+T[T.index('D1,D2='):T.index('root=tempfile')],N);rnd=random.Random(20270102);K=[f'{chr(65+i)*2}@{chr(78+i)*2}' for i in range(8)];R=[]
for i,g in enumerate(K):
  for j in range(10):
    f=round(rnd.uniform(.44,.58),3);v,w=rnd.uniform(.88,.97),rnd.uniform(.88,.97);r=N['row'](f'Man {chr(97+i)}{chr(97+j)}',g,rnd.choice(N['M']),f,om=round(v*.5373/f,2),um=round(w*.5373/(1-f),2),side=j%2);r.update(gi=i,mk='player_points');R.append(r)
B=N['board'](R,[N['gm'](g) for g in K]);json.dump(dict(lock(json.dumps(B).encode()),ver='x',at=N['AT']),open(sys.argv[1],'w'));print('made-up board:',len(R),'lines,',len(K),'games')
