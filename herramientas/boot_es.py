"""Mete los menús en español en BOOT.BIN. Lo que no cabe en su sitio se muda a la zona de kanji de la fuente (sin uso)."""
import os,sys,re,json,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bootstr as B, comun as C, dialogo as D
BOLSA=(0x190020,0x1a0020); UTF8={144}|set(range(163,229))  # ficha de guardado: la escribe la PSP, no el juego, y va en UTF-8
RES={k for k in range(578,781)}  # libro de misiones
_o=[x[2] for x in json.load(open(C.R+'/trabajo/boot.json'))]
TIT={k for k in RES if '\n' not in _o[k] and len(_o[k])<=24 and _o[k][-1:]!='.'}  # títulos y lugares: una sola línea
def referencias(b):
    """dirección -> (se puede mudar, [sitios]); analiza HI16/LO16 por grupos como el cargador de la PSP"""
    u=lambda o:struct.unpack_from('<I',b,o)[0]; sh=u(32); n=struct.unpack_from('<H',b,48)[0]; T={}; malos=set()
    def add(d,s): T.setdefault(d,[]).append(s)
    for i in range(n):
        s=struct.unpack_from('<10I',b,sh+40*i)
        if s[1]!=0x700000a0: continue
        G=[]; his=[]; los=[]
        for o in range(s[4],s[4]+s[5],8):
            r,inf=struct.unpack_from('<II',b,o); t=inf&0xff
            if t==2: add(u(r+B.OFF),('w',r))
            elif t==5:
                if los: G.append((his,los)); his=[]; los=[]
                his.append(r)
            elif t==6: los.append(r)
        if los: G.append((his,los))
        for his,los in G:
            H={struct.unpack_from('<H',b,h+B.OFF)[0] for h in his}; ds=set()
            for l in los:
                lo=struct.unpack_from('<h',b,l+B.OFF)[0]
                for h in H: ds.add(((h<<16)+lo)&0xffffffff)
            reg={(u(h+B.OFF)>>16)&31 for h in his}; ok=len(ds)==1 and all((u(l+B.OFF)>>26)==9 and ((u(l+B.OFF)>>21)&31) in reg for l in los) and all((u(h+B.OFF)>>26)==15 for h in his)
            for d in ds:
                add(d,('hl',tuple(his),tuple(los)))
                if not ok: malos.add(d)
    return T,malos
def lee(ruta=None):
    E={}
    for l in open(ruta or C.R+'/texto/boot.txt',encoding='utf-8').read().split('\n'):
        if l and l[0]!='#': i,x=l.split('|',1); E[int(i)]=x
    return E
def envuelve(i,x):
    x=x.replace('//','\x02')
    if i in RES-TIT and '/' not in x:
        L=D.ajusta(x,20); x='/'.join(L)
    return x.replace('/','\n').replace('\x02','/')
def cad(s):
    """texto -> bytes, con los códigos de color del libro de misiones"""
    return b''.join(b'\x1bc1' if p=='[' else b'\x1bcD' if p==']' else C.cod(p) for p in re.split(r'([\[\]])',s))
def lista():
    r=json.load(open(C.R+'/trabajo/boot.json')); o=[]
    for a,k,t,n,dentro in r:
        if t.endswith('PRESS START BUTTON'): d=len(t.encode('cp932','replace')); a2=dentro[0]; k-=a2-a; a=a2; t='PRESS START BUTTON'
        o.append((a,k,t))
    o.append((NADA[0],22,'Nothing equipped'))
    return o
def cuerpo_mente(boot):
    """el programa arma "body" y "mind" con números (4 letras); aquí se reescribe ese trozo para "cuerpo" y "mente" """
    u=lambda a:struct.unpack_from('<I',boot,a+B.OFF)[0]; w=lambda t:struct.unpack('<HH',t)
    assert u(0x71698)==0x3c047964 and u(0x716ac)==0x3c04646e and u(0x1154a4)==0x716ac
    lui=lambda v:0x3c040000|v; ori=lambda v:0x34840000|v; a1=lambda t:0x34050000|int.from_bytes(t,'little'); b=lambda de,a:0x10000000|((a-de-4)>>2)
    (l1,h1),(l2,h2)=w(b'cuer'),w(b'ment')
    N=[lui(h1),ori(l1),b(0x716a0,0x716b4),a1(b'po'),   # cuerpo
       lui(h2),ori(l2),a1(b'e'),                       # mente (0x716a8)
       0xafa40000,b(0x716b8,0x7174c),0xafa50004]       # sw a0,0(sp); b fin; sw a1,4(sp)
    struct.pack_into('<10I',boot,0x71698+B.OFF,*N); struct.pack_into('<I',boot,0x1154a4+B.OFF,0x716a8)
VENTANAS=[ # (dirección, valor original, valor nuevo): recuadros que se quedaban angostos en español (8 puntos por letra)
    (0x5c4b4,0x26d60038,0x26d60050),   # menú principal: la segunda columna empieza 80 puntos después, no 56
    (0x5c928,0x26d60038,0x26d60050),   # lo mismo al abrir y cerrar
    (0x111270,128,152),                # y su recuadro es 24 más ancho
    (0x97724,0x26940040,0x2694004a),   # menú de combate: segunda columna 10 puntos más allá
    (0x117a68,120,132),
    (0x10f330,64,80),                  # posada
    (0x10f480,64,88),                  # gremio
    (0x10f6bc,64,80),                  # tienda de accesorios
    (0x111970,80,88),                  # Otros
    (0x112030,160,168),                # Libros
]
def ventanas(boot):
    for a,v,n in VENTANAS:
        assert struct.unpack_from('<I',boot,a+B.OFF)[0]==v,hex(a); struct.pack_into('<I',boot,a+B.OFF,n)
NADA=(0x1cc65c,0x1cc6e4,0x1cc764)          # "Nothing equipped" va dentro de tres fichas de objeto vacío (nombre de 22)
def mete(boot,E,aviso=print):
    T,malos=referencias(bytes(boot)); L=lista(); p,z=BOLSA; mud=0; ya={}
    for d,v in((0x10d638,b'An %s'),(0x10d640,b'A %s')):   # el inglés antepone A/An al objeto; en español va solo
        assert boot[d+B.OFF:d+B.OFF+len(v)+1]==v+b'\0'; boot[d+B.OFF:d+B.OFF+len(v)]=b'%s'.ljust(len(v),b'\0')
    cuerpo_mente(boot); ventanas(boot)
    for i,x in sorted(E.items()):
        a,k,t=L[i]; s=envuelve(i,x).encode('utf-8') if i in UTF8 else cad(envuelve(i,x))
        fa=sorted(re.findall('%[-.0-9]*[a-z]|@v.',t)); fb=sorted(re.findall('%[-.0-9]*[a-z]|@v.',x))
        if fa!=fb: aviso('CODIGOS',i,repr(t),x); continue
        if len(s)<k: boot[a+B.OFF:a+B.OFF+k]=s+b'\0'*(k-len(s)); continue
        R=T.get(a)
        if not R or a in malos: aviso('NO CABE',i,k-1,len(s),x,'refs',len(R or [])); continue
        if s in ya: d=ya[s]
        else:
            d=p; ya[s]=d; p+=(len(s)+4)&~3; assert p<z
            boot[d+B.OFF:d+B.OFF+len(s)+1]=s+b'\0'
        hi=((d+0x8000)>>16)&0xffff; lo=d&0xffff; mud+=1
        for r in R:
            if r[0]=='w': struct.pack_into('<I',boot,r[1]+B.OFF,d)
            else:
                for h in r[1]: struct.pack_into('<H',boot,h+B.OFF,hi)
                for l in r[2]: struct.pack_into('<H',boot,l+B.OFF,lo)
    for a in NADA[1:]: boot[a+B.OFF:a+B.OFF+22]=boot[NADA[0]+B.OFF:NADA[0]+B.OFF+22]
    return mud,p-BOLSA[0]
if __name__=='__main__':
    boot=bytearray(open(B.B,'rb').read()); C.fuente(boot); E=lee(); L=lista(); print(mete(boot,E))
    for i,x in E.items():
        a,k,t=L[i]; y=envuelve(i,x); w=y.split('\n'); an=max(D.ancho(q) for q in w); ao=max(D.ancho(re.sub(r'\\x1bc.','',q)) for q in t.split('\n'))
        if i in RES:
            m=6 if ':' not in t and L[i][2].count('\n')>=0 else 5
            if an>24 or len(w)>6: print('MISION',i,len(w),an,w)
        elif len(w)>t.count('\n')+1: print('LINEAS',i,repr(t),repr(y))
        elif an>ao+3 and an>12: print('ANCHO',i,ao,an,repr(t),repr(y))
