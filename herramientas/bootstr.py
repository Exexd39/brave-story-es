"""Cadenas de BOOT.BIN y sus referencias (relocalizaciones PRX)."""
import struct,os,re,collections,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=R+'/trabajo/iso/PSP_GAME/SYSDIR/BOOT.BIN'
OFF=0x80 # archivo = dirección + 0x80
def refs(b):
    """dirección de destino -> lista de (tipo, sitios)"""
    u=lambda o:struct.unpack_from('<I',b,o)[0]
    phoff=u(28); PH=[struct.unpack_from('<8I',b,phoff+32*i) for i in range(2)]
    sh=u(32); n=struct.unpack_from('<H',b,48)[0]
    T=collections.defaultdict(list); base=0
    for i in range(n):
        s=struct.unpack_from('<10I',b,sh+40*i)
        if s[1]!=0x700000a0: continue
        his=[]
        for o in range(s[4],s[4]+s[5],8):
            r,inf=struct.unpack_from('<II',b,o); t=inf&0xff
            if t==2: T[u(r+OFF)].append(('w',r))
            elif t==5:
                if his and his[-1][1]: his=[]
                his.append((r,0))
            elif t==6:
                lo=struct.unpack_from('<h',b,r+OFF)[0]
                for h,_ in his[-8:]:
                    hi=struct.unpack_from('<H',b,h+OFF)[0]; T[((hi<<16)+lo)&0xffffffff].append(('hl',h,r))
                his=[(h,1) for h,_ in his]
    return T,PH
if __name__=='__main__':
    b=open(B,'rb').read(); T,PH=refs(b); print([tuple(map(hex,p)) for p in PH]); print(len(T))
    # zona a cero
    Z=[(m.start(),m.end()-m.start()) for m in re.finditer(rb'\0{400,}',b[0x10bed0:0x1d44f4])]
    for a,l in Z: 
        a+=0x10bed0; d=a-OFF; rr=[hex(x) for x in T if d-0x100<=x<d+l]
        print(hex(a),hex(l),'refs',len(rr),rr[:6])
    for a in (0x1398a0-OFF,): print(T.get(a))
    print([ (hex(x),len(T[x])) for x in sorted(T) if 0x131ee0<=x<0x1d3eb8 and x%16==0][:60])
