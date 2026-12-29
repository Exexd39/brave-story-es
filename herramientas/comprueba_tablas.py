import json,collections,sys,os,textwrap; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=json.load(open(R+'/trabajo/tablas.json')); U=collections.OrderedDict(); H=collections.defaultdict(lambda:99)
desc=lambda t: '\n' in t or len(t)>24 or t.startswith('Reserved')
for n,a,k,t in T: U.setdefault((n,t),[]).append((a,k))
E={}
for f in ('tablas1.txt','tablas2.txt','tablas3.txt'):
    for l in open(R+'/texto/'+f,encoding='utf-8').read().split('\n'):
        if l: i,x=l.split('|',1); E[int(i)]=x
CAP={'e_chara.dat':(31,68),'accessory.dat':(21,66),'armor.dat':(21,66),'weapon.dat':(21,66),'item.dat':(21,66),'material.dat':(21,66),'valuables.dat':(21,66),'b_ability.dat':(23,64),'e_ability.dat':(23,64),'m_ability.dat':(23,64),'m_chara.dat':(31,31)}
for i,((n,t),L) in enumerate(U.items()):
    if i not in E: print('FALTA',i,repr(t)); continue
    e=E[i]; k=min(x[1] for x in L); d=k>=60 or '\n' in t
    if d:
        w=textwrap.wrap(e,20,break_on_hyphens=False); 
        if len(w)>3 or max(map(len,w))>20: print('LINEAS',i,len(w),w)
        if len(e)>CAP[n][1]-1: print('LARGO',i,len(e),e)
    else:
        cap=43 if k in(44,45) and n=='e_chara.dat' else CAP[n][0]
        if k<=24 or n!='e_chara.dat': cap=min(cap,k-1)
        if len(e)>cap: print('NOMBRE',i,len(e),cap,e)
        elif len(e)>20: print('  algo largo',i,len(e),e)
