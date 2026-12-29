"""sigue.py segundos cada prefijo [abajo]: sigue avanzando desde donde esté la partida, con capturas; con abajo elige la segunda opción"""
import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); a=sys.argv[1:]; sys.argv=sys.argv[:1]; from pp import *
T,c,P=float(a[0]),float(a[1]),a[2]; t0=time.time(); k=0; sig=0
while time.time()-t0<T:
    if time.time()-t0>=sig: shot(f'trabajo/img/{P}{k:02}.png'); k+=1; sig+=c
    if len(a)>3: press('down',2); time.sleep(.15)
    press('cross',2); time.sleep(.2 if len(a)>3 else .12)
