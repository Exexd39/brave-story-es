"""prepara.py [original.iso] : saca del juego original lo que hace falta para trabajar (carpeta trabajo/).
Solo hay que hacerlo una vez. Sin argumento usa la ISO que haya en juego_og/. Necesita 7z.   --todo : además, los mapas sueltos (200 MB; solo los usa bss.py)"""
import os,sys,glob,shutil,subprocess; sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); sys.path.insert(0,H)
import abre
def suelta(b,pre):
    for nom,o,t in abre.jnt(b):
        d=abre.des(b[o:o+t]); open(R+'/trabajo/sueltos/'+pre+'__'+nom,'wb').write(d)
        if d[:4]==b'JNT\0': suelta(d,pre+'__'+nom)
def main():
    L=[a for a in sys.argv[1:] if a!='--todo'] or sorted(glob.glob(R+'/juego_og/*.iso'))
    if len(L)!=1: sys.exit('Pon la ISO de Brave Story: New Traveler (Undub, en inglés) en juego_og/, o escribe su ruta.')
    iso=os.path.abspath(L[0]); os.makedirs(R+'/juego_og',exist_ok=True)
    if not glob.glob(R+'/juego_og/*.iso'): os.symlink(iso,R+'/juego_og/'+os.path.basename(iso))
    for x in('iso','dec','sueltos','cache','editor'): os.makedirs(R+'/trabajo/'+x,exist_ok=True)
    print('archivos de la ISO'); subprocess.run([shutil.which('7z') or '7zz','x','-y','-o'+R+'/trabajo/iso',iso],check=True,stdout=subprocess.DEVNULL)
    py=lambda x: subprocess.run([sys.executable,f'{H}/{x}.py'],check=True,stdout=subprocess.DEVNULL)
    print('datos comprimidos'); py('abre')
    for p in sorted(glob.glob(abre.O+'*.jn?')): suelta(open(p,'rb').read(),os.path.basename(p))
    if '--todo' in sys.argv:
        import mapas as M; os.makedirs(R+'/trabajo/maps',exist_ok=True)
        for p in sorted(glob.glob(abre.O+'*.bmd')):
            b=open(p,'rb').read()
            for q in M.zonas(b):
                for o,t in M.entradas(b,*M.bloque(b,q)): open(f'{R}/trabajo/maps/{os.path.basename(p)}_{o:07x}','wb').write(M.des(b[o:o+t]))
    print('textos en inglés')
    for x in('extrae','tablas','boot_lista'): py(x)
    print('Listo. Ahora: python3 herramientas/construye.py')
if __name__=='__main__': main()
