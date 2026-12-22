# -*- coding: utf-8 -*-
"""빌드된 파일의 문장·글꼴로 20칸 화면 모양을 그려 본다"""
import sys;sys.path[:0]=['tools']
import build_text as B
from PIL import Image
L=B.load(); C=B.charmap(L); G=open('work/new/XLM1VDP1.GFX','rb').read()[0x53620:]
def cell(i):
    im=Image.new('L',(16,16)); g=G[i*128:i*128+128]; im.putdata([255 if v else 30 for b in g for v in(b>>4,b&15)]); return im
W=324;H=68;n=len(L);col=5;im=Image.new('L',(W*col,H*((n+col-1)//col)),110)
for k,(a,t) in enumerate(L):
    p=Image.new('L',(320,64),30)
    for y,s in enumerate(t[:4]):
        for x,c in enumerate(s): p.paste(cell(C.get('~' if c in' ~' else ('0' if c=='＿' else c))),(((20-len(s))//2+x)*16,y*16))
    im.paste(p,(k%col*W,k//col*H))
im.save('미리보기/문장_전체.png')
im.crop((0,0,W*col,H*15)).save('work/pv1.png')
