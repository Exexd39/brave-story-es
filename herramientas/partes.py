"""Reparte los diálogos distintos en trabajo/partes/pNN.txt:  id<voz>|texto   (/ = salto de línea)"""
import json,os,collections,sys,re; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def unidades():
    G=json.load(open(R+'/trabajo/guion.json')); U=collections.OrderedDict()
    for g in G: U.setdefault((g[4],g[2]),g)
    return G,U
if __name__=='__main__':
    G,U=unidades(); os.makedirs(R+'/trabajo/partes',exist_ok=True); L=[]; act=None
    import auto
    for i,((t,k),g) in enumerate(U.items()):
        x=auto.auto(t)
        if x and x[:2]!='??': continue
        s=g[0].rsplit('/',1)[-1].split('__')[-1]+' '+g[0].split('/')[0]
        if s!=act: L.append(('## '+s,0)); act=s
        L.append((f"{i}{'' if k==100 else '*' if g[3]==22 else '@'}|{t}".replace('\n','/').replace('【','[').replace('】',']'),1))
    P=[[]]; n=0
    for l,c in L:
        if n>=300 and not c: P.append([]); n=0
        P[-1].append(l); n+=c
    for i,p in enumerate(P): open(R+f'/trabajo/partes/p{i:02}.txt','w').write('\n'.join(p)+'\n')
    print(len(P),[sum(1 for l in p if l[0]!='#') for p in P])
