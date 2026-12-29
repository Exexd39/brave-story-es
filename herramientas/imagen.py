"""Texturas de 8 bits con paleta de 256 colores y bloques de 16x8 (formato PSP)."""
import struct
def desordena(d,w,h):
    o=bytearray(w*h); p=0
    for by in range(0,h,8):
        for bx in range(0,w,16):
            for y in range(8): o[(by+y)*w+bx:(by+y)*w+bx+16]=d[p:p+16]; p+=16
    return bytes(o)
def ordena(d,w,h):
    o=bytearray()
    for by in range(0,h,8):
        for bx in range(0,w,16):
            for y in range(8): o+=d[(by+y)*w+bx:(by+y)*w+bx+16]
    return bytes(o)
def abre_img(b):
    """contenedor 'IMG ': [(bits, ancho, alto, puntos, largo, paleta)]; los puntos van en bloques de 16x8 bytes"""
    np,pp,ni,pi=struct.unpack_from('<4I',b,16); r=[]
    for i in range(ni):
        _,t,_,o,f,w=struct.unpack_from('<6I',b,pi+32*i); bits={0x8004:4,0x8005:8}[f]; r.append((bits,w,t*8//bits//w,o,t,struct.unpack_from('<4I',b,pp+32*(i if i<np else 0))[3]))
    return r
