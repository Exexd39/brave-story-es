"""Saca todos los diálogos a trabajo/guion.json y un listado por partes (una vez cada frase distinta)."""
import sys,os,glob,json,re,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mapas as M
def dec(t):
    return t.decode('shift_jis').replace('【','[').replace('】',']') if b'[' not in t else t.decode('shift_jis')
def guiones():
    """(id, datos) de cada guion en el orden del juego"""
    for p in sorted(glob.glob(M.R+'/trabajo/dec/*.bmd')):
        b=open(p,'rb').read(); f=os.path.basename(p)[:-4]
        for q in M.zonas(b):
            for o,t in M.entradas(b,*M.bloque(b,q)):
                d=M.des(b[o:o+t])
                if d[:4]==b'JNT\0':
                    for n,a,k in M.jnt(d):
                        if d[a:a+4]==b'BSS\0': yield f'{f}/{o:x}/{n}',d[a:a+k]
    for p in sorted(glob.glob(M.R+'/trabajo/sueltos/*.bss')+glob.glob(M.R+'/trabajo/sueltos/*.ssz')):
        yield os.path.basename(p),open(p,'rb').read()
if __name__=='__main__':
    G=[]; U=collections.OrderedDict(); L=collections.Counter(); fuera=0
    for i,d in guiones():
        S=M.ranuras(d); cub=[(a,a+t) for a,t,_,_ in S]
        for m in re.finditer(rb'[\x20-\x7e\n]{4,}',d):
            if re.search(rb'[a-zA-Z]{3}',m[0]) and not any(a<=m.start()<z for a,z in cub): fuera+=1; print('FUERA',i,hex(m.start()),m[0][:60]) if fuera<15 else None
        for a,t,o,s in S:
            x=s.decode('shift_jis'); G.append([i,a,t,o,x]); U.setdefault((x,t),[]).append(len(G)-1)
            if o in(20,21):
                for l in x.split('\n'): L[len(re.sub('[【】]','',l).replace('@n0','T'*7).replace('@n1','MMMM'))]+=1
    json.dump(G,open(M.R+'/trabajo/guion.json','w'),ensure_ascii=False,indent=0)
    w=lambda t:len(re.findall(r"[A-Za-z']+",t))
    print('ranuras',len(G),'distintas',len(U),'palabras',sum(w(k[0]) for k in U),'fuera',fuera); print('ancho de línea',sorted(L.items())[-8:])
    print('líneas por cuadro',collections.Counter(k[0].count('\n')+1 for k in U if k[1]==100)); print('códigos',collections.Counter(c for k in U for c in re.findall(r'@\w\d?|[^\x20-\x7e\n]',k[0])).most_common(40))
