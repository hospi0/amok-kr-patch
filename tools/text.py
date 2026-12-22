# -*- coding: utf-8 -*-
"""아모크 문자열: XLEMSLOW.GFX(적재 0x20D000). 위치표 0x21C1E0(자기 기준 32비트) + XLEMFAST 직접 참조"""
import struct
SL=0x20D000; TB=0x21C1E0; TX0=0xe19e; TX1=TB-SL
JT=" 0123456789%!、:AEFHIKLNOSTVZアイウエオィェォキクコガギゲサシスセソジズタテトダドッナネノハフバビブボパピプポマミムメモヤュョラリルレロワンーあいうえおかきくけこがぎげごさしすせそざじぞたちつてとだづでどっなにぬのはひふへほばびぶべぼまみむめもやゅょらりるれろわをん社島船数地点集合雷前哨部隊目標任務中兵士破壊逃走援護亡助救出安全保証爆弾発見都市襲撃敵員輸送車原掃補給成功難武器庫大型薬舎装置本両新機密情報場南水貨北側時限間倍闘完秘港周辺失敗下道所残秒小告退率結果酬力対勝者企業－よ人ゆ戦デグぎBR"
def slow(): return open('work/disc/XLEMSLOW.GFX','rb').read()
def fast(): return open('work/disc/XLEMFAST.BIN','rb').read()
def table(d):
    R=[];a=TX1
    while True:
        v=struct.unpack_from('>i',d,a)[0]
        if not TX0-TX1<=v<0: break
        R.append(v+TX1);a+=4
    return R
def refs(f):
    R={}
    for i in range(0,len(f)-3,2):
        v=struct.unpack_from('>I',f,i)[0]
        if SL+TX0<=v<TB: R.setdefault(v-SL,[]).append(i)
    return R
def dec(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if c==0xff and i+2<len(b): 
            h=b[i+1:i+3]
            try: s=h.decode('cp932') if h[0]>=0x81 else '{%s}'%h.hex()
            except: s='{%s}'%h.hex()
            o+=s;i+=3
        else: o+=JT[c] if c and c<len(JT) else('_' if c==0 else '<%02x>'%c); i+=1
    return o
if __name__=='__main__':
    d=slow();t=table(d);r=refs(fast())
    st=sorted(set(t)|set(r)); print(len(t),len(r),len(st),hex(TX1+4*len(t)))
    for a,b in zip(st,st[1:]+[TX1]):
        s=d[a:b]; print(hex(a),b-a,'T%d'%t.index(a) if a in t else '','R%d'%len(r[a]) if a in r else '',s[:4].hex(),dec(s),sep='\t')
