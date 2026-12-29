"""Relee una ISO terminada y comprueba que se abre todo y qué textos siguen en inglés."""
import sys,os,re,glob,struct,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mapas as M, comun as C, iso_patch as I, construye as K
def archivos(iso):
    f=open(iso,'rb'); f.seek(16*2048); r=f.read(2048)[156:190]
    for p,e,n,fl,_ in I.walk(f,struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0]):
        if not fl&2: yield p,e,n
def main(iso):
    X=K.dialogos(); ES={v for v in X.values()}; EN={k[0] for k,v in X.items() if v!=k[0]}
    f=open(iso,'rb'); tot=es=0; ing=collections.Counter(); sin=collections.Counter(); mal=0
    def guion(b,b0,donde):
        """cada ranura de texto del original debe llevar ahora su traducción, y el resto seguir idéntico"""
        nonlocal tot,es,mal
        r=bytearray(b0)
        for a,k,op,s in M.ranuras(b0):
            tot+=1; x=X.get((s,k)); y=b[a:a+k].split(b'\0')[0]
            if x is None: sin[s.decode('cp932')]+=1; x=s
            if y==x: es+=1
            else: ing[donde]+=1
            r[a:a+k]=b[a:a+k]
        if bytes(r)!=b: print('CÓDIGO TOCADO',donde); mal+=1
    for p,e,n in archivos(iso):
        g=p.rsplit('/',1)[-1]; f.seek(e*2048)
        if g.endswith('.bmd'):
            b=f.read(n); o=open(K.US+g,'rb').read()
            if struct.unpack_from('<I',b,8)[0]!=n: print('TAMAÑO',g); mal+=1
            usados=[]
            for q in M.zonas(o):
                a0,z0=M.bloque(o,q); E0=M.entradas(o,a0,z0); a,z=M.bloque(b,q)
                if z<a or a!=a0: z=len(b)
                E=M.entradas(b,a,z)[:len(E0)]; E and usados.append((a,E[-1][0]+E[-1][1],q))
                if len(E)!=len(E0): print('ENTRADAS',g,hex(q),len(E),len(E0)); mal+=1
                for (x,t),(x0,t0) in zip(E,E0):
                    d=M.des(b[x:x+t]); d0=M.des(o[x0:x0+t0])
                    if len(d)!=len(d0): print('LARGO',g,hex(q)); mal+=1
                    if d[:4]==b'JNT\0':
                        for nom,oo,k in M.jnt(d):
                            if d[oo:oo+4]==b'BSS\0': guion(d[oo:oo+k],d0[oo:oo+k],g)
            usados.sort()
            for (a,z,q),(a2,z2,q2) in zip(usados,usados[1:]):
                if z>a2: print('SE PISAN',g,hex(q),hex(q2)); mal+=1
        elif re.match(r'scr\d+.*jnz|map_common.jnz',g):
            d=M.des(f.read(n)); d0=M.des(open(K.US+g,'rb').read())
            for nom,oo,k in M.jnt(d):
                if d[oo:oo+4]==b'BSS\0': guion(d[oo:oo+k],d0[oo:oo+k],g)
        elif g.startswith('sp_') and g.endswith('.jnz'):
            d=M.des(f.read(n)); [None for nom,oo,k in M.jnt(d) if oo+k>len(d) and print('SP',g,nom)]
    print('textos',tot,'como en texto/',es,'distintos',sum(ing.values()),dict(ing),'sin traducción',sum(sin.values()),list(sin)[:12],'errores',mal)
main(sys.argv[1] if len(sys.argv)>1 else C.R+'/salida/Brave_Story_ES.iso')
