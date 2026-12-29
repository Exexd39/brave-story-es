"""Subtítulos de las escenas animadas (sp_*.jnz → .bsd): nodo de texto = [.. 0,0xffffff,0,0,255.0, texto, p1, p2, largo ..]."""
import os,sys,re,struct,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mapas as M
U=M.R+'/trabajo/iso/PSP_GAME/USRDIR/'; SIG=struct.pack('<5I',0,0xffffff,0,0,0x437f0000)
def nodos(b):
    """(base de la tabla de cadenas, [(sitio, desplazamiento, largo, texto)])"""
    T=struct.unpack_from('<I',b,16)[0]; H=[]
    for m in re.finditer(re.escape(SIG),b):
        if m.end()%4==0: t,p1,p2,l=struct.unpack_from('<4I',b,m.end()); H.append((m.end(),t,l))
    H=[h for h in H if 0<h[1]<0x4000 and h[2]&0xffff]
    if not H: return 0,[]
    mejor=(0,0)
    for i0 in range(T,len(b)-1):
        if b[i0]==0 and (i0==T or b[i0+1]):
            n=sum(1 for o,t,l in H if i0+t+(l&0xffff)<len(b) and b[i0+t-1]==0 and b[i0+t+(l&0xffff)]==0 and b[i0+t:i0+t+(l&0xffff)].find(b'\0')<0)
            if n>mejor[0]: mejor=(n,i0)
    i0=mejor[1]; r=[]
    for o,t,l in H:
        s=b[i0+t:].split(b'\0')[0]
        if len(s)==l&0xffff: r.append((o,t,l,s))
    return i0,r
def lee():
    E={}
    for l in open(M.R+'/texto/escenas.txt',encoding='utf-8').read().split('\n'):
        if l and l[0]!='#': a,b=l.split('|',1); E[a]=b
    return E
CREDITO=re.compile(rb'Direc|Design|Okamoto')
def traduce(b,E,cod,aviso=print):
    """nuevo .bsd: los textos nuevos van al final de la tabla de cadenas; ajusta largo y centrado"""
    b=bytearray(b); i0,r=nodos(bytes(b)); n=0
    for o,t,l,s in r:
        x=s.decode('cp932').strip()
        if CREDITO.search(s): continue
        if x not in E: aviso('ESCENA SIN TRADUCIR',x); continue
        c=cod(E[x]); struct.pack_into('<I',b,o,len(b)-i0)
        b+=c+b'\0'; struct.pack_into('<H',b,o+12,len(c)); n+=1
        # x está en o-60 e y en o-44; la palabra de o-80 dice si x es el borde derecho (1) o el izquierdo (0)
        x0,y0=struct.unpack_from('<f',b,o-60)[0],struct.unpack_from('<f',b,o-44)[0]
        if y0 in(225.0,240.0,245.0) and 20<x0<480: struct.pack_into('<f',b,o-60,float(240+4*len(c) if struct.unpack_from('<I',b,o-80)[0]==1 else 240-4*len(c)))
        else: aviso('SIN POSICION',x,x0,y0)
    return bytes(b),n
if __name__=='__main__':
    import comun
    E=lee()
    for p in sorted(glob.glob(U+'sp_*.jnz')):
        d=M.des(open(p,'rb').read())
        for n,a,k in M.jnt(d):
            if n.endswith('.bsd'):
                b=d[a:a+k]; i0,r=nodos(b); print(n,hex(i0),len(r),traduce(b,E,comun.cod)[1])
                b2=traduce(b,E,comun.cod,lambda *a:None)[0]; i1,r1=nodos(b2)
                for x in r1: 
                    if not CREDITO.search(x[3]): print('   ',x[2]&0xffff,x[3][:60],[round(v) for v in struct.unpack_from('<20f',b2,x[0]-80) if 20<v<500][:3])
