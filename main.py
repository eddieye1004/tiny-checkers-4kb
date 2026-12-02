import os,json
from urllib.request import*
R=range(32)
NB=[[-1]*4 for i in R];JP=[[-1]*4 for i in R]
for i in R:
 r=i>>2;c=2*(i&3)+(r&1)
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  if 0<=r+a<8 and 0<=c+b<8:NB[i][d]=(r+a)*4+(c+b)//2
for i in R:
 for d in range(4):
  j=NB[i][d]
  if j>=0:JP[i][d]=NB[j][d]
RC=[(i>>2,2*(i&3)+(i>>2&1))for i in R]
PM=[(0,2,4,7,10,14,19,0)[r]+3*(1<c<6>1<r<6)for r,c in RC]
PM[1]+=8;PM[3]+=8;PM[0]+=2;PM[2]+=3
PK=[12-abs(2*r-7)-abs(2*c-7)for r,c in RC]
FWD=((0,1),(2,3));ALL=(0,1,2,3)
PR=(0xF0000000,0xF)
M=100000

def gen(p):
 b,w,k,s,_=p
 me,op=(w,b)if s else(b,w)
 oc=b|w;pr=PR[s];o=[];mv=[]
 m=me
 while m:
  lb=m&-m;f=lb.bit_length()-1;m^=lb
  kg=k&lb;ds=ALL if kg else FWD[s]
  jmp(f,f,[f],0,kg,ds,op,oc^lb,pr,o)
  for d in ds:
   t=NB[f][d]
   if t>=0 and not oc>>t&1:mv.append((f,t,0,(f,t),not kg and pr>>t&1))
 return o or mv

def jmp(f,sq,pa,cp,kg,ds,op,oc,pr,o):
 n=0
 for d in ds:
  t=JP[sq][d]
  if t<0:continue
  q=NB[sq][d]
  if op>>q&1 and not cp>>q&1 and not oc>>t&1:
   n=1;P=pa+[t];C=cp|1<<q
   if not kg and pr>>t&1:o.append((f,t,C,tuple(P),1))
   else:jmp(f,t,P,C,kg,ds,op,oc,pr,o)
 if not n and cp:o.append((f,sq,cp,tuple(pa),0))

def mk(p,v):
 b,w,k,s,c=p
 f,t,cp,_,pr=v
 x=1<<f|1<<t
 if s:w^=x;b&=~cp
 else:b^=x;w&=~cp
 if k>>f&1:k^=x
 elif pr:k|=1<<t
 k&=~cp
 return(b,w,k,1-s,0 if cp else c+1)

def se(me,k,s,oc):
 v=0;mo=0;fw=FWD[s]
 m=me
 while m:
  lb=m&-m;i=lb.bit_length()-1;m^=lb
  if k&lb:v+=130+PK[i];ds=ALL
  else:v+=100+PM[31-i if s else i];ds=fw
  for d in ds:
   t=NB[i][d]
   if t>=0 and not oc>>t&1:mo+=1
 return v+2*mo

def ev(p):
 b,w,k,s,_=p
 oc=b|w
 d=se(b,k,0,oc)-se(w,k,1,oc)
 d+=d*(24-oc.bit_count())//32
 return -d if s else d

class A(Exception):pass

class E:
 def __init__(s,n):s.L=n
 def think(s,p,pl=0):
  s.b=pl
  ms=gen(p)
  if len(ms)==1:return ms[0],0,0
  s.tt={};s.h={};s.k={};s.n=0
  b=ms[0];bd=0;bv=0
  for d in range(1,99):
   try:v,m=s.root(p,ms,d,b)
   except A:break
   b,bv,bd=m,v,d
   if abs(v)>M-1000:break
  return b,bd,bv
 def root(s,p,ms,d,pr):
  o=[pr]+[m for m in ms if m!=pr]
  a=-M-1;bm=o[0]
  for m in o:
   v=-s.ab(mk(p,m),d-1,-M-1,-a,1)
   if v>a:a=v;bm=m
  return a,bm
 def ab(s,p,d,a,be,ply):
  s.n+=1
  if s.n>s.L:raise A
  if p[4]>=40:return 0
  ms=gen(p)
  if not ms:return -M+ply
  if s.b+ply>=400:return 0
  cp=ms[0][2]
  if d<=0 and not cp:return ev(p)
  if d<0:d=0
  ky=p[:4];e=s.tt.get(ky);tm=None
  if e:
   ed,v,fl,tm=e
   if v>M-1000:v-=ply
   elif v<1000-M:v+=ply
   if ed>=d and(fl==0 or fl==1 and v>=be or fl==2 and v<=a):return v
  kl=s.k.get(ply);h=s.h
  ms.sort(key=lambda m:1<<30 if m==tm else m[2].bit_count()*10000+m[4]*5000+(4000 if m==kl else 0)+h.get(m[:2],0),reverse=1)
  a0=a;bv=-M-1;bm=ms[0]
  for m in ms:
   v=-s.ab(mk(p,m),d-1,-be,-a,ply+1)
   if v>bv:
    bv=v;bm=m
    if v>a:
     a=v
     if v>=be:
      if not m[2]:s.k[ply]=m;h[m[:2]]=h.get(m[:2],0)+d*d
      break
  fl=1 if bv>=be else 2 if bv<=a0 else 0
  sv=bv+ply if bv>M-1000 else bv-ply if bv<1000-M else bv
  s.tt[ky]=(d,sv,fl,bm)
  return bv

def parse(st):
 q,sd,c=st.split()
 b,w,k=(sum(1<<i for i,ch in enumerate(q)if ch in x)for x in('bB','wW','BW'))
 return(b,w,k,0 if sd=='b' else 1,int(c))

if __name__=='__main__':
 import sys
 U=os.environ['MAKEFUN_ENV_URL']
 while 1:
  def po(t,d):
   r=Request(U+t,json.dumps(d).encode(),{'content-type':'application/json'})
   with urlopen(r)as f:return json.load(f)
  g=po('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   p=parse(g['position']);lg=g['legal_moves']
   m=E(40000).think(p,g['plies'])[0]
   t=''.join('abcdefgh'[2*(i&3)+(i>>2&1)]+str((i>>2)+1)for i in m[3])
   if t not in lg:print('bad',t,g['position'],file=sys.stderr);t=lg[0]
   g=po('/move',{'game':g['game'],'move':t})
  print(g['game'],g['opponent_name'],g['outcome'],g['reason'],g['plies'],g['clock_left_ms'],file=sys.stderr)