"""Traducciones de diálogos: ajuste a 30 columnas / 3 líneas / 99 bytes y revisión."""
import json,os,re,sys,glob; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/herramientas')
import partes,auto
ANCHO={'@n0':8,'@n1':6,'@v0':5,'@v1':5}
def ancho(s):
    s=re.sub(r'[\[\]]','',s)
    for k,v in ANCHO.items(): s=s.replace(k,'#'*v)
    return len(s)+sum(c in DOBLE for c in s)
DOBLE='\u3000○◎◇◆□△×↑↓→←♪“”★☆…●■▲▼※'
def bytes_(s): return len(s)+sum(c in '[]'+DOBLE for c in s)+(s.count('@')*0)
def ajusta(t,n=30):
    L=[]; t=re.sub(r'\b([yY])/([oOuU])\b','\\1\x01\\2',t); cartel=re.search('[←→↑↓]',t)
    for p in t.split('/'):
        if cartel or len(p)-len(p.lstrip())>0: L.append(p); continue
        a=''
        for w in p.split(' '):
            if a and ancho(a+' '+w)>n: L.append(a); a=w
            else: a=(a+' '+w) if a else w
        L.append(a)
    return [x.replace('\x01','/') for x in L]
def equilibra(t,n=30):
    """mismas líneas que el ajuste normal, pero más parejas"""
    L=ajusta(t,n)
    if len(L)<2 or '/' in re.sub(r'\b[yY]/[oOuU]\b','',t): return L
    for m in range(max(map(ancho,L))-1,8,-1):
        M=ajusta(t,m)
        if len(M)>len(L) or max(map(ancho,M))>m: break
        L=M
    return L
def carga():
    D={}
    for f in sorted(glob.glob(R+'/texto/d*.txt')):
        for l in open(f,encoding='utf-8').read().split('\n'):
            if l and l[0]!='#':
                i,x=l.split('|',1); i=int(i)
                if i in D and D[i]!=x and 'arreglos' not in f: print('REPETIDO',f,i)
                D[i]=x
    return D
if __name__=='__main__':
    G,U=partes.unidades(); D=carga(); K=list(U.items()); hasta=max(D) if len(sys.argv)<2 else len(K); falta=[]
    noms=set(auto.E.values())
    for i,((t,k),g) in enumerate(K[:hasta+1]):
        a=auto.auto(t)
        if i in D: e=D[i]
        elif a and a[:2]!='??': e=a
        else: falta.append(i); continue
        if g[3] in(22,210):
            if bytes_(e)>k-1 or '/' in e: print('CORTO',i,k,len(e),e)
            elif len(e)>27 and g[3]==22: print('  opción larga',i,len(e),e)
            continue
        L=equilibra(e)
        if len(L)>max(3,t.count('\n')+1) or max(map(ancho,L))>31: print('LINEAS',i,len(L),L)
        elif bytes_('/'.join(L))>99: print('BYTES',i,bytes_('/'.join(L)),L)
        for v in ('@n0','@n1','@v0','@v1'):
            if t.count(v)!=e.count(v): print('VAR',i,v,repr(t),e)
        if t.count('【')!=e.count('[') : print('COLOR',i,t.replace('\n',' '),'=>',e)
        if e.count('[')!=e.count(']'): print('CORCHETE',i,e)
        if any(ord(c)>126 and c not in 'áéíóúñü¡¿ÁÉÍÑÓÚÜ'+DOBLE for c in e): print('SIGNO',i,e)
        if e.count('¿')!=e.count('?') or e.count('¡')!=e.count('!'): 
            if not re.search(r'¡¿.*\?!|¿¡.*!\?|¡¡|!!',e): print('SIGNOS',i,e)
    print('faltan',len(falta),falta[:60]); print('hechas',len(D),'de',len(K))
