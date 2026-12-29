"""Textos de Brave Story en español: leer, revisar, guardar y deshacer.

Usa las mismas funciones que arman la ISO (corte de línea, letra, límites): lo que enseña la vista previa es
lo que se escribe en el juego. Los archivos son los de siempre: texto/d*.txt (diálogos), tablas*.txt (objetos,
monstruos, artes), boot.txt (menús), escenas.txt (subtítulos) y mapas.json (nombres de mapa).
"""
import collections, glob, json, os, re, sys, textwrap, threading, time
RAIZ=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,RAIZ+'/herramientas')
import comun as C, dialogo as DI, partes, auto as A, boot_es as BO   # noqa: E402
TX=RAIZ+'/texto/'; ESTADO=RAIZ+'/trabajo/editor'; HIST=ESTADO+'/historial.jsonl'; VISTOS=TX+'revisados.json'
candado=threading.RLock()
LETRAS=set(map(chr,range(32,127)))|set(C.T)|set(DI.DOBLE)|set('：')
VAR=re.compile(r'@[nv]\d|%[-.0-9]*[a-z]')
QUE={'@n0':'nombre del héroe','@n1':'nombre de la heroína','@v0':'un número','@v1':'un número'}
def que(v): return QUE.get(v) or ('un nombre o texto' if v[-1]=='s' else 'un número')
class Conflicto(Exception): pass

# ---- qué partes hay en los menús (números de boot.txt) ----
MENUS=[('Portada y guardado',[(144,162),(220,258)]),('Capítulos y lugares',[(163,219),(259,299)]),('Tiendas y posada',[(300,374)]),
 ('Grupo, atributos y ajustes',[(439,560),(782,819),(1650,1650)]),('Libros y álbum',[(561,577),(386,418)]),('Misiones',[(578,781)]),
 ('Combate',[(820,1045)]),('Caza de pájaros y enlace',[(1046,1300)])]
TABLAS=[('e_chara.dat','Monstruos'),('m_chara.dat','Personajes'),('item.dat','Objetos'),('weapon.dat','Armas'),('armor.dat','Armaduras'),('accessory.dat','Accesorios'),
 ('material.dat','Materiales'),('valuables.dat','Valiosos'),('b_ability.dat','Bravuras y uniones'),('m_ability.dat','Artes del grupo'),('e_ability.dat','Artes de monstruos')]
CAP={'e_chara.dat':(31,67),'m_chara.dat':(31,30),'b_ability.dat':(23,63),'e_ability.dat':(23,63),'m_ability.dat':(23,63)}
CLASE=dict(dgn='Zona',twn='Lugar',wld='Mundo',scr='Escena',map='Común')

def lineas(p): return open(p,encoding='utf-8').read().split('\n')
def escribir(p,s):
    with open(p+'.tmp','w',encoding='utf-8') as f: f.write(s)
    os.replace(p+'.tmp',p)

CAPS=['Prologue\nDoorway to Destiny','Chapter 1\nLau and\nthe Cave of Trials',"Chapter 2\nLanka's\nSweetheart",'Chapter 3\nA Gentle Heart and\nthe Mirror of Truth','Chapter 4\nTriankha Hospital',
 'Chapter 5\nThe False Highlanders','Chapter 6\nMenace\nin the Desert','Chapter 7\nVision Cataclysm','Chapter 8\nRed Power','Chapter 9\nWhat Matters Most','Chapter 10\nKing of the Demons',
 'Chapter 11\nOn Truth\nand Friendship',"Epilogue\nAt Journey's End ..."]
# ---- modelo fijo (sale del juego original) ----
def _modelo():
    G,U=partes.unidades(); idx={c:i for i,c in enumerate(U)}; docs=collections.OrderedDict(); filas={}; veces=collections.Counter((g[4],g[2]) for g in G); quien={}
    for g,h in zip(G,G[1:]):
        if g[3]==21 and h[3]==210: quien.setdefault((g[4],g[2]),(h[4],h[2]))
    lug={}
    for p in glob.glob(C.ISO+'USRDIR/*.bmd'):
        with open(p,'rb') as f: f.seek(0x180); s=f.read(64).split(b'\0')[0].decode('latin1'); lug[os.path.basename(p)[:-4]]=s
    es={BO.lista()[i][2].strip():x.strip() for i,x in BO.lee().items() if 163<=i<=294}; es.update(json.load(open(TX+'mapas.json',encoding='utf-8'))); lug={k:es.get(v,v) for k,v in lug.items()}
    for g in G:
        m=g[0].split('/')[0].split('.')[0].split('__')[0]; c=(g[4],g[2]); i=idx[c]
        t='opcion' if g[3]==22 else 'nombre' if g[3]==210 else 'dialogo'
        d=docs.setdefault('dlg:'+m,dict(id='dlg:'+m,grupo='dialogos',titulo=f'{CLASE.get(m[:3],"Escena")} {m}',lugar=lug.get(m,''),ks=collections.OrderedDict())); d['ks'].setdefault(str(i),1)
        filas.setdefault(('dlg',str(i)),dict(tipo=t,en=g[4],tope=g[2]-1,veces=veces[c],quien=idx.get(quien.get(c))))
    T=json.load(open(RAIZ+'/trabajo/tablas.json')); cab=collections.defaultdict(lambda:999); vt=collections.Counter()
    for n,a,k,t in T: i=A.U[n,t]; cab[i]=min(cab[i],k); vt[i]+=1
    for f,tit in TABLAS:
        ks=[(t,i) for (n,t),i in A.U.items() if n==f and i in A.E]
        docs['tab:'+f]=dict(id='tab:'+f,grupo='tablas',titulo=tit,lugar='',ks=dict.fromkeys(str(i) for _,i in ks))
        for t,i in ks:
            k=cab[i]; nom,des=CAP.get(f,(21,65)); desc=k>=60 or '\n' in t
            tope=min(des,k-1) if desc else min(43 if k in(44,45) and f=='e_chara.dat' else nom,k-1)
            filas['tab',str(i)]=dict(tipo='descripcion' if desc else 'corto',en=t,tope=tope,veces=vt[i],quien=None)
    L=BO.lista(); R,malos=BO.referencias(open(BO.B.B,'rb').read()); E=BO.lee()
    for n,(tit,rs) in enumerate(MENUS):
        ks=[i for a,b in rs for i in range(a,b+1) if i in E]
        docs[f'men:{n}']=dict(id=f'men:{n}',grupo='menus',titulo=tit,lugar='',ks=dict.fromkeys(map(str,ks)))
        for i in ks:
            a,k,t=L[i]; mov=bool(R.get(a)) and a not in malos; t=re.sub(r'\\x1bc1','[',t); t=re.sub(r'\\x1bcD',']',t)
            filas['men',str(i)]=dict(tipo='mision' if i in BO.RES else 'menu',en=t,tope=None if mov else k-1,veces=1,quien=None)
    noes=[i for i in range(len(L)) if i not in E]
    docs['fijo:0']=dict(id='fijo:0',grupo='menus',titulo='No se toca',lugar='',ks=dict.fromkeys(map(str,noes)))
    for i in noes: filas['fijo',str(i)]=dict(tipo='fijo',en=L[i][2],tope=0,veces=1,quien=None)
    docs['esc:0']=dict(id='esc:0',grupo='menus',titulo='Subtítulos de escenas',lugar='',ks={})
    for n,l in enumerate(x for x in lineas(TX+'escenas.txt') if x and x[0]!='#'):
        docs['esc:0']['ks'][str(n)]=1; filas['esc',str(n)]=dict(tipo='subtitulo',en=l.split('|',1)[0],tope=56,veces=1,quien=None)
    docs['cap:0']=dict(id='cap:0',grupo='menus',titulo='Portadas de capítulo',lugar='',ks={})
    for n,t in enumerate(CAPS): docs['cap:0']['ks'][str(n)]=1; filas['cap',str(n)]=dict(tipo='portada',en=t,tope=None,veces=1,quien=None)
    docs['let:0']=dict(id='let:0',grupo='menus',titulo='Letreros de combate',lugar='',ks={})
    for n,l in enumerate(x for x in lineas(TX+'letreros.txt') if x and x[0]!='#'):
        a,b,z=l.split('|'); z=list(map(int,z.split())); docs['let:0']['ks'][str(n)]=1; filas['let',str(n)]=dict(tipo='corto',en=a,tope=(z[2]-z[0])//6,veces=1,quien=None)
    docs['map:0']=dict(id='map:0',grupo='menus',titulo='Zonas y personajes de mapas',lugar='',ks={})
    for n,k in enumerate(json.load(open(TX+'mapas.json',encoding='utf-8'))):
        docs['map:0']['ks'][str(n)]=1; filas['map',str(n)]=dict(tipo='corto',en=k,tope=31,veces=1,quien=None)
    return docs,filas
DOCS,FILAS=_modelo(); DOCS.move_to_end('fijo:0')

# ---- textos en español, con la hora de cada archivo para notar cambios hechos a mano ----
_cache={}
def _archivos(c): return {'dlg':sorted(glob.glob(TX+'d*.txt')),'tab':[TX+f'tablas{n}.txt' for n in(1,2,3)],'men':[TX+'boot.txt'],'esc':[TX+'escenas.txt'],'map':[TX+'mapas.json'],'cap':[TX+'capitulos.txt'],'let':[TX+'letreros.txt'],'fijo':[]}[c]
def textos(c):
    """{k: (texto tal como está en el archivo, archivo)}"""
    F=_archivos(c); m=tuple((f,os.stat(f).st_mtime_ns) for f in F)
    if c in _cache and _cache[c][0]==m: return _cache[c][1]
    r={}
    for f in F:
        if c=='map': r={str(n):(v,f) for n,v in enumerate(json.load(open(f,encoding='utf-8')).values())}; break
        n=0
        for l in lineas(f):
            if not l or l[0]=='#': continue
            k,x=l.split('|',1)
            if c in('esc','let'): k=str(n); n+=1; x=x.split('|')[0]
            r[str(k)]=(x,f)
    _cache[c]=(m,r); return r
def _auto(k):
    a=A.auto(FILAS['dlg',k]['en']); return a if a and a[:2]!='??' else ''
def crudo(c,k):
    if c=='fijo': return ''
    x=textos(c).get(k); return x[0] if x else _auto(k) if c=='dlg' else ''
Y=re.compile(r'\b([yY])/([oOuU])\b')
def a_ventana(c,s):
    """del archivo a la ventana: / es salto de línea"""
    if c=='men': return s.replace('//','\x02').replace('/','\n').replace('\x02','/')
    if c=='cap': return s.replace('|','\n').replace('/','\n')
    if c=='dlg': return Y.sub('\\1\x02\\2',s).replace('/','\n').replace('\x02','/')
    return s
def a_archivo(c,s):
    s=s.replace('\r','')
    if c=='men': return s.replace('/','//').replace('\n','/')
    if c=='cap': a=s.strip('\n').split('\n'); return a[0]+'|'+'/'.join(a[1:])
    if c=='dlg': return s.replace('\n','/')
    return re.sub(r'\s*\n\s*',' ',s)

# ---- revisión y vista previa ----
# textos en un punto fijo de la pantalla: id -> (x, ancho de letra, ancho de símbolo)
ORILLA={k:v for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'orilla.json'),encoding='utf-8')).items()}
def revisa(c,k,es):
    """-> (líneas que se verán, columnas, máximo de líneas, bytes, problemas[(nivel, mensaje)])"""
    f=FILAS[c,k]; t=f['tipo']; en=f['en']; P=[]; arch=a_archivo(c,es); col,mx=None,None
    if t=='fijo': return [en],None,None,None,[]
    if not es.strip(): return [''],None,None,0,[('error','Está vacío.')]
    raras=sorted({ch for ch in es if ch not in LETRAS and ch!='\n' and ch not in en})
    if raras: P.append(('error','El juego no tiene estas letras: '+' '.join(raras)))
    if t=='portada':
        L=es.split('\n')
        if '/' in es: P.append(('error','La barra / no se puede usar aquí.'))
        if not 2<=len(L)<=3 or not all(map(str.strip,L)): P.append(('error','Van 2 o 3 líneas: arriba el capítulo y debajo el título en una o dos.'))
        if max(map(len,L))>26: P.append(('error',f'Hay una línea de {max(map(len,L))} letras y caben 26.'))
        return L,26,3,None,P
    if '|' in es: P.append(('error','El signo | no se puede usar.'))
    if c=='dlg' and '/' in Y.sub('',es): P.append(('error','La barra / solo sirve en "y/o". Para bajar de línea usa Enter.'))
    if es.startswith('#'): P.append(('error','No puede empezar con #.'))
    if t=='dialogo': L=DI.equilibra(arch); col=30; mx=max(3,en.count('\n')+1)
    elif t=='descripcion': L=textwrap.wrap(es,20,break_on_hyphens=False) or ['']; col=20; mx=3
    elif t=='mision': L=BO.envuelve(int(k),arch).split('\n'); col,mx=(24,1) if int(k) in BO.TIT else (20,6)
    elif t=='menu': L=es.split('\n'); mx=en.count('\n')+1; col=max(DI.ancho(q) for q in en.split('\n'))
    else: L=es.split('\n') if t in('opcion','nombre') else [es]; mx=1
    ancho=max(map(DI.ancho,L))
    if mx and len(L)>mx: P.append(('error',f'Ocupa {len(L)} líneas y caben {mx}. Hay que acortarlo.') if t!='menu' else ('aviso',f'Tiene {len(L)} líneas y el original {mx}: puede salirse del recuadro.'))
    if col and t not in('menu',) and ancho>col+(1 if t=='dialogo' else 0): P.append(('error',f'Hay una línea de {ancho} letras y caben {col}.'))
    if t=='menu' and ancho>max(col+10,col*1.5,14): P.append(('aviso',f'Mide {ancho} letras y el original {col}: puede salirse del recuadro.'))
    if t=='menu' and k in ORILLA:
        x,m,g=ORILLA[k]; mide=lambda s:max(sum(g if ord(q)>0x2000 else m for q in l) for l in s.split('\n'))
        if x+mide(es)>max(481,x+mide(en)): P.append(('aviso',f'Se sale por la derecha de la pantalla: quítale {int((x+mide(es)-max(481,x+mide(en)))/m)+1} o más letras.'))
    try: n=len('\n'.join(L).encode()) if c=='men' and int(k) in BO.UTF8 else len(C.cod('\n'.join(L)))
    except UnicodeEncodeError: n=None
    tope=f['tope']
    if tope and n and n>tope: P.append(('error',f'Ocupa {n} y el máximo es {tope}. Hay que acortarlo.'))
    va,vb=collections.Counter(VAR.findall(en)),collections.Counter(VAR.findall(es))
    for v in va|vb:
        if va[v]!=vb[v]: P.append(('error',f'{"Falta" if vb[v]<va[v] else "Sobra"} {v} ({que(v)}): el juego lo cambia solo y tiene que ir igual que en el original.'))
    if c=='men' and not P and VAR.findall(en)!=VAR.findall(es): P.append(('error','Los códigos %s y %d tienen que ir en el mismo orden que en el original.'))
    if es.count('[')!=es.count(']'): P.append(('error','Falta abrir o cerrar un corchete de color [ ].'))
    elif es.count('[')!=en.replace('【','[').count('['): P.append(('aviso','El original tiene otra cantidad de palabras en color [ ].'))
    if es.count('¿')!=es.count('?') or es.count('¡')!=es.count('!'):
        if not re.search(r'¡¿.*\?!|¿¡.*!\?|¡¡|!!',es): P.append(('aviso','Los signos ¿? o ¡! no están en pareja.'))
    if P and all(n=='aviso' for n,_ in P) and vistos().get(f'{c}:{k}')==arch: P=[]
    return L,col,mx,n,P
_v=[None,{}]
def vistos():
    m=os.stat(VISTOS).st_mtime_ns if os.path.exists(VISTOS) else 0
    if _v[0]!=m: _v[:]=[m,json.load(open(VISTOS,encoding='utf-8')) if m else {}]
    return _v[1]
def dar_por_bueno(c,k):
    with candado: v=dict(vistos()); v[f'{c}:{k}']=crudo(c,k); escribir(VISTOS,json.dumps(v,ensure_ascii=False,indent=0))
def fila(c,k):
    f=FILAS[c,k]; es=a_ventana(c,crudo(c,k)); L,col,mx,n,P=revisa(c,k,es); q=f['quien']
    return dict(k=k,en=f['en'].replace('【','[').replace('】',']'),es=es,tipo=f['tipo'],fija=f['tipo']=='fijo',veces=f['veces'],problemas=P,
        quien=crudo('dlg',str(q)) if q is not None else '',vars=[[v,que(v)] for v in dict.fromkeys(VAR.findall(f['en']))] if f['tipo']!='fijo' else [])
def vista(c,k,es):
    L,col,mx,n,P=revisa(c,k,es); return dict(lineas=L,col=col,max=mx,bytes=[n,FILAS[c,k]['tope']],problemas=P,tipo=FILAS[c,k]['tipo'])
def partir(i):
    if i not in DOCS: raise KeyError(i)
    return i.split(':')[0]
def abrir(i): c=partir(i); d=DOCS[i]; return dict(id=i,grupo=d['grupo'],titulo=d['titulo'],lugar=d['lugar'],filas=[fila(c,k) for k in d['ks']])
def resumen():
    con=collections.defaultdict(lambda:[0,0])
    for c,k in FILAS:
        for n,_ in revisa(c,k,a_ventana(c,crudo(c,k)))[4]: con[c,k][n=='error']+=1; break
    r=[]
    for i,d in DOCS.items():
        c=i.split(':')[0]; x=[con[c,k] for k in d['ks'] if (c,k) in con]
        r.append(dict(id=i,grupo=d['grupo'],titulo=d['titulo'],lugar=d['lugar'],n=len(d['ks']),avisos=sum(q[0] for q in x),errores=sum(q[1] for q in x)))
    return r
def dueno():
    r={}
    for i,d in DOCS.items():
        for k in d['ks']: r.setdefault((i.split(':')[0],k),i)
    return r
DUENO=dueno()
def problemas():
    o=[]
    for (c,k),i in DUENO.items():
        P=revisa(c,k,a_ventana(c,crudo(c,k)))[4]
        if P: o.append(dict(fila(c,k),id=i,titulo=DOCS[i]['titulo'],nivel=P[0][0],msg=P[0][1]))
    return dict(total=len(o),filas=sorted(o,key=lambda x:x['nivel']!='error'))
def buscar(q,donde,mayus,palabra,por):
    if not q: return dict(total=0,filas=[])
    r=re.compile((r'\b%s\b' if palabra else '%s')%re.escape(q),0 if mayus else re.I); o=[]
    for (c,k),i in DUENO.items():
        if c=='fijo': continue
        s=a_ventana(c,crudo(c,k)); t=s if donde=='es' else FILAS[c,k]['en'].replace('\n',' ').replace('【','[').replace('】',']')
        u=re.sub(r'\n',' ',t) if donde=='es' and por is None else t
        if r.search(u):
            x=dict(fila(c,k),id=i,titulo=DOCS[i]['titulo'])
            if por is not None: x['nuevo']=r.sub(lambda m:por,s)
            o.append(x)
    return dict(total=len(o),filas=o[:600])

# ---- guardar y deshacer ----
def _pon(c,k,arch):
    """cambia una línea del archivo; None la quita (vuelve a la frase automática)"""
    if c=='map':
        p=TX+'mapas.json'; j=json.load(open(p,encoding='utf-8')); j[list(j)[int(k)]]=arch; return escribir(p,json.dumps(j,ensure_ascii=False,indent=1)+'\n')
    x=textos(c).get(k); p=x[1] if x else TX+'d90_editor.txt'; L=lineas(p) if os.path.exists(p) else ['# Frases automáticas cambiadas en el editor','']
    n=0
    for j,l in enumerate(L):
        if not l or l[0]=='#': continue
        a=l.split('|',1)[0]
        if (str(n)==k if c in('esc','let') else a==k):
            if arch is None: del L[j]
            else: L[j]=a+'|'+arch+('|'+l.split('|')[2] if c=='let' else '')
            break
        n+=1
    else: L.insert(len(L)-1,f'{k}|{arch}')
    escribir(p,'\n'.join(L))
def guardar(cambios,motivo=''):
    with candado:
        H=[]
        for x in cambios:
            c=partir(x['id']); k=str(x['k'])
            if (c,k) not in FILAS or c=='fijo': raise KeyError(k)
            viejo=crudo(c,k)
            if a_ventana(c,viejo)!=x['antes']: raise Conflicto('Ese texto cambió mientras lo editabas. Vuelve a abrirlo.')
            if x['es']==x['antes']: continue
            malo=[m for n,m in revisa(c,k,x['es'])[4] if n=='error']
            if malo:
                if len(cambios)==1: raise ValueError(malo[0])
                continue     # en un reemplazo grande, lo que no cabe se deja como estaba
            H.append([c,k,textos(c)[k][0] if k in textos(c) else None,a_archivo(c,x['es']),x['id']])
        for c,k,v,n,i in H: _pon(c,k,n)
        if H:
            os.makedirs(ESTADO,exist_ok=True)
            with open(HIST,'a',encoding='utf-8') as f: f.write(json.dumps(dict(t=time.time(),motivo=motivo,c=H),ensure_ascii=False)+'\n')
        return len(H)
def historial(): return [l for l in lineas(HIST) if l] if os.path.exists(HIST) else []
def deshacer():
    with candado:
        L=historial()
        if not L: return None
        h=json.loads(L[-1])
        for c,k,v,n,i in h['c']:
            if crudo(c,k)!=n: raise Conflicto('Ese archivo se cambió a mano después; no se puede deshacer solo.')
        for c,k,v,n,i in reversed(h['c']): _pon(c,k,v)
        escribir(HIST,''.join(l+'\n' for l in L[:-1])); c,k,v,n,i=h['c'][0]; return dict(n=len(h['c']),id=i,k=k)
