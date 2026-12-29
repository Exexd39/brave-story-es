"""juega.py segundos cada: desde el arranque llega a la partida nueva y avanza solo, con una captura cada tantos segundos"""
import sys,time,io; sys.path.insert(0,__file__.rsplit('/',1)[0]); a=sys.argv[1:]; sys.argv=sys.argv[:1]; from pp import *
from PIL import Image
V='trabajo/img/v.png'
def ve(): shot(V); return Image.open(V).convert('RGB').resize((96,54))
def pergamino(im): p=list(im.getdata()); return sum(170<r<230 and 140<g<200 and 90<b<160 and r-b>45 for r,g,b in p)/len(p)
t0=time.time()
while time.time()-t0<90:
    f=pergamino(ve())
    if f>.55: break
    press('start',3); time.sleep(1.2)
    if pergamino(ve())>.55: break
    press('cross',3); time.sleep(1.5)
print('pantalla de nombres a los',round(time.time()-t0),'s',flush=True); time.sleep(1)
for _ in range(2):
    for b in('up','left','cross'): press(b,3); time.sleep(.5)
    time.sleep(1.5)
shot('trabajo/img/q2.png'); press('cross',3)
T,c=float(a[0]),float(a[1]); t0=time.time(); k=n=0; sig=c
while time.time()-t0<T:
    press('cross',2); time.sleep(.12); n+=1
    if n%9==0: press('down',2); time.sleep(.1)
    if time.time()-t0>sig and k<60: shot(f'trabajo/img/p{k:02}.png'); k+=1; sig+=c
