"""Letreros de combate (btl_sysdata.jnz): los rehace en español con la letra del juego, en el mismo sitio y con los mismos tonos."""
import collections,hashlib,os,struct,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mapas as M,imagen as I,comun as C
U=C.ISO+'USRDIR/'; TX=C.R+'/texto/letreros.txt'
def lee():
    r=[]
    for l in open(TX,encoding='utf-8').read().split('\n'):
        if l and l[0]!='#': a,b,z=l.split('|'); r.append((a,b,tuple(map(int,z.split()))))
    return r
def letra():
    b=bytearray(open(C.ISO+'SYSDIR/BOOT.BIN','rb').read()); C.fuente(b)
    def g(ch):
        q=C.T.get(ch,ord(ch)); k=q-0x21 if q<0x7f else 94+q-0xa1; o=0x1398a0+(k//4)*256; x0=(k%4)*8
        return [[(b[o+y*16+(x0+x)//2]>>(4*(x&1)))&15 for x in range(8)] for y in range(16)]
    return g
def texto(t,w,h,g):
    """el texto como imagen de w×h (0-255), con la letra del juego ampliada"""
    from PIL import Image,ImageFilter
    im=Image.new('L',(8*len(t),16)); px=im.load()
    for i,ch in enumerate(t):
        if ch==' ': continue
        for y,f in enumerate(g(ch)):
            for x,v in enumerate(f): px[i*8+x,y]=v*17
    im=im.crop(im.getbbox()); an=min(w,round(len(t)*11.5)); al=min(h,20 if any(c in 'ÁÉÍÓÚ¡¿' or c in 'gjpqy' for c in t) else 18)
    G=im.resize((im.width*8,im.height*8),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)).point(lambda v:max(0,min(255,(v-128)*4)))
    G=G.resize((an,al),Image.BOX); R=Image.new('L',(w,h)); R.paste(G,((w-an)//2,(h-al)//2)); return R
def cambia(d):
    n,o,k=M.jnt(bytes(d))[0]; b=d[o:o+k]; bits,w,h,oo,t,p=I.abre_img(b)[0]; s=I.desordena(b[oo:oo+t],w//2,h); q=[[v for x in s[y*w//2:(y+1)*w//2] for v in(x&15,x>>4)] for y in range(h)]; g=letra()
    for en,es,(x0,y0,x1,y1) in lee():
        c=collections.Counter(q[y][x] for y in range(y0,y1) for x in range(x0,x1)); lleno=max((14,15),key=lambda v:c[v]); borde=max((5,8,10),key=lambda v:c[v]); W,H=x1-x0,y1-y0
        a=texto(es,W-2,H-2,g).load(); A=[[a[x-1,y-1] if 0<x<W-1 and 0<y<H-1 else 0 for x in range(W)] for y in range(H)]
        for y in range(H):
            for x in range(W):
                v=A[y][x]; cerca=max(A[j][i] for j in range(max(0,y-1),min(H,y+2)) for i in range(max(0,x-1),min(W,x+2)))
                q[y0+y][x0+x]=lleno if v>190 else 14 if v>140 else 13 if v>85 else borde if cerca>85 else 0
    s=bytes(q[y][x]|q[y][x+1]<<4 for y in range(h) for x in range(0,w,2)); d[o+oo:o+oo+t]=I.ordena(s,w//2,h); return d
def hace():
    b=open(U+'btl_sysdata.jnz','rb').read(); p=C.R+'/trabajo/cache/let'+hashlib.sha1(b+open(os.path.abspath(__file__),'rb').read()+open(TX,'rb').read()).hexdigest()
    if os.path.exists(p): return open(p,'rb').read()
    r=M.com(bytes(cambia(bytearray(M.des(b))))); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(r); return r
if __name__=='__main__':
    from PIL import Image
    R=Image.new('RGB',(1040,520),(60,60,90))
    for i,c in enumerate((open(U+'btl_sysdata.jnz','rb').read(),hace())):
        d=M.des(c); n,o,k=M.jnt(d)[0]; b=d[o:o+k]; bits,w,h,oo,t,p=I.abre_img(b)[0]; s=I.desordena(b[oo:oo+t],w//2,h); P=[tuple(b[p+4*j:p+4*j+4]) for j in range(16)]; im=Image.new('RGBA',(w,h)); im.putdata([P[v] for x in s for v in(x&15,x>>4)]); im=im.resize((512,512),0); R.paste(im,(i*524,4),im)
    R.save(sys.argv[1])
