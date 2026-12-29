"""Recorre todos los guiones BSS del juego."""
import struct,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def jnt(b):
    n=struct.unpack('<I',b[0x18:0x1c])[0]; r=[]
    for i in range(n):
        e=b[0x20+i*0x28:0x48+i*0x28]; o,t=struct.unpack('<2I',e[32:40]); r.append((e[:32].split(b'\0')[0].decode('latin1'),b[o:o+t]))
    return r
def todos():
    for p in sorted(glob.glob(R+'/trabajo/maps/*.bmd_*')):
        b=open(p,'rb').read()
        if b[:4]==b'JNT\0':
            for n,d in jnt(b):
                if d[:4]==b'BSS\0': yield os.path.basename(p)+'/'+n,d
    for p in sorted(glob.glob(R+'/trabajo/sueltos/*.bss')+glob.glob(R+'/trabajo/sueltos/*.ssz')): yield os.path.basename(p),open(p,'rb').read()
