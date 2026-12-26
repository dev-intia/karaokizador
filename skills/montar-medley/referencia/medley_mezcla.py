# REFERENCIA, no se ejecuta tal cual: es el script con el que se mezcló el medley
# «Entre dos aguas × Two Shoes» (ver ejemplo_entre_dos_aguas_two_shoes.md), con las rutas quitadas.
# Qué hace: mide la rejilla de pulsos de la base a 90 BPM, corta la rumba en compases enteros,
# acelera la cadencia de 90 a 113 BPM en 32 pulsos (batería recolocada por semicorcheas, armonía
# estirada con WSOLA), pega Two Shoes subido un tono, iguala la sonoridad (LUFS), añade un clic
# en la transición y comprueba los ataques de batería contra el pulso teórico.
# ins.wav y voc.wav son Two Shoes (instrumentos sin batería, y voz) ya subidos 2 semitonos
# con la skill cambiar-tono.
import numpy as np,subprocess,librosa,soundfile as sf,json
SR=44100
M="RUTA/A/TUS/CANCIONES/"   # carpeta base de las canciones separadas
BK=M+"Entre dos aguas (base 90 BPM)/pistas/"; TS=M+"The Cat Empire - Two Shoes/pistas/"
def L(f,t=None):
    c=["ffmpeg","-v","error","-i",f]+(["-t",str(t)] if t else [])+["-ac","2","-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def fit(*a): n=min(map(len,a)); return [x[:n] for x in a]
def phase(y,bpm,a,b):   # fase fina de la rejilla por ataques
    on=librosa.onset.onset_strength(y=librosa.resample(y.mean(1),orig_sr=SR,target_sr=22050),sr=22050,hop_length=32,n_fft=512); t=np.arange(len(on))*32/22050; m=(t>=a)&(t<b)
    z=(on[m]*np.exp(-2j*np.pi*t[m]*bpm/60)).sum(); z2=(on[m]*np.exp(-2j*np.pi*t[m]*bpm/60*4)).sum(); per=60/bpm
    c=(-np.angle(z2)/(2*np.pi))%1*per/4; g=(-np.angle(z)/(2*np.pi))%1*per; k=np.round((g-c)/(per/4)); return (c+k*per/4)%per
bd,bh=fit(L(BK+"drums.mp3",420),(lambda a,b:a+b)(*fit(L(BK+"bass.mp3",420),L(BK+"other.mp3",420))))
per=60/90
p1=phase(bd,90,4,90); p2=phase(bd,90,303,346); print("fase rejilla base",p1,p2,"->",4.09%per)
# primer tiempo fuerte (4.09 aprox.) ajustado a la rejilla
near=lambda x,p: p+round((x-p)/per)*per
B0=near(4.09,p1); BC=near(302.76,p1); print("compás 1 en",B0,"cadencia en",BC)
T1=113.3; NB=32; RB=56
# mapa: 32 pulsos, periodo interpolado linealmente 60/90 -> 60/113.3
bp=np.linspace(90,T1,NB); dur=60/bp; out_b=np.r_[0,np.cumsum(dur)]
src_b=np.arange(NB+1)*per
def wsola(x,s0,N=2048,H=512,tol=400):
    n=int(out_b[-1]*SR); y=np.zeros((n+N,2)); w=np.hanning(N+1)[:N,None]; acc=np.zeros((n+N,1)); mono=x.mean(1); prev=None
    for o in range(-N//2,n,H):
        tc=(o+N/2)/SR; tgt=int((s0+np.interp(tc,out_b,src_b))*SR)-N//2
        if prev is None: p=tgt
        else:
            ref=mono[prev+H:prev+H+N]; seg=mono[tgt-tol:tgt+tol+N]
            c=np.correlate(seg,ref,"valid"); e=np.sqrt(np.convolve(seg**2,np.ones(N),"valid"))+1e-6; p=tgt-tol+int(np.argmax(c/e))
        a=max(0,-o); y[o+a:o+N]+=(x[p+a:p+N]*w[a:]); acc[o+a:o+N]+=w[a:]; prev=p
    return (y/np.maximum(acc,.1))[:n]
def slices(x,s0,pre=.006,fo=.008):
    n=int(out_b[-1]*SR); y=np.zeros((n+SR,2)); q=np.arange(0,NB,.25)
    for k in q:
        so=np.interp(k,np.arange(NB+1),out_b); eo=np.interp(k+.25,np.arange(NB+1),out_b); a=int((s0+k*per-pre)*SR); ln=int((eo-so+fo)*SR); f=int(fo*SR)
        g=x[a:a+ln].copy(); r=np.linspace(0,1,f)[:,None]; g[:f]*=r; g[-f:]*=r[::-1]; o=int((so-pre)*SR)
        if o<0: g=g[-o:]; o=0
        y[o:o+len(g)]+=g
    return y[:n]
acc=slices(bd,BC+NB*per)+wsola(bh,BC+NB*per)
base=bd+bh; S=lambda t:int(round(t*SR))
def join(a,b,f=.008):   # fundido corto en la unión; b trae f s de adelanto
    k=S(f); r=np.linspace(0,1,k)[:,None]; a=a.copy(); a[-k:]=a[-k:]*(1-r)+b[:k]*r; return np.r_[a,b[k:]]
f=.008
C4=4*per; RB=54
eda=base[:S(B0+52*C4)]                           # 52 compases de rumba, acaba en B7
h0=B0+107*C4; hold=base[S(h0-f):S(h0+C4)].copy() # compás 53: golpe de B7 y silencio en el 4º pulso
tt=np.arange(len(hold))/SR-f; hold*=np.interp(tt,[0,2*per,3*per-.03],[1,1,0])[:,None]
c0=B0+111*C4; print("compás 54 desde",c0,"-> cadencia",c0+C4,"=",BC)
cad=base[S(c0-f):S(BC+NB*per)]                   # compás 54 (B7 previo en la base) + cadencia a 90, seguido
eda=join(eda,hold)
part=join(eda,cad); tA=len(part)/SR
part=np.r_[part[:-S(.004)],part[-S(.004):]*np.linspace(1,1,S(.004))[:,None]]
k=S(.004); r=np.linspace(0,1,k)[:,None]; nxt=base[S(BC+NB*per):S(BC+NB*per)+k]; acc[:k]=nxt*(1-r)+acc[:k]*r
tail=np.zeros((S(.9),2)); part=np.r_[part,acc]; tB=len(part)/SR
fs=S(.12); part[-fs:]*=np.linspace(1,.0,fs)[:,None]**.7   # cierre del B7
# Two Shoes +1 tono
td,ti,tv=fit(L(TS+"drums.mp3"),L("ins.wav"),L("voc.wav"))
def lufs(x):
    sf.write("tmp.wav",x,SR,subtype="FLOAT"); e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i","tmp.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr; return float(e.split("I:")[-1].split("LUFS")[0])
DB=6.11; bar=240/T1; t0=tB-(3*bar and 0)   # tB = primer tiempo tras el B7
off=tB+3*bar-DB                               # instante del medley donde suena el segundo 0 de Two Shoes
l1,l2=lufs(part),lufs((td+ti)[S(8):S(110)]); g1=10**((-16-l1)/20); g2=10**((-16-l2)/20); print("LUFS",l1,l2)
n=S(off)+len(td)+10
def lay(*xs):
    y=np.zeros((n,2)); y[:len(part)]+=part*g1; o=S(off)
    for x in xs: y[o:o+len(x)]+=x*g2
    return y
click=np.zeros((n,2))
def ck(t,hi): m=np.arange(S(.04))/SR; s=np.sin(2*np.pi*(1800 if hi else 1200)*m)*np.exp(-m*110)*.22; a=S(t); click[a:a+len(s)]+=s[:,None]
for i in range(NB): ck(tA+out_b[i],i%4==0)
for i in range(8): ck(B0+52*C4+i*per,i%4==0)
for i in range(12): ck(tB+i*60/T1,i%4==0)
def save(y,name):
    pk=np.abs(y).max(); lim=.89
    sf.write("m.wav",y,SR,subtype="FLOAT"); subprocess.run(["ffmpeg","-v","error","-y","-i","m.wav","-af","alimiter=limit=0.89:attack=3:release=60:level=disabled","-ar","44100",name],check=True); print(name,"pico previo",round(float(pk),2))
inst=lay(td,ti); save(inst,"med_limpia.wav"); save(inst+click,"med_guia.wav"); save(lay(td,ti,tv),"med_voz.wav")
json.dump(dict(B0=B0,tR=B0+RB*4*per,tA=tA,tB=tB,off=off,bar=bar,out_b=list(out_b),end=n/SR),open("med.json","w")); print(json.load(open("med.json"))|{"out_b":out_b[-1]})
# comprobación: ataques de batería frente al pulso teórico en la subida
y=librosa.resample(slices(bd,BC+NB*per).mean(1),orig_sr=SR,target_sr=22050); on=librosa.onset.onset_detect(y=y,sr=22050,hop_length=64,units="time",backtrack=False)
d=[min(on-t,key=abs)*1000 for t in out_b[:-1]]; print("desv. ataques vs pulso (ms)",np.round(d,0))
Y=librosa.resample(bd[S(BC):S(BC+NB*per)].mean(1),orig_sr=SR,target_sr=22050); on=librosa.onset.onset_detect(y=Y,sr=22050,hop_length=64,units="time"); print("ídem a 90 (referencia)",np.round([min(on-t,key=abs)*1000 for t in src_b[:-1]],0))
