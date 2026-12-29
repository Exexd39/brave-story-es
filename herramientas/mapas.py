"""Lee los mapas .bmd: zonas, bloque de guiones de cada zona y los textos de cada guion."""
import struct,re,glob,os,lzma
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
u=lambda b,o:struct.unpack('<I',b[o:o+4])[0]
def zonas(b):
    """desplazamientos de las zonas del mapa (las que tienen bloque de guiones)"""
    r=[]
    for i in range(25):
        q=u(b,0x1e4+4*i)
        if 0x248<=q<len(b)-0x230 and q not in r:
            a=u(b,q+0x15c); z=u(b,q+0x1f0)
            if q<a<z<=len(b): r.append(q)
    return r
def bloque(b,q):
    """(inicio, fin) del bloque de guiones de la zona; el puntero siguiente está en q+0x1f0"""
    return u(b,q+0x15c),u(b,q+0x1f0)
CAB=re.compile(rb'\x05\0\0\0\0\0\0\0(.)\0\0\0(.)\0\0\0(....)(?=\x5d\0\0\x80\0....\0\0\0\0)',re.S)
def entradas(b,a,z):
    r=[]; o=a
    while True:
        m=CAB.search(b,o,z+13)
        if not m or m.start()>=z: return r
        t=u(m[3],0); r.append((m.end(),t)); o=m.end()+t
def des(c):
    z=struct.unpack('<Q',c[5:13])[0]; d=lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(c); assert len(d)==z; return d
FIL=[{'id':lzma.FILTER_LZMA1,'dict_size':1<<23,'lc':3,'lp':0,'pb':2,'mode':lzma.MODE_NORMAL,'nice_len':273,'mf':lzma.MF_BT4,'depth':1000}]
def com(d):
    c=lzma.compress(d,format=lzma.FORMAT_ALONE,filters=FIL); c=c[:5]+struct.pack('<Q',len(d))+c[13:]; return c+b'\0'*(-len(c)%4)
def jnt(b):
    n=u(b,0x18); r=[]
    for i in range(n):
        e=b[0x20+i*0x28:0x48+i*0x28]; r.append((e[:32].split(b'\0')[0].decode('latin1'),)+struct.unpack('<2I',e[32:40]))
    return r
TX=re.compile(rb'(?:[\x20-\x7e\n]|\x81[\x40-\xfc]|[\x82-\x9f][\x40-\xfc])+')
def ranuras(d):
    """[(desplazamiento, largo de la ranura, código, texto)] de un guion BSS"""
    r=[]; o=8
    while o+8<=len(d):
        op,ar=struct.unpack('<2i',d[o:o+8])
        if op in(20,21) and o+108<=len(d) and d[o+8]:
            m=TX.match(d,o+8)
            if m and m.end()<o+108 and not any(d[m.end():o+108]) and len(m[0])>0: 
                r.append((o+8,100,op,m[0])); o+=108
                if op==21:
                    m=TX.match(d,o+4)
                    if m and m.end()<o+36 and not any(d[m.end():o+36]): r.append((o+4,32,210,m[0]))
                    o+=36
                continue
        if op==22 and 0<=ar<8 and o+8<len(d) and d[o+8]:
            p=o+8; k=[]
            while p+32<=len(d):
                m=TX.match(d,p)
                if not m or m.end()>=p+32 or any(d[m.end():p+32]): break
                k.append((p,32,op,m[0])); p+=32
            if k: r+=k; o=p; continue
        o+=4
    return r
if __name__=='__main__':
    tot=0
    for p in sorted(glob.glob(R+'/trabajo/dec/*.bmd')):
        b=open(p,'rb').read(); Q=zonas(b); f=os.path.basename(p); l=[]
        for q in Q:
            a,z=bloque(b,q); E=entradas(b,a,z); l.append((hex(q),hex(a),hex(z),len(E))); tot+=len(E)
        print(f,l)
    print(tot)
