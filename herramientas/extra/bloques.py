import struct,re,glob,os
def ana(p,v=True):
    b=open(p,'rb').read(); n=len(b); w=lambda o:struct.unpack('<I',b[o:o+4])[0]
    # entradas de guion: cabecera de 20 bytes (5,0,cuantos,tipo,tamaño) + LZMA que abre un JNT con BSS
    E=[]
    for m in re.finditer(rb'\x05\0\0\0\0\0\0\0(.)\0\0\0(.)\0\0\0(....)\x5d\0\0\x80\0....\0\0\0\0',b,re.S):
        t=struct.unpack('<I',m[3])[0]
        if m.start()+20+t<=n: E.append((m.start(),m[1][0],m[2][0],t))
    G=[]
    for e in E:
        if G and G[-1][-1][0]+20+G[-1][-1][3]==e[0]: G[-1].append(e)
        else: G.append([e])
    W=struct.unpack(f'<{n//4}I',b[:n//4*4]); r=[]
    for g in G:
        a,z=g[0][0],g[-1][0]+20+g[-1][3]
        P=[i*4 for i,x in enumerate(W) if x==a]; D=[(i*4,x) for i,x in enumerate(W) if a<x<z and i*4>=0x18 and not a<=i*4<z]
        r.append((a,z,len(g),P,D))
    return b,E,G,r
if __name__=='__main__':
    for p in sorted(glob.glob('trabajo/dec/*.bmd')):
        b,E,G,r=ana(p); print(os.path.basename(p),len(b),'entradas',len(E),[(hex(a),hex(z),k,[hex(x) for x in P],len(D)) for a,z,k,P,D in r])
