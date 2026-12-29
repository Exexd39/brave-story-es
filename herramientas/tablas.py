"""Textos de las tablas de datos (objetos, armas, habilidades, monstruos) -> trabajo/tablas.json"""
import sys,os,glob,json,re,struct,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mapas as M
def textos():
    for f in sorted(glob.glob(M.R+'/trabajo/sueltos/gamedata*')+glob.glob(M.R+'/trabajo/sueltos/data_char*')):
        b=open(f,'rb').read(); n=os.path.basename(f).split('__')[1]; o=0x18
        for m in re.finditer(rb'(?:[\x20-\x7e\n]|\x81[\x40-\xfc]|[\x82-\x9f][\x40-\xfc]){2,}',b):
            if m.start()<0x18 or not re.search(rb'[A-Za-z]{2}|[\x81-\x9f]{2}',m[0]): continue
            a,e=m.start(),m.end()
            while e<len(b) and b[e]==0: e+=1
            yield n,a,e-a,m[0].decode('shift_jis','replace')
if __name__=='__main__':
    T=[t for t in textos() if 'eserved' not in t[3]]; json.dump(T,open(M.R+'/trabajo/tablas.json','w'),ensure_ascii=False,indent=0)
    U=collections.OrderedDict()
    for n,a,k,t in T: U.setdefault((n,t),k)
    print(len(T),len(U)); act=None
    for i,((n,t),k) in enumerate(U.items()):
        if n!=act: print('##',n); act=n
        print(f"{i}|{t}".replace('\n','/'))
