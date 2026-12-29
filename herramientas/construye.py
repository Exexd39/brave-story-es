"""Arma la ISO en español con lo que haya en texto/.  Uso: construye.py [salida.iso]"""
import os,sys,re,json,struct,glob,collections,hashlib,shutil,subprocess,textwrap,pickle
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comun as C, mapas as M, dialogo as D, auto as A, boot_es as BO, escenas as SC, capitulos as CP, letreros as LT, partes
R=C.R; US=C.ISO+'USRDIR/'; SAL=R+'/trabajo/sale/'; CACHE=R+'/trabajo/cache/'; LIM=0x2f0000
ORIG=next(iter(glob.glob(R+'/juego_og/*.iso')),None)
avisos=[]
def aviso(*a): avisos.append(' '.join(map(str,a))); print('AVISO',*a,flush=True)
def dialogos():
    """(texto inglés, ranura) -> bytes en español"""
    G,U=partes.unidades(); E=D.carga(); X={}
    for i,((t,k),g) in enumerate(U.items()):
        a=A.auto(t); e=E.get(i) or (a if a and a[:2]!='??' else None)
        if e is None: aviso('sin traducir',i); continue
        s=C.cod(e if g[3] in(22,210) else '\n'.join(D.equilibra(e)))
        if len(s)>=k: aviso('muy largo',i,e); continue
        X[t.encode('cp932'),k]=s
    return X
def cambia_bss(d,X):
    """cambia los textos de un guion BSS; devuelve (datos, cuántos)"""
    d=bytearray(d); n=0
    for a,k,op,s in M.ranuras(bytes(d)):
        x=X.get((s,k))
        if x is not None and x!=s: d[a:a+k]=x+b'\0'*(k-len(x)); n+=1
    return bytes(d),n
def entrada(a):
    """una entrada comprimida del mapa → (comprimida en español, cuántos textos)"""
    c,X=a; h=CACHE+hashlib.sha1(c+hashlib.sha1(pickle.dumps(sorted(X.items()))).digest()).hexdigest()
    if os.path.exists(h): z=open(h,'rb').read(); return z[4:],struct.unpack('<I',z[:4])[0]
    d=bytearray(M.des(c)); n=0
    if d[:4]==b'JNT\0':
        for nom,o,k in M.jnt(bytes(d)):
            if d[o:o+4]==b'BSS\0': d[o:o+k],m=cambia_bss(d[o:o+k],X); n+=m
    r=M.com(bytes(d)) if n else c
    open(h,'wb').write(struct.pack('<I',n)+r); return r,n
def textos_de(c,X):
    """solo los textos que usa esa entrada (para que la caché sirva aunque cambie otra cosa)"""
    d=M.des(c); r={}
    if d[:4]==b'JNT\0':
        for nom,o,k in M.jnt(d):
            if d[o:o+4]==b'BSS\0':
                for a,t,op,s in M.ranuras(d[o:o+k]):
                    if (s,t) in X: r[s,t]=X[s,t]
    return r
LUGAR={}
def nombre_mapa(b,f):
    s=bytes(b[0x180:0x1c0]).split(b'\0')[0]
    if not re.search(rb'[A-Za-z]{3}',s): return
    t=s.decode('cp932'); e=LUGAR.get(t)
    if not e: aviso('mapa sin nombre traducido',f,repr(t)); return
    c=C.cod(e); b[0x180:0x1c0]=c+b'\0'*(64-len(c))
def nombres_dentro(b,f):
    """nombres de las zonas del mapa (q+0x160) y de sus personajes (32 bytes), que van sin comprimir"""
    n=0; com=[(o,o+t) for q in M.zonas(b) for o,t in M.entradas(b,*M.bloque(b,q))]
    for i in range(25):
        q=struct.unpack_from('<I',b,0x1e4+4*i)[0]
        if 0x248<=q<len(b)-0x230:
            s=bytes(b[q+0x160:q+0x1a0]).split(b'\0')[0]
            if not re.fullmatch(rb'[ -~]{4,63}',s) or any(b[q+0x160+len(s):q+0x1a0]): continue
            t=s.decode('cp932','replace'); e=LUGAR.get(t)
            if not e: aviso('zona sin nombre traducido',f,repr(t)); continue
            c=C.cod(e); assert len(c)<64; b[q+0x160:q+0x1a0]=c+b'\0'*(64-len(c)); n+=1
    for t,e in LUGAR.items():
        v=t.encode('cp932'); c=C.cod(e); o=b.find(v+b'\0',0x248)
        while o>=0:
            if o%4==0 and b[o-1]==0 and (not any(b[o+len(v):o+32]) or b[o+32:o+48]==b'\xff'*16) and not any(x<=o<y for x,y in com) and len(c)<32: b[o:o+32]=c+b'\0'*(32-len(c)); n+=1
            o=b.find(v+b'\0',o+1)
    return n
def mapa(f,X,ex):
    b=bytearray(open(US+f,'rb').read()); orig=len(b); nombre_mapa(b,f); nombres_dentro(b,f); Q=M.zonas(b); tot=0; hue=[]; pend=[]
    for q in Q:
        a,z=M.bloque(b,q); E=M.entradas(b,a,z)
        if not E: continue
        T=[textos_de(bytes(b[o:o+t]),X) for o,t in E]; res=list(ex.map(entrada,[(bytes(b[o:o+t]),x) for (o,t),x in zip(E,T)]))
        if not sum(n for _,n in res): continue
        tot+=sum(n for _,n in res); s=b''; p=a
        for (o,t),(c,n) in zip(E,res): s+=bytes(b[p:o-4])+struct.pack('<I',len(c))+c; p=o+t
        s+=bytes(b[p:z]); s+=b'\0'*(-len(s)%16)
        pend.append((q,a,z,s))
    for q,a,z,s in pend:
        if len(s)<=z-a: b[a:z]=s+b'\0'*(z-a-len(s))
        else: hue.append([a,z])
    mud=0
    for q,a,z,s in sorted(pend,key=lambda p:-len(p[3])):
        if len(s)<=z-a: continue
        # hueco libre más ajustado; si no hay, al final del archivo
        H=[h for h in hue if h[1]-(h[0]+15&~15)>=len(s) and h[0]!=a]
        if H: h=min(H,key=lambda h:h[1]-h[0]); d=h[0]+15&~15; b[h[0]:h[1]]=b'\0'*(h[1]-h[0]); b[d:d+len(s)]=s; h[0]=d+len(s)
        else: b+=b'\0'*(-len(b)%16); d=len(b); b+=s
        struct.pack_into('<I',b,q+0x15c,d); mud+=1
    if len(b)!=orig: struct.pack_into('<I',b,8,len(b)); struct.pack_into('<I',b,16,len(b)-0x18)
    if len(b)>LIM: aviso('mapa demasiado grande',f,len(b))
    return bytes(b),tot,mud,orig
def tablas():
    """gamedata.jnt y data_character.jnt, en el sitio"""
    T=json.load(open(R+'/trabajo/tablas.json')); U,E=A.U,A.E; r={}; n=0
    for cont in('gamedata.jnt','data_character.jnt'):
        b=bytearray(open(US+cont,'rb').read()); J={nom:(o,k) for nom,o,k in M.jnt(bytes(b))}
        for f,a,k,t in T:
            if f not in J or U[f,t] not in E: continue
            e=E[U[f,t]]; e='\n'.join(textwrap.wrap(e,20,break_on_hyphens=False)) if '\n' in t else e   # sin salto en inglés: el juego corta solo a 20 letras
            s=C.cod(e); o=J[f][0]+a; v=t.encode('cp932')
            if bytes(b[o:o+len(v)])!=v: aviso('tabla movida',f,a,t); continue
            lim=k if k<=64 or f=='e_chara.dat' else k
            if len(s)>=lim: aviso('tabla: muy largo',f,e); continue
            b[o:o+k]=s+b'\0'*(k-len(s)); n+=1
        r[cont]=bytes(b)
    return r,n
def suelto(a):
    f,X=a; d=bytearray(M.des(open(US+f,'rb').read())); n=0
    for nom,o,k in M.jnt(bytes(d)):
        if nom.endswith(('.bss','.ssz')) and d[o:o+4]==b'BSS\0': d[o:o+k],m=cambia_bss(d[o:o+k],X); n+=m
    return f,(M.com(bytes(d)) if n else None),n
def escena(a):
    f,E=a; d=M.des(open(US+f,'rb').read()); J=M.jnt(d); n=0; P=[]
    for nom,o,k in J:
        x=d[o:o+k]
        if nom.endswith('.bsd'): x,m=SC.traduce(x,E,C.cod,aviso); n+=m
        P.append(x)
    if not n: return f,None,0
    ini=min(o for _,o,_ in J); h=bytearray(d[:ini]); p=ini; c=b''
    for i,x in enumerate(P):
        struct.pack_into('<2I',h,0x20+i*0x28+32,p,len(x)); x+=b'\0'*(-len(x)%16); c+=x; p+=len(x)
    r=bytearray(h+c)
    for q in range(4,0x18,4):  # tamaño total, si la cabecera lo lleva
        if struct.unpack_from('<I',d,q)[0]==len(d): struct.pack_into('<I',r,q,len(r))
    return f,M.com(bytes(r)),n
def main(iso,di=print):
    os.makedirs(SAL,exist_ok=True); os.makedirs(CACHE,exist_ok=True); F={}
    X=dialogos(); di('diálogos distintos',len(X))
    boot=bytearray(open(BO.B.B,'rb').read()); C.fuente(boot); EB=BO.lee(); L=BO.lista(); di('menús',len(EB),BO.mete(boot,EB,aviso))
    F['SYSDIR/BOOT.BIN']=F['SYSDIR/EBOOT.BIN']=bytes(boot)
    for i,x in EB.items():
        if 163<=i<=294: LUGAR[L[i][2].strip()]=x.strip()
    LUGAR.update(json.load(open(R+'/texto/mapas.json',encoding='utf-8')) if os.path.exists(R+'/texto/mapas.json') else {})
    t,n=tablas(); F.update({'USRDIR/'+k:v for k,v in t.items()}); di('tablas',n)
    for n,(x,y) in CP.lee().items(): F[f'USRDIR/chapter{n:02}.bsz']=CP.hace(n,x,y)
    F['USRDIR/btl_sysdata.jnz']=LT.hace(); di('portadas de capítulo',len(CP.lee()),'letreros de combate',len(LT.lee()))
    with ProcessPoolExecutor() as ex:
        m0=0
        for f in sorted(os.path.basename(p) for p in glob.glob(US+'*.bmd')):
            b,n,mud,orig=mapa(f,X,ex); F['USRDIR/'+f]=b; m0+=n
            if mud: di(f'  {f}: {n} textos, {mud} zonas mudadas, {orig} → {len(b)}')
        di('textos en mapas',m0)
        S=[f for f in sorted(os.path.basename(p) for p in glob.glob(US+'*.jnz')) if re.match(r'scr\d+|map_common',f)]
        for f,c,n in ex.map(suelto,[(f,X) for f in S]):
            if c: F['USRDIR/'+f]=c; di(' ',f,n)
        E=SC.lee()
        for f,c,n in ex.map(escena,[(os.path.basename(p),E) for p in sorted(glob.glob(US+'sp_*.jnz'))]):
            if c: F['USRDIR/'+f]=c; di(' ',f,n,'subtítulos')
    os.makedirs(os.path.dirname(iso) or '.',exist_ok=True); tmp=iso+'.tmp'; subprocess.run(['cp','--reflink=auto',ORIG,tmp],check=True); os.chmod(tmp,0o644); ar=[]
    for k,v in F.items():
        p=SAL+k.replace('/','__'); 
        if open(C.ISO+k,'rb').read()==v: continue
        open(p,'wb').write(v); ar+=['/PSP_GAME/'+k,p]
    subprocess.run([sys.executable,R+'/herramientas/iso_patch.py',tmp]+ar,check=True,stdout=subprocess.DEVNULL); os.replace(tmp,iso)
    di('ISO',iso,len(ar)//2,'archivos cambiados,',len(avisos),'avisos'); return avisos
if __name__=='__main__': main(os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else R+'/salida/Brave_Story_ES.iso')
