"""elige.py segundos prefijo: pasa cada diálogo cuando sale la flecha y elige la última opción en los recuadros de respuesta"""
import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); a=sys.argv[1:]; sys.argv=sys.argv[:1]; from pp import *
from PIL import Image
T,P=float(a[0]),a[1]; t0=time.time(); k=0; V='trabajo/img/v.png'
P0=lambda c:170<c[0]<230 and 140<c[1]<200 and 90<c[2]<160
def mira():
    im=Image.open(V).convert('RGB').resize((480,272)); im.save(f'trabajo/img/{P}{k:02}.png')
    op=sum(P0(im.getpixel((x,y))) for x in range(130,350,10) for y in (97,137))>30 and not P0(im.getpixel((200,155)))
    fl=sum(1 for x in range(0,480) for y in range(40,272) if (lambda r,g,b:r>225 and 130<g<205 and b<60)(*im.getpixel((x,y))))
    return op,fl
while time.time()-t0<T:
    shot(V); op,fl=mira(); k+=1
    if op: print(k-1,'opciones',flush=True); press('down',3); time.sleep(.4); press('cross',3); time.sleep(.6)
    elif 15<fl<120: press('cross',3); time.sleep(.8)
    else: time.sleep(.15)
