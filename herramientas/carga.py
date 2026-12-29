"""carga.py: desde el arranque salta la introducción, llega al título y carga la primera partida guardada"""
import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); sys.argv=sys.argv[:1]; from pp import *
from PIL import Image
V='trabajo/img/v.png'
def titulo():   # letras rojas de BRAVE STORY arriba
    shot(V); im=Image.open(V).convert('RGB').resize((480,272)); p=[im.getpixel((x,y)) for x in range(20,460,4) for y in range(40,70,3)]
    return sum(r>180 and g<70 and b<80 for r,g,b in p)
t=time.time(); n=0
while time.time()-t<70:
    n=titulo()
    if n>150: break
    press('cross',3); time.sleep(1.2)
print('título a los',round(time.time()-t),n)
time.sleep(1); press('start',3); time.sleep(3); press('cross',3); time.sleep(4); press('cross',3); time.sleep(6); press('circle',3); time.sleep(4); shot('trabajo/img/t0.png')
