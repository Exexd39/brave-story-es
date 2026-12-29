"""Portadas de capítulo (chapterNN.bsz): dibuja los títulos en español con los 16 dorados de cada portada."""
import glob,hashlib,math,os,struct,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mapas as M,imagen as I,comun as C
U=C.ISO+'USRDIR/'; TX=C.R+'/texto/capitulos.txt'
LETRAS=['/usr/share/fonts/noto/NotoSerif-SemiBold.ttf','/usr/share/fonts/noto/NotoSerif-Bold.ttf','/usr/share/fonts/TTF/liberation/LiberationSerif-Bold.ttf']
def lee():
    r={}
    for l in open(TX,encoding='utf-8').read().split('\n'):
        if l and l[0]!='#': n,a,b=l.split('|',2); r[int(n)]=(a,b)
    return r
def sitio(d):
    p=[x for x in range(0x800,0x2000,16) if d[x-8:x+4]==bytes.fromhex('000000ff000000ff00000000')]; assert len(p)==1
    return p[0]+0x400+16384     # paleta de 16 colores; los puntos van 64 bytes después
def franjas(d,o):
    """filas ocupadas por el título de arriba y por el de abajo en el original"""
    s=I.desordena(d[o+64:o+64+16384],128,128); f=[sum(s[y*128:y*128+128])>0 for y in range(128)]; g=[]
    for y in range(129):
        v=y<128 and f[y]
        if v and(not g or g[-1][1] is not None): g.append([y,None])
        if not v and g and g[-1][1] is None: g[-1][1]=y
    x=min((s[y*128+i]&15 and i*2 or (s[y*128+i]>>4 and i*2+1) or 255) for y in range(128) for i in range(128) if s[y*128+i])
    return g,x
def dibuja(d,o,arriba,abajo,aviso=print):
    from PIL import Image,ImageDraw,ImageFont
    g,x0=franjas(d,o); corte=g[0][1]; E=4; im=Image.new('L',(256*E,128*E)); D=ImageDraw.Draw(im); ruta=next(f for f in LETRAS if os.path.exists(f)); x0=min(x0,6)
    def pon(t,y0,y1,tope,ancho=250):
        z=tope
        while True:
            F=ImageFont.truetype(ruta,int(z*E)); b=D.textbbox((0,0),t,font=F)
            if b[2]-b[0]<=(ancho-x0)*E: break
            z-=.5
        as_,de=F.getmetrics(); alto=D.textbbox((0,0),'H',font=F); m=(y0+y1)/2*E; D.text((x0*E-b[0],m-(alto[1]+alto[3])/2),t,font=F,fill=255); return z
    pon(arriba,g[0][0],g[0][0]+min(20,g[0][1]-g[0][0]),25)
    L=abajo.split('/'); ini=max(corte+4,56)
    if len(L)==1: pon(L[0],ini+12,ini+52,30)
    else:
        z=min(pon_med(D,ImageFont,ruta,t,E,250-x0,26) for t in L); pon(L[0],ini,ini+34,z); pon(L[1],ini+32,ini+66,z)
    p=im.resize((256,128),Image.BOX).load(); s=bytearray(16384)
    for y in range(128):
        for x in range(256):
            c=p[x,y]/255
            if not c: continue
            br=12.3+1.6*math.sin(x*.21+y*.13)*math.cos(y*.37-x*.05)+1.1*math.sin(x*.9+y*1.7); v=max(1,min(15,round(c*br))) if c>.04 else 0
            s[y*128+x//2]|=v<<(4*(x&1))
    return I.ordena(bytes(s),128,128)
def pon_med(D,ImageFont,ruta,t,E,ancho,tope):
    z=tope
    while D.textlength(t,font=ImageFont.truetype(ruta,int(z*E)))>ancho*E: z-=.5
    return z
def hace(n,arriba,abajo):
    """archivo chapterNN.bsz nuevo (guardado en caché: así la ISO se puede armar aunque falte la letra)"""
    b=open(U+f'chapter{n:02}.bsz','rb').read(); k=hashlib.sha1(b+open(os.path.abspath(__file__),'rb').read()+f'{arriba}|{abajo}'.encode()).hexdigest(); p=C.R+'/trabajo/cache/cap'+k
    if os.path.exists(p): return open(p,'rb').read()
    d=bytearray(M.des(b)); o=sitio(d); d[o+64:o+64+16384]=dibuja(bytes(d),o,arriba,abajo); r=M.com(bytes(d)); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(r); return r
if __name__=='__main__':
    from PIL import Image
    H=Image.new('RGB',(4*260,4*132),(60,60,90))
    for n,(a,b) in lee().items():
        d=M.des(hace(n,a,b)); o=sitio(d); P=[tuple(d[o+4*i:o+4*i+3]) for i in range(16)]; s=I.desordena(d[o+64:o+64+16384],128,128); im=Image.new('RGB',(256,128)); im.putdata([P[v] for q in s for v in(q&15,q>>4)]); H.paste(im,(n%4*260,n//4*132)); print(n,franjas(M.des(open(U+f'chapter{n:02}.bsz','rb').read()),o))
    H.resize((2080,1056)).save(sys.argv[1])
