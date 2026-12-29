"""Codificación de textos y fuente con acentos."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ISO=R+'/trabajo/iso/PSP_GAME/'
T={'á':0xa2,'é':0xa3,'í':0xa4,'ó':0xa5,'ú':0xa6,'ñ':0xa7,'ü':0xa8,'¡':0xa1,'¿':0xbf,'Á':0xc1,'É':0xc9,'Í':0xcd,'Ñ':0xd1,'Ó':0xd3,'Ú':0xda,'Ü':0xdc}
def cod(s): return b''.join(bytes([T[c]]) if c in T else c.encode('cp932') for c in s.replace('[','【').replace(']','】'))
def fuente(boot):
    """dibuja las letras con acento sobre las de katakana de medio ancho (que el juego no usa)"""
    B=0x1398a0
    def idx(c): return c-0x21 if c<0x7f else 94+c-0xa1
    def lee(c):
        k=idx(c); o=B+(k//4)*256; x0=(k%4)*8
        return [[(boot[o+y*16+(x0+x)//2]>>(4*(x&1)))&15 for x in range(8)] for y in range(16)]
    def pon(c,g):
        k=idx(c); o=B+(k//4)*256; x0=(k%4)*8
        for y in range(16):
            for x in range(0,8,2): boot[o+y*16+(x0+x)//2]=g[y][x]|g[y][x+1]<<4
    filas=lambda *t:[[{' ':0,'.':5,':':10,'#':15}[c] for c in s.ljust(8)] for s in t]
    AG=filas('    :#: ','   :#:  ','   ..   '); TI=filas('  :#. #.',' .#:##: ',' .. ..  '); DI=filas('  ## ## ','  ## ## ','        ')
    def acento(ch,c,ac,may=False,punto=False):
        g=lee(ord(ch))
        if punto:
            for y in range(5): g[y]=[0]*8
        if may:
            t=[y for y in range(16) if any(g[y])]; q=[t[len(t)//3],t[len(t)//3*2]]; g=[[0]*8]*2+[f for y,f in enumerate(g) if y not in q]; g=[list(f) for f in g]
        top=next(y for y in range(16) if any(g[y])); y0=max(0,top-len(ac))
        for i,f in enumerate(ac):
            if y0+i<top or not any(f):
                for x in range(8): g[y0+i][x]=max(g[y0+i][x],f[x])
        pon(c,g)
    for a,b in zip('áéóú','aeou'): acento(b,T[a],AG)
    acento('i',T['í'],AG,punto=True); acento('n',T['ñ'],TI); acento('u',T['ü'],DI)
    for a,b in zip('ÁÉÍÓÚ','AEIOU'): acento(b,T[a],AG[:2],may=True)
    acento('N',T['Ñ'],TI[:2],may=True); acento('U',T['Ü'],DI[:1],may=True)
    for a,b in (('¿','?'),('¡','!')):
        g=[f[::-1] for f in lee(ord(b))[::-1]]; t=[y for y in range(16) if any(g[y])]; d=14-t[-1]; pon(T[a],[g[y-d] if 0<=y-d<16 else [0]*8 for y in range(16)])
