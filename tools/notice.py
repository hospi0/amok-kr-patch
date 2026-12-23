# -*- coding: utf-8 -*-
"""임무 중 알림 검사: 게임 소비 코드(0x0600A740)와 같게 읽어 두 줄 뒤 0 에서 멈추는지, 글이 번역과 같은지. python tools/notice.py [폴더]"""
import sys,struct; sys.path[:0]=['tools']; import text as T, build_text as B
def run(d,a):
    """[시간 2][x](글 00 [x])… x=0 이면 끝 → [(x, 바이트)], 끝 위치"""
    p=a+2; L=[]; x=d[p]; p+=1
    while 1:
        q=p
        while d[p]: p+=3 if d[p]==0xff else 1
        L.append((x,bytes(d[q:p]))); p+=1; x=d[p]; p+=1
        if x==0 or len(L)>6: return L,p
def main():
    sys.stdout.reconfigure(encoding='utf-8'); D=sys.argv[1] if len(sys.argv)>1 else 'work/new'
    o=T.slow(); f0=T.fast(); d=open(D+'/XLEMSLOW.GFX','rb').read(); f=open(D+'/XLEMFAST.BIN','rb').read(); tset=set(T.table(o)); K=B.load(); C=B.charmap(K); K=dict(K); bad=n=0
    for a,ps in sorted(T.refs(f0).items()):
        if a in tset or a==0xef98: continue
        lo,_=run(o,a); assert len(lo)<=2,('원본',hex(a),lo); q={struct.unpack_from('>I',f,p)[0]-T.SL for p in ps}; assert len(q)==1; q=q.pop(); ln,_=run(d,q); n+=1
        want=[B.enc(s,C) for s in K[a]]; want=want if want[1] else want[:1]
        if [x for _,x in ln]!=want or d[q:q+2]!=o[a:a+2]: bad+=1; print('✗',hex(a),K[a],'줄',len(ln))
    print('알림',n,'문제',bad); return bad
if __name__=='__main__': sys.exit(bool(main()))
