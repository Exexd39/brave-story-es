"""Frases repetidas (cofres) que se arman solas con los nombres de las tablas."""
import json,os,re,collections; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tablas_es():
    E={}
    for f in ('tablas1.txt','tablas2.txt','tablas3.txt'):
        for l in open(R+'/texto/'+f,encoding='utf-8').read().split('\n'):
            if l: i,x=l.split('|',1); E[int(i)]=x
    U=collections.OrderedDict()
    for n,a,k,t in json.load(open(R+'/trabajo/tablas.json')): U.setdefault((n,t),len(U))
    return U,E
U,E=tablas_es()
OBJ={}
for (n,t),i in U.items():
    if n.split('.')[0] in('accessory','armor','item','material','valuables','weapon') and '\n' not in t and len(t)<=24 and i in E: OBJ.setdefault(t.lower(),E[i])
EXTRA={'fruits of constitution':'Fruta de Constitución','fruit of constitution':'Fruta de Constitución','soulbinder darkstaves':'Bastón Atrapa-Almas',"sage's staves":'Bastón de Sabio','gem of the sage':'Gema del Sabio','gem of the firewyrm':'Gema del Dragón Ígneo','gem of darkness':'Gema de la Oscuridad','pot of luck':'Olla de la Suerte','spaulders of the snow':'Espaldares de Nieve'}
def nombre(s):
    s=re.sub(r'\s+',' ',s).strip().lower()
    for c in (s,s[:-1],s[:-2],s[:-3]+'y',s.replace('leaves','leaf'),re.sub(r's\b','',s),re.sub(r'es\b','',s)):
        if c in EXTRA: return EXTRA[c]
        if c in OBJ: return OBJ[c]
P=[(r"You obtain (?:an? |the |some )? ?【([^】]+)】[!.]",'¡Obtienes [%s]!'),(r"You can't carry any more 【([^】]+)】\.",'No puedes llevar más [%s].'),(r"You (?:put|place) (?:the |back the )?【([^】]+?)(?: back)?】 ?(?:back)?\.",'Dejas [%s] en su lugar.')]
def auto(t):
    u=t.replace('\n',' ')
    for r,e in P:
        m=re.fullmatch(r,u)
        if m:
            n=nombre(m[1])
            if n: return e%n
            return '??'+m[1]
    m=re.fullmatch(r'You obtain (\d+) ?【([^】]+)】[!.]',u)
    if m and nombre(m[2]): return f'¡Obtienes {m[1]}x [{nombre(m[2])}]!'
    m=re.fullmatch(r'You obtain ([\d,]+) tems?!',u)
    if m: return f'¡Obtienes {m[1]} tem'+('s' if m[1]!='1' else '')+'!'
