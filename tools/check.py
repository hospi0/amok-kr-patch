# -*- coding: utf-8 -*-
"""빌드 결과를 게임 방식으로 되읽어 번역표와 대조 + 바뀐 범위 확인"""
import sys,struct;sys.path[:0]=['tools']
import text as T, build_text as B
N=open('work/new/XLEMSLOW.GFX','rb').read(); O=T.slow(); L=B.load(); K=dict(L); C=open('trans/charmap.txt',encoding='utf-8').read().rstrip('\n').split('\n')
def rd(p):
    s=''
    while N[p]:
        c=N[p]
        if c==255:
            v=N[p+1]<<8|N[p+2]; p+=3; s+='＿' if v==0x8151 else (C[v] if v<0x400 else ' ')
        else: s+=C[c]; p+=1
    return s,p+1
bad=0;n=0
for a in range(T.TX1,0xf443,4):
    v=struct.unpack_from('>i',O,a)[0]; w=struct.unpack_from('>i',N,a)[0]
    if not T.TX0-T.TX1<=v<0: assert v==w; continue
    p=w+T.TX1; k=N[p]; p+=1; r=[]
    for _ in range(k): x=N[p]; s,p=rd(p+1); r.append(s)
    n+=1
    if [x.replace(' ','~') for x in K[v+T.TX1]]!=[x.replace(' ','~') for x in r]: bad+=1; print(hex(a),K[v+T.TX1],r)
F=open('work/new/XLEMFAST.BIN','rb').read()
for a,rr in sorted(T.refs(T.fast()).items()):
    q={struct.unpack_from('>I',F,r)[0]-T.SL for r in rr}; assert len(q)==1; q=q.pop(); p=q+2; r=[]
    for _ in range(len(K[a])): x=N[p]; s,p=rd(p+1); r.append(s)
    n+=1; assert N[q:q+2]==O[a:a+2] and q%2==0
    if [x.replace(' ','~') for x in K[a]]!=[x.replace(' ','~') for x in r]: bad+=1; print(hex(a),K[a],r)
d=[i for i in range(len(O)) if O[i]!=N[i]]; print('문장',n,'다름',bad,'바뀐 범위',hex(d[0]),hex(d[-1]), '영문 구역 변화',sum(0xf443<=i<0x10d90 for i in d))
assert not bad
