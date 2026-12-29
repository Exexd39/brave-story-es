"""Lista las cadenas visibles de BOOT.BIN: trabajo/boot.json = [id, dirección, tamaño del hueco, texto con códigos \\xNN, nº de referencias]."""
import os,sys,re,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bootstr as B
def muestra(s):
    try: t=s.decode('cp932')
    except UnicodeDecodeError: return None
    r=''
    for c in t:
        r+= c if c=='\n' or ord(c)>=32 else '\\x%02x'%ord(c)
    return r
if __name__=='__main__':
    b=open(B.B,'rb').read(); T,_=B.refs(b); A=0x10be50; Z=0x131ee0; r=[]
    D=sorted(x for x in T if A<=x<Z); o=A+B.OFF; C=set(D)
    for m in re.finditer(rb'[^\0]+',b[A+B.OFF:Z+B.OFF]):
        a=m.start()+A; s=m[0]; t=muestra(s)
        if not t or not re.search('[A-Za-z?]{2}|[A-Z?] ?[?]',t): continue
        e=m.end()+A
        while b[e+B.OFF]==0 and e not in C and e<Z: e+=1
        r.append([a,e-a,t,len(T.get(a,[])),[x for x in range(a+1,m.end()+A) if x in C]])
    json.dump(r,open(B.R+'/trabajo/boot.json','w'),ensure_ascii=False,indent=0); print(len(r))
    for i,(a,k,t,n,dentro) in enumerate(r):
        if 0x10d700<a: print(i,k,n,('DENTRO' if dentro else ''),t.replace('\n','⏎'))
