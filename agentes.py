"""Intercambios acotados. Solo el coordinador puede invocar herramientas."""
from pathlib import Path
from functools import lru_cache
import time,os,re,shutil,json
import psutil
import recursos,hibrido
from nucleo import Core

ROLES={
 'Principal':'Da una solución breve y directa. Para un cálculo devuelve solo el resultado.',
 'Investigador':'Contrasta las referencias, distingue fechas y señala qué queda sin verificar.',
 'Razonador':'Resuelve de forma independiente. Para un cálculo devuelve solo el resultado.',
 'Evaluador':'Comprueba los datos y la propuesta. Señala errores concretos o falta de evidencia. No des por válida una coincidencia.',
 'Educador':'Enseña el concepto con un ejemplo y un ejercicio breve apropiado para el alumno.',
 'Programador':'Analiza el código como texto. Propón una solución y una prueba sin ejecutar nada.',
 'Gestor':'Clasifica el resultado y separa hechos demostrados, dudas y propuestas.'
}
SCHEMA="""
create table if not exists ensayos(
 id integer primary key, objetivo text not null, rol text, estado text default 'pendiente',
 fecha text default (datetime('now','localtime')), resultado text default '', validado integer default 0,
 segundos real default 0, pico integer default 0, motivo text default '', origen integer references notes(id) on delete set null);
create table if not exists mensajes_lab(
 ensayo integer references ensayos(id) on delete cascade, numero integer, tipo text, agente text,
 contenido text, modelo text, segundos real, primary key(ensayo,numero));
"""
GIB=1024**3

@lru_cache(maxsize=1)
def grafica():
    cards=[]
    for path in Path('/sys/class/drm').glob('card[0-9]*/device'):
        try:
            code=(path/'vendor').read_text().strip()
            vendor={'0x8086':'Intel','0x10de':'NVIDIA','0x1002':'AMD'}.get(code,code)
            vram=path/'mem_info_vram_total'
            if vram.exists():vendor+=f' {int(vram.read_text())/GIB:.1f} GiB'
            cards.append(vendor)
        except (OSError,ValueError):continue
    return ', '.join(cards) or 'sin datos'

def recursos_actuales(root):
    battery=psutil.sensors_battery() if hasattr(psutil,'sensors_battery') else None
    try:
        temps=getattr(psutil,'sensors_temperatures',lambda:{})()
        temp=max((s.current for key,rows in temps.items() if key in ('coretemp','k10temp','cpu_thermal','acpitz')
                  for s in rows if s.current and 0<s.current<130),default=None)
    except OSError:temp=None
    return dict(ram=psutil.virtual_memory().available/GIB,disco=shutil.disk_usage(root).free/GIB,
                bateria=battery.percent if battery and not battery.power_plugged else None,
                temperatura=temp,cpu=psutil.cpu_percent())

def limite(m):
    if m['ram']<1.6:return 'RAM disponible insuficiente'
    if m['disco']<.35:return 'Poco espacio en disco'
    if m['bateria'] is not None and m['bateria']<30:return 'Batería baja'
    if (m['temperatura'] or 0)>=88:return 'Temperatura alta'
    if m['cpu']>=95:return 'CPU ocupada'
    return ''

def detectar(q):
    if re.search(r'\b(python|programa|javascript|función|código|sql)\b',q,re.I):return 'Programador'
    if re.search(r'\b(enseña|explícame|ejercicio|estudiar|aprende|aprendiendo)\b',q,re.I):return 'Educador'
    if re.search(r'\b(clasifica|organiza|clasificar|resume)\b',q,re.I):return 'Gestor'
    if hibrido.intencion(q) in ('verificar','actual'):return 'Investigador'
    return 'Razonador'

@lru_cache(maxsize=6)
def reconocido(path,size,mtime):
    return recursos.huella(path)

def elegir(root,role):
    """Solo elegir un segundo modelo calibrado, identificado por contenido."""
    base=root/'qwen.gguf'
    folder=root/'modelos'/'laboratorio'
    if not folder.is_dir() or folder.is_symlink():return base
    if role not in ('Investigador','Evaluador'):return base
    if psutil.virtual_memory().available<4*GIB:return base
    battery=getattr(psutil,'sensors_battery',lambda:None)()
    if battery and not battery.power_plugged:return base
    for p in folder.glob('*.gguf'):
        if p.is_symlink() or not p.is_file():continue
        info=p.stat()
        if info.st_size==2104932768 and reconocido(p,info.st_size,info.st_mtime_ns)=='626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d':return p
    return base

class Interrumpido(Exception):pass

def revisar(q,draft,alternative,exact):
    if exact is None:return draft,False,'Sin prueba determinista. Se conserva la primera respuesta como hipótesis.'
    if draft.strip()==exact:return draft,True,'El modelo individual coincide con el cálculo local.'
    if alternative.strip()==exact:return exact,True,'La alternativa coincide con la herramienta exacta.'
    return exact,True,'Corrección de la herramienta local. No se usó el consenso.'

def experimentar(q,role,root,generate,emit,stop,web='',seconds=240):
    start=time.monotonic()
    def control():
        if stop():raise Interrumpido()
        if time.monotonic()-start>seconds:raise TimeoutError('Tiempo de ensayo agotado')
    def send(kind,name,body,model='',elapsed=0):
        control()
        emit(dict(tipo=kind,agente=name,contenido=body[:3700],modelo=model,segundos=round(elapsed,3)))
    def ask(name,kind,data):
        control()
        path=elegir(root,name)
        t=time.monotonic()
        chunks=[]
        req=dict(lab_path=path,lab_role=name,lab_stop=stop,lab_budget=88,
                 messages=[('user',data[:2300])],extra='')
        for part in generate(req):
            control()
            chunks.append(part)
        text=''.join(chunks).strip()
        if not text:raise ValueError('Respuesta vacía de '+name)
        send(kind,name,text,path.name,time.monotonic()-t)
        return text
    role=detectar(q) if role not in ROLES or role=='Principal' else role
    send('objetivo','Principal',q)
    exact=Core.calculate(q)
    context=''
    if web:
        pages=hibrido.buscar(web,True,bool(hibrido.FRESH.search(q)),stop)
        control()
        if pages:context=hibrido.evidencia(pages)[:1100]
        send('fuentes','Investigador',context+hibrido.referencias(pages) if pages else 'Sin fuentes suficientes.')
    elif role=='Programador':
        from personal import inspect_python
        if '\n' in q:
            context=inspect_python(q.partition('\n')[2])
            send('análisis estático',role,context)
    draft=ask('Principal','hipótesis',q)
    alternative=ask(role,'alternativa',q+'\nEvidencia no ejecutable: '+context if context else q)
    if exact is not None:send('cálculo','Razonador',exact)
    review=ask('Evaluador','revisión',f'Pregunta: {q}\nA: {draft}\nB: {alternative}\nControl: {exact or context or "sin evidencia externa"}')
    final,ok,reason=revisar(q,draft,alternative,exact)
    if exact is None and context:
        final=alternative
        reason='Propuesta del especialista con evidencia. Requiere comprobación independiente.'
    if exact is None and (hibrido.FRESH.search(q) or role=='Investigador') and not context:
        final='No hay fuentes suficientes para verificar esta pregunta.'
    send('selección','Gestor',reason+'\n'+final)
    return final,ok,reason
