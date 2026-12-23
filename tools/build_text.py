# -*- coding: utf-8 -*-
"""trans/ko.txt → work/new/{XLEMSLOW.GFX,XLEMFAST.BIN,XLM1VDP1.GFX,XLM2VDP1.GFX}
글자 번호: trans/charmap.txt 가 있으면 그 순서를 그대로 쓰고 새 글자만 뒤에 붙인다(첫 배포 뒤 고정)."""
import sys,os,struct; sys.path[:0]=['tools']
import text as T, sh2asm
from PIL import Image,ImageDraw,ImageFont
SL=T.SL; FO=0x53620; NG=270
FIX={' ':0,**{str(i):i+1 for i in range(10)},'%':11,'!':12,',':13,':':14}
def load():
    L=[]
    for l in open('trans/ko.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if l and l[0]!='#': a,t=l.split('\t'); L.append((int(a,16),t.split('/')))
    return L
def charmap(L):
    p='trans/charmap.txt'; M=[None]*15
    for c,i in FIX.items(): M[i]=c
    if os.path.exists(p): M=open(p,encoding='utf-8').read().rstrip('\n').split('\n')
    M=[('' if c is None else c) for c in M]
    need=['~','-']+sorted({c for _,t in L for x in t for c in x if 'A'<=c<='Z'}|set('AEFHIKLNOSTVBR'))+sorted({c for _,t in L for x in t for c in x if '가'<=c<='힣'}|set('임무단계적격퇴율비밀발견플레이어'))
    for c in need:
        if c not in M: M.append(c)
    assert len(M)<=NG,len(M); open(p,'w',encoding='utf-8',newline='\n').write('\n'.join(M)+'\n'); return {c:i for i,c in enumerate(M)}
def enc(s,C):
    o=b''
    for c in s:
        if c=='＿': o+=b'\xff\x81\x51'; continue
        i=C['~' if c==' ' else c]; o+=bytes([i]) if i<255 else b'\xff'+struct.pack('>H',i)
    return o
def glyph(c):
    if c in('~',' ',''): return bytes(128)
    im=Image.new('L',(16,16)); d=ImageDraw.Draw(im); d.fontmode='1'
    f=ImageFont.truetype('C:/claude/utils/font/Galmuri-v2.40.3/Galmuri14.ttf',15)
    l,t,r,b=f.getbbox(c,anchor='ls'); x=(16-(r-l)+1)//2-l
    if c==',': x=2
    y=14 if t>=-14 and b<=2 else 13
    assert y+t>=0 and y+b<=16 and x+l>=0 and x+r<=16,(c,l,t,r,b,x)   # 잘림 금지
    d.text((x,y),c,fill=255,font=f,anchor='ls')
    p=[1 if v>127 else 0 for v in im.getdata()]; assert any(p),c
    return bytes(p[i]<<4|p[i+1] for i in range(0,256,2))
def main():
    d=bytearray(T.slow()); f=bytearray(T.fast()); o=bytes(d); L=load(); C=charmap(L)
    X=lambda s: (20-len(s))//2+1
    tab=[]; a=T.TX1
    while True:
        v=struct.unpack_from('>i',d,a)[0]
        if v in(0x02ec1693,) : break
        if T.TX0-T.TX1<=v<0: tab.append((a,v+T.TX1))
        a+=4
    tset={v for _,v in tab}; R=T.refs(f); K=dict(L)
    miss=tset-set(K); assert not miss,[hex(x) for x in miss]
    miss=set(R)-set(K); assert not miss,[hex(x) for x in miss]
    # 1) 위치표 문자열: 두 구역에 다시 채움
    zones=[[T.TX0,0xea48],[0xefa1,0xf1df]]
    for a,b in zones: d[a:b]=bytes(b-a)
    new={}; pool={}
    for a in sorted(tset,key=lambda x:-len(K[x])):
        t=K[a]; b=bytes([len(t)])+b''.join(bytes([X(s)])+enc(s,C)+b'\0' for s in t)
        for s in t: assert len(s)<=18,s
        if a in(0xf1a5,0xf1bd,0xf1d0,0xf190): # 왼쪽 자리 유지
            b=bytes([1,o[a+1]])+enc(t[0],C)+b'\0'
        if b in pool: new[a]=pool[b]; continue
        for z in zones:
            if z[1]-z[0]>=len(b): new[a]=pool[b]=z[0]; d[z[0]:z[0]+len(b)]=b; z[0]+=len(b); break
        else: raise SystemExit('넘침 %x'%a)
    for p,v in tab: struct.pack_into('>i',d,p,new[v]-T.TX1)
    print('위치표',len(tab),'남은 자리',[z[1]-z[0] for z in zones])
    # 2) 직접 참조 알림: 제자리
    dr=sorted(set(K)-tset); lim=0
    for a in dr:
        e=min([x for x in dr if x>a]+[0xefa1]); t=K[a]; assert len(t)==2 or a==0xef98,hex(a)
        b=o[a:a+2]+b''.join((bytes([X(s)]) +enc(s,C) if s else b'\0')+b'\0' for s in t)+b'\0'      # ★끝에 0 하나 더: 다음 줄 자리값 0 이어야 게임이 멈춤
        # 원문 줄 수 확인
        if len(b)>e-a:   # 넘치면 빈 구역(짝수 자리)으로 옮기고 참조를 고침
            z=zones[1]; q=z[0]+(z[0]&1); assert q+len(b)<=z[1] and a in R,(hex(a),len(b),e-a,t); d[q:q+len(b)]=b; z[0]=q+len(b)
            for r in R[a]: struct.pack_into('>I',f,r,SL+q)
            print('옮김',hex(a),hex(q),t); continue
        d[a:e]=b.ljust(e-a,b'\0')
    # 3) 임무 보고 틀(숫자 자리 고정)
    def put(a,old,newb): assert o[a:a+len(old)]==old and len(old)==len(newb),hex(a); d[a:a+len(newb)]=newb
    e=lambda s:enc(s,C)
    put(0x10d97,bytes.fromhex('0545362b4b52'),b'\x03'+e('~~~임무')); put(0x10da1,bytes.fromhex('3b221d30'),e('~~단계'))
    put(0x10da9,bytes.fromhex('bcbbf1f20e'),e('적격퇴율:')); put(0x10dbf,bytes.fromhex('2b53254f3633b6b7f20e'),e('~~~비밀 발견율:'))
    q=bytes.fromhex('424f534953'); P=[]; p=o.find(q,0x10d90)
    while 0<=p<0x10e60: P.append(p); p=o.find(q,p+1)
    assert len(P)==3,P
    for p in P: put(p,q,e('~플레이어'))
    # 4) FF 코드 = 글자 번호 그대로(0x400 이상은 빈칸)
    code=sh2asm.assemble('mov r1,r0\nshlr8 r0\nshlr2 r0\ntst r0,r0\nbt ok\nrts\nmov #0,r0\nok:\nrts\nmov r1,r0\n',0x600A64C)
    code=code[0] if isinstance(code,tuple) else code
    q=0x600A64C-0x6004000; assert f[q:q+2]==b'\xd0\x27'; f[q:q+len(code)]=code; print('변환 함수',code.hex())
    os.makedirs('work/new',exist_ok=True); assert len(d)==len(o)
    G=[glyph(c) for c in C]; G+=[bytes(128)]*(NG-len(G))
    open('work/new/XLEMSLOW.GFX','wb').write(d); open('work/new/XLEMFAST.BIN','wb').write(f)
    for n in('XLM1VDP1.GFX','XLM2VDP1.GFX'):
        x=bytearray(open('work/disc/'+n,'rb').read()); assert len(x)-FO==NG*128+(len(x)-FO-NG*128); x[FO:FO+NG*128]=b''.join(G); open('work/new/'+n,'wb').write(x)
    print('글자',len(C),'/',NG)
    im=Image.new('1',(32*17,9*17),1)
    for i,g in enumerate(G):
        t=Image.new('1',(16,16)); t.putdata([v for b in g for v in(b>>4,b&15)]); im.paste(t,(i%32*17,i//32*17))
    im.resize((im.width*3,im.height*3),0).save('work/font_kr.png')
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
