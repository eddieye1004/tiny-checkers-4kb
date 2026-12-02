import os,json,urllib.request
R=range(32)
def rc(i):r=i>>2;return r,2*(i&3)+(r&1)
NB=[[-1]*4 for _ in R];JP=[[-1]*4 for _ in R]
for i in R:
 r,c=rc(i)
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  if 0<=r+a<8 and 0<=c+b<8:NB[i][d]=(r+a)*4+(c+b)//2
  if 0<=r+2*a<8 and 0<=c+2*b<8:JP[i][d]=(r+2*a)*4+(c+2*b)//2
NAME=['abcdefgh'[rc(i)[1]]+str(rc(i)[0]+1) for i in R]
FWD=((0,1),(2,3));ALL=(0,1,2,3)
PROMO=(0xF0000000,0xF)
# piece-square tables for black men; white uses mirror 31-i
PM=[0]*32
for i in R:
 r,c=rc(i)
 PM[i]=(0,2,4,7,10,14,19,0)[r]+(3 if 2<=c<=5 and 2<=r<=5 else 0)
PM[1]+=8;PM[3]+=8;PM[0]+=2;PM[2]+=3
PK=[0]*32
for i in R:
 r,c=rc(i);PK[i]=12-2*(abs(2*r-7)+abs(2*c-7))//2
MATE=100000

def gen(p):
 b,w,k,s,_=p
 me,op=(b,w) if s==0 else (w,b)
 occ=b|w;fw=FWD[s];pr=PROMO[s];caps=[]
 m=me
 while m:
  lb=m&-m;f=lb.bit_length()-1;m^=lb
  kg=k&lb
  jumps(f,f,[f],0,kg,ALL if kg else fw,op,occ^lb,pr,caps)
 if caps:return caps
 mv=[]
 m=me
 while m:
  lb=m&-m;f=lb.bit_length()-1;m^=lb
  kg=k&lb
  for d in (ALL if kg else fw):
   t=NB[f][d]
   if t>=0 and not occ>>t&1:mv.append((f,t,0,(f,t),not kg and pr>>t&1))
 return mv

def jumps(f,sq,path,cap,kg,ds,op,occ,pr,out):
 found=0
 for d in ds:
  t=JP[sq][d]
  if t<0:continue
  o=NB[sq][d]
  if op>>o&1 and not cap>>o&1 and not occ>>t&1:
   found=1;np=path+[t];nc=cap|1<<o
   if not kg and pr>>t&1:out.append((f,t,nc,tuple(np),True))
   else:jumps(f,t,np,nc,kg,ds,op,occ,pr,out)
 if not found and cap:out.append((f,sq,cap,tuple(path),False))

def make(p,mv):
 b,w,k,s,c=p
 f,t,cap,_,pr=mv
 x=1<<f|1<<t
 if s==0:b^=x;w&=~cap
 else:w^=x;b&=~cap
 if k>>f&1:k^=x
 elif pr:k|=1<<t
 k&=~cap
 return (b,w,k,1-s,0 if cap else c+1)

def side_eval(me,op,k,s,occ):
 v=0;mob=0;fw=FWD[s]
 m=me
 while m:
  lb=m&-m;i=lb.bit_length()-1;m^=lb
  if k&lb:
   v+=130+PK[i];ds=ALL
  else:
   v+=100+PM[i if s==0 else 31-i];ds=fw
  for d in ds:
   t=NB[i][d]
   if t>=0 and not occ>>t&1:mob+=1
 return v+2*mob

def evaluate(p):
 b,w,k,s,_=p
 occ=b|w
 vb=side_eval(b,w,k,0,occ);vw=side_eval(w,b,k,1,occ)
 n=(b|w).bit_count()
 d=vb-vw
 # favour trades when ahead
 d+=d*(24-n)//32
 return d if s==0 else -d

class Abort(Exception):pass

class Engine:
 def __init__(s,limit):s.limit=limit
 def think(s,p,plies=0):
  s.base=plies
  moves=gen(p)
  if len(moves)==1:return moves[0],0,0
  s.tt={};s.hist={};s.kill={};s.nodes=0
  best=moves[0];bd=0;bv=0
  for depth in range(1,99):
   try:
    v,m=s.root(p,moves,depth,best)
   except Abort:break
   best,bv,bd=m,v,depth
   if abs(v)>MATE-1000:break
  return best,bd,bv
 def root(s,p,moves,depth,prev):
  order=[prev]+[m for m in moves if m!=prev]
  a=-MATE-1;bm=order[0]
  for m in order:
   v=-s.ab(make(p,m),depth-1,-MATE-1,-a,1)
   if v>a:a=v;bm=m
  return a,bm
 def ab(s,p,depth,a,be,ply):
  s.nodes+=1
  if s.nodes>s.limit:raise Abort
  if p[4]>=40:return 0
  moves=gen(p)
  if not moves:return -MATE+ply
  if s.base+ply>=400:return 0
  cap=moves[0][2]
  if depth<=0 and not cap:return evaluate(p)
  if depth<0:depth=0
  key=p[:4];e=s.tt.get(key);ttm=None
  if e:
   ed,ev,fl,ttm=e
   if ev>MATE-1000:ev-=ply
   elif ev<1000-MATE:ev+=ply
   if ed>=depth:
    if fl==0 or fl==1 and ev>=be or fl==2 and ev<=a:return ev
  if len(moves)>1:
   kl=s.kill.get(ply);h=s.hist
   def sc(m):
    if m==ttm:return 1<<30
    return m[2].bit_count()*10000+m[4]*5000+(4000 if m==kl else 0)+h.get(m[:2],0)
   moves.sort(key=sc,reverse=True)
  a0=a;bv=-MATE-1;bm=moves[0]
  for m in moves:
   v=-s.ab(make(p,m),depth-1,-be,-a,ply+1)
   if v>bv:
    bv=v;bm=m
    if v>a:
     a=v
     if v>=be:
      if not m[2]:
       s.kill[ply]=m;s.hist[m[:2]]=s.hist.get(m[:2],0)+depth*depth
      break
  fl=1 if bv>=be else 2 if bv<=a0 else 0
  sv=bv+ply if bv>MATE-1000 else bv-ply if bv<1000-MATE else bv
  s.tt[key]=(depth,sv,fl,bm)
  return bv

def parse(st):
 sq,sd,c=st.split()
 b=w=k=0
 for i,ch in enumerate(sq):
  if ch in'bB':b|=1<<i
  if ch in'wW':w|=1<<i
  if ch in'BW':k|=1<<i
 return (b,w,k,0 if sd=='b' else 1,int(c))

def mstr(m):return''.join(NAME[i] for i in m[3])

NODES=20000

def post(path,body):
 rq=urllib.request.Request(URL+path,json.dumps(body).encode(),{'content-type':'application/json'})
 with urllib.request.urlopen(rq) as r:return json.load(r)

if __name__=='__main__':
 import sys
 URL=os.environ['MAKEFUN_ENV_URL']
 while 1:
  g=post('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   p=parse(g['position']);lg=g['legal_moves']
   m,d,v=Engine(NODES).think(p,g['plies'])
   ms=mstr(m)
   if ms not in lg:print('bad move',ms,g['position'],file=sys.stderr);ms=lg[0]
   g=post('/move',{'game':g['game'],'move':ms})
  print('game',g['game'],g['opponent_name'],g['colour'],g['outcome'],g['reason'],g['plies'],'clock_left',g['clock_left_ms'],file=sys.stderr)
 print('done',g,file=sys.stderr)
