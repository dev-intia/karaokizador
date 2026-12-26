# REFERENCIA, no se ejecuta tal cual: genera los subtítulos (.ass) del vídeo guía del medley
# a partir de med.json (los tiempos de cada sección, que escribe medley_mezcla.py).
# Enseña el acorde del compás en grande, la fila de 4 compases, el número de compás y el BPM,
# y al entrar la canción cantada, la letra como en la skill video-karaoke.
# `load` y `ts` venían del script de karaoke de aquella sesión: load(n) devuelve los versos
# con su tiempo (como lee_lrc de video-karaoke/scripts/karaoke.py) y ts() es t_ass().
import json,sys,re; sys.argv=["x",".","--corta"]
from build import load,ts
J=json.load(open("med.json")); ev=[]; add=lambda a,b,s,x: b>a and ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},{s},,0,0,0,,{x}")
def bars(t0,ts_,ch,title,bp):
    n=len(ch)
    for i,c in enumerate(ch):
        a,b=ts_[i],ts_[i+1]; add(a,b,"Head",f"{title}   ·   compás {i+1} de {n}   ·   {bp(i)} BPM"); add(a,b,"Big",c)
        row=i//4*4; add(a,b,"Row","     ".join(("{\\c&H40D0FF&\\b1}"+x+"{\\c&H909090&\\b0}") if row+k==i else x for k,x in enumerate(ch[row:row+4])))
b0,tR,tA,tB,off,bar=[J[k] for k in("B0","tR","tA","tB","off","bar")]
add(0,b0,"Head","Entre dos aguas   ·   entrada"); add(0,b0,"Big","♪")
bars(b0,[b0+i*8/3 for i in range(54)]+[tR],["Am","Bm","Am","B7"]*13+["B7 (corte)","B7"],"Entre dos aguas · rumba",lambda i:90)
bars(tR,[tR+i*8/3 for i in range(8)]+[tA],["Em","D","C","B7"]*2,"Entre dos aguas · cadencia",lambda i:90)
o=J["out_b"]; bars(tA,[tA+x for x in o[::4]],["Em","D","C","B7"]*2,"¡SUBE!  acelerando hacia 113",lambda i:round(240/(o[4*i+4]-o[4*i])))
v=off+6.11-.15
add(tB,v,"Head","Intro de Two Shoes   ·   113 BPM   ·   3 compases para respirar"); add(tB,tB+2*bar,"Big","♪  respira")
for q in range(4): add(tB+2*bar+q*bar/4,min(v,tB+2*bar+(q+1)*bar/4),"Big",str(4-q))
sync,_=load(2); ln=[(a+off,x) for a,x in sync if x]; bl=[a+off for a,x in sync if not x]; add(tB,v,"N1",ln[0][1]); add(tB,v,"N2",ln[1][1]); add(v,J["end"],"Head","Two Shoes (+1 tono, Em)   ·   The Cat Empire"); pend=v
for i,(a,x) in enumerate(ln):
    a=v if i==0 else a-.15; nx=ln[i+1][0]-.15 if i+1<len(ln) else J["end"]; b=min([nx]+[z for z in bl if z>a+.5])
    if nx-b<3 and i+1<len(ln): b=nx
    if b-a>9: b=a+6
    if a-pend>3:
        for j in range(2): add(pend,a,f"N{j+1}",ln[i+j][1])
        add(pend,a-3,"Cur","♪ solo: Em · D · C · B7" if a-pend>15 else "♪"); [add(a-3+q,a-2+q,"Cur",str(3-q)) for q in range(3)]
    elif i: add(a,b,"Prev",ln[i-1][1])
    add(a,b,"Cur",x); [add(a,b,f"N{j}",ln[i+j][1]) for j in(1,2) if i+j<len(ln)]; pend=b
add(pend,J["end"],"Cur","♪ final")
sty=lambda n,sz,c,mv,b=0:f"Style: {n},Arial,{sz},{c},{c},&H0,&H0,{b},0,0,0,100,100,0,0,1,0,0,8,60,60,{mv},1"
open("med.ass","w",encoding="utf8").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"+"\n".join([sty("Head",42,"&H00B0B0B0",50),sty("Big",230,"&H0040D0FF",330,-1),sty("Row",80,"&H00909090",800),sty("Prev",50,"&H00707070",240),sty("Cur",88,"&H0040D0FF",390,-1),sty("N1",60,"&H00F0F0F0",680),sty("N2",54,"&H00A0A0A0",830)])+"\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"+"\n".join(ev))
