"""avanza.py segundos cada n: pulsa ✕ sin parar y captura cada tantos segundos (p0.png...)"""
import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0]); a=sys.argv[1:]; sys.argv=sys.argv[:1]; from pp import *
T,c=float(a[0]),float(a[1]); t0=time.time(); k=0; sig=c
while time.time()-t0<T:
    press('cross',2); time.sleep(.12)
    if time.time()-t0>sig and k<9: shot(f'trabajo/img/p{k}.png'); k+=1; sig+=c
