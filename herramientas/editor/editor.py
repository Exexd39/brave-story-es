#!/usr/bin/env python3
"""Editor de Brave Story en español. Se abre en el navegador, pero todo funciona en este PC, sin internet.

  editor.py                  abrir el editor          --sin-navegador   solo el servidor
  editor.py --problemas      listar avisos (con --con-texto muestra también los textos)
  editor.py --deshacer       deshacer el último guardado
"""
import http.server,json,os,re,struct,subprocess,sys,threading,time,traceback,urllib.parse,webbrowser,zlib
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQUI)
RAIZ=os.path.dirname(os.path.dirname(AQUI)); PUERTO=int(os.environ.get('BS_PUERTO','7708')); ISO=RAIZ+'/salida/Brave_Story_ES.iso'
if not os.path.exists(RAIZ+'/trabajo/guion.json'): sys.exit('Falta la carpeta trabajo/ con los archivos sacados del juego.')
import datos as D

def png(w,h,rgba):
    tr=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+tr(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+tr(b'IDAT',zlib.compress(b''.join(b'\0'+rgba[y*w*4:(y+1)*w*4] for y in range(h))))+tr(b'IEND',b'')
def fuente():
    """letra del juego (8x16) con los acentos ya dibujados: 32 letras por fila"""
    b=bytearray(open(D.BO.B.B,'rb').read()); D.C.fuente(b); let=[chr(c) for c in range(33,127)]+list(D.C.T); m={}; w,h=256,(len(let)//32+1)*16; a=bytearray(w*h*4)
    for n,c in enumerate(let):
        q=D.C.T.get(c,ord(c)); k=q-0x21 if q<0x7f else 94+q-0xa1; o=0x1398a0+(k//4)*256; x0=(k%4)*8; m[c]=n
        for y in range(16):
            for x in range(8):
                v=(b[o+y*16+(x0+x)//2]>>(4*(x&1)))&15; p=((n//32*16+y)*w+n%32*8+x)*4; a[p:p+4]=bytes((255,255,255,v*17))
    return png(w,h,bytes(a)),m
FUENTE=fuente()

class Obra: corriendo,ok,log,t0,t1=False,None,'',0,0
def compilar():
    if Obra.corriendo: return
    Obra.corriendo,Obra.ok,Obra.log,Obra.t0=True,None,'',time.time()
    def ir():
        try:
            p=subprocess.Popen([sys.executable,'-u',RAIZ+'/herramientas/construye.py',ISO],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
            for l in p.stdout: Obra.log=(Obra.log+l)[-20000:]
            Obra.ok=p.wait()==0
        except Exception as e: Obra.ok,Obra.log=False,Obra.log+str(e)
        Obra.corriendo,Obra.t1=False,time.time()
    threading.Thread(target=ir,daemon=True).start()
def estado():
    x=os.path.exists(ISO)
    return dict(corriendo=Obra.corriendo,ok=Obra.ok,log=Obra.log,seg=round((time.time() if Obra.corriendo else Obra.t1)-Obra.t0) if Obra.t0 else 0,iso=ISO if x else None)
def probar():
    if not os.path.exists(ISO): raise ValueError('Primero crea la ISO.')
    if Obra.corriendo: raise ValueError('Espera a que termine de crearse la ISO.')
    subprocess.Popen(['flatpak','run','--user','org.ppsspp.PPSSPP',ISO],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)

class Pagina(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def responder(s,b,tipo='application/json; charset=utf-8',cod=200):
        if not isinstance(b,bytes): b=json.dumps(b,ensure_ascii=False).encode()
        s.send_response(cod); s.send_header('Content-Type',tipo); s.send_header('Content-Length',str(len(b)))
        s.send_header('Cache-Control','no-store'); s.send_header('X-Content-Type-Options','nosniff'); s.end_headers(); s.wfile.write(b)
    def atender(s,f):
        # solo esta misma página, abierta en este PC
        if s.headers.get('Host') not in(f'127.0.0.1:{PUERTO}',f'localhost:{PUERTO}'): return s.responder(dict(error='no permitido'),cod=403)
        try: f()
        except D.Conflicto as e: s.responder(dict(error=str(e)),cod=409)
        except KeyError: s.responder(dict(error='No existe'),cod=400)
        except ValueError as e: s.responder(dict(error=str(e)),cod=400)
        except(BrokenPipeError,ConnectionResetError): pass
        except Exception as e: traceback.print_exc(); s.responder(dict(error=f'Fallo interno: {e}'),cod=500)
    def do_GET(s): s.atender(s.get)
    def do_POST(s): s.atender(s.post)
    def get(s):
        u=urllib.parse.urlsplit(s.path); q=dict(urllib.parse.parse_qsl(u.query)); r=u.path
        if r=='/': return s.responder(open(AQUI+'/editor.html','rb').read(),'text/html; charset=utf-8')
        if r=='/fuente.png': return s.responder(FUENTE[0],'image/png')
        if r=='/api/fuente': return s.responder(FUENTE[1])
        if r=='/api/docs': return s.responder(D.resumen())
        if r=='/api/doc': return s.responder(D.abrir(q['id']))
        if r=='/api/estado': return s.responder(estado())
        if r=='/api/problemas': return s.responder(D.problemas())
        s.responder(dict(error='No existe'),cod=404)
    def post(s):
        n=int(s.headers.get('Content-Length') or 0)
        if s.headers.get('X-Editor')!='bs' or n>20_000_000: return s.responder(dict(error='no permitido'),cod=403)
        j=json.loads(s.rfile.read(n) or b'{}'); r=s.path
        if r=='/api/vista': return s.responder(D.vista(D.partir(j['id']),j['k'],j['es']))
        if r=='/api/guardar': return s.responder(dict(ok=True,n=D.guardar(j['cambios'],j.get('motivo',''))))
        if r=='/api/bueno': D.dar_por_bueno(D.partir(j['id']),j['k']); return s.responder(dict(ok=True))
        if r=='/api/deshacer': return s.responder(dict(ok=True,hecho=D.deshacer()))
        if r=='/api/buscar': return s.responder(D.buscar(j['q'],j.get('donde','es'),j.get('mayus'),j.get('palabra'),j.get('por')))
        if r=='/api/compilar': compilar(); return s.responder(dict(ok=True))
        if r=='/api/probar': probar(); return s.responder(dict(ok=True))
        s.responder(dict(error='No existe'),cod=404)

def main():
    a=sys.argv[1:]
    if '--problemas' in a:
        P=D.problemas()['filas']
        for x in P: print(f'{x["id"]} {x["k"]}: {x["msg"]}'+(f'\n    {x["es"]}' if '--con-texto' in a else ''))
        return print(len(P),'avisos')
    if '--deshacer' in a: return print(D.deshacer() or 'No hay nada que deshacer')
    url=f'http://127.0.0.1:{PUERTO}/'
    try: srv=http.server.ThreadingHTTPServer(('127.0.0.1',PUERTO),Pagina)
    except OSError: print('El editor ya estaba abierto:',url); return webbrowser.open(url) if '--sin-navegador' not in a else None
    print(f'Editor de Brave Story abierto en {url}\nPara cerrarlo: Ctrl+C')
    if '--sin-navegador' not in a: threading.Timer(.4,webbrowser.open,[url]).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: print()
if __name__=='__main__': main()
