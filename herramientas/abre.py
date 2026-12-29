"""Descomprime los .jnz/.bsz/... (LZMA «alone») y desempaqueta los contenedores JNT."""
import lzma,os,struct,sys,glob,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U=R+'/trabajo/iso/PSP_GAME/USRDIR/'; O=R+'/trabajo/dec/'
def des(b):
    if b[:5]==b'\x5d\0\0\x80\0':
        n=struct.unpack('<Q',b[5:13])[0]; d=lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(b)
        if len(d)!=n: print('  corto',len(d),'de',n)
        return d
    return b
def jnt(b):
    """[(nombre, desplazamiento, tamaño)] de un contenedor JNT."""
    assert b[:4]==b'JNT\0'; n=struct.unpack('<I',b[0x18:0x1c])[0]; r=[]
    for i in range(n):
        e=b[0x20+i*0x28:0x48+i*0x28]; r.append((e[:0x20].split(b'\0')[0].decode('latin1'),)+struct.unpack('<2I',e[0x20:0x28]))
    return r
if __name__=='__main__':
    c=collections.Counter()
    for p in sorted(glob.glob(U+'*')):
        n=os.path.basename(p); b=open(p,'rb').read()
        if n.endswith(('.sgd','.dat')): continue
        try: d=des(b)
        except Exception as e: print('ERR',n,e); continue
        c[(n.rsplit('.',1)[1],d[:4],d is not b)]+=1; open(O+n,'wb').write(d)
    for k,v in c.items(): print(k,v)
