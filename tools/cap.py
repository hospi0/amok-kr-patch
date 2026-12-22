# -*- coding: utf-8 -*-
"""브리핑 대본(XLEMSLOW 영문)의 자막 명령을 따라가 문장별로 화면에 나올 수 있는 줄 수를 잰다
0x0B~0x18 n = 표 n번 자막을 (명령-13)째 줄부터 / 0x19 = 두 줄 넘겨 이어서 / 10째 줄까지만"""
import sys,struct;sys.path[:0]=['tools']
import text as T
def caps(o):
    R={}; p=0x10000 and 0
    N=(0xf444-T.TX1)//4
    tab={i:struct.unpack_from('>i',o,T.TX1+4*i)[0] for i in range(N)}
    lo,hi=0xf462,0x10d90   # 영문 대본 구역
    # 명령: 01 hh ll 대기 / 02 nn 새 쪽(자막 지움) / 03 멈춤 / 04 nn 대기 / 00 nn 줄바꿈(가로 nn) / 0B~18 nn 자막 / 19 자막 두 줄 넘김 / 80~ 끝
    q=o.find(b'\x02\xec\xff\x02(',lo); ev=[]; cur=None; q=0xf444
    while o[q:q+2]!=b'\x02\xec': q+=1
    while q<hi:
        c=o[q]
        if c>=0x80: q+=1; cur=None
        elif c==1: q+=3
        elif c==2: q+=2; cur=None
        elif c in(0,4): q+=2
        elif 0x0b<=c<=0x18: cur=[o[q+1],c-13,0,q]; ev.append(cur); q+=2
        elif c==0x19: cur[2]+=1; q+=1
        else: q+=1
    return ev,tab
if __name__=='__main__':
    import build_text as B
    o=T.slow();K=dict(B.load());ev,tab=caps(o);seen={}
    for i,l,n,q in ev:
        if i not in tab: print('표 밖',i,hex(q),o[q-24:q+12]); continue
        a=tab[i]+T.TX1
        if not T.TX0<=a<T.TX1: print('?',i,hex(a));continue
        cap=(10-l+1)+2*n; seen.setdefault(a,[]).append((cap,l,n)); 
    for a in sorted(seen):
        c=min(x[0] for x in seen[a]); f=' ' if len(K[a])<=c else '★'
        if f=='★' or o[a]>c: print(f,hex(a),'원문',o[a],'여유',seen[a],'번역',len(K[a]),K[a])
    print('자막 명령',len(ev),'문장',len(seen)); s={tab[i]+T.TX1 for i in tab if T.TX0-T.TX1<=tab[i]<0}
    print('명령 없는 문장',[hex(x)+':'+str(o[x])+'/'+str(len(K[x])) for x in sorted(s-set(seen)) if x in K])
