"""Herramientas locales de agenda. Solo reciben texto directo del usuario."""
import re
from datetime import datetime, date, timedelta
from pathlib import Path
from uuid import uuid4

SCHEMA="""
create table if not exists citas(
 id integer primary key references notes(id) on delete cascade,
 momento text not null, prioridad text, ciclo integer, avisado integer default 0,
 uid text unique);
create table if not exists fichas(
 id integer primary key, materia text, pregunta text, respuesta text,
 vence text, nivel integer default 0, aciertos integer default 0, intentos integer default 0);
create table if not exists cola(
 id integer primary key, tema text, estado text, fecha text, error text default '');
"""

def create(store,section,title,when,priority='normal',repeat=0,uid=None):
    if not title.strip():raise ValueError('Falta el nombre')
    with store.transaction() as db:
        k=db.execute('insert into notes(section,body,day) values(?,?,?)',(section,title,when.date().isoformat())).lastrowid
        db.execute('insert into citas values(?,?,?,?,0,?)',(k,when.isoformat(timespec='minutes'),priority,repeat,uid or str(uuid4())))
    return k

def parse(text):
    text=text.strip().rstrip('?.')
    text=re.sub(r'^¿?(?:(?:por favor[, ]+)|(?:puedes |podrías |quiero que |necesito que ))','',text,flags=re.I)
    text=re.sub(r'[, ]+por favor$','',text,flags=re.I)
    if re.fullmatch(r'deshacer|deshaz(?: la última acción| lo último)?',text,re.I):return ('undo',)
    if re.fullmatch(r'¿?(?:qué recuerdas de mí|mis recuerdos|ver recuerdos|qué sabes de mí)',text,re.I):return ('memories',)
    if re.search(r'^(?:organiza|planifica|organizar|planificar|hazme un plan|ayúdame a organizar).*\bsemana(?:l)?\b',text,re.I):return ('weekly',)
    m=re.fullmatch(r'(?:crea (?:una )?nota|guarda (?:una )?nota|toma nota|anota esto)\s*:?\s+(.+)',text,re.I)
    if m:return ('note',m[1])
    if re.match(r'^prefiero\s+',text,re.I):return ('learn',text)
    m=re.fullmatch(r'(?:recuerda que|no olvides que|ten en cuenta que|guarda en (?:tu )?memoria(?: que)?|acuérdate de que|quiero que recuerdes que|recuerdes que|recordar que)\s+(.+)',text,re.I)
    if m:return ('learn',m[1])
    if re.fullmatch(r'¿?(?:qué proyectos tengo|mis proyectos|muéstrame mis proyectos)',text,re.I):return ('projects',)
    m=re.fullmatch(r'(?:crea|crear|inicia|abre|añade|quiero empezar) (?:un |el )?proyecto(?: llamado| de nombre)?\s*:?\s+(.+)',text,re.I)
    if m:return ('project',m[1])
    text=re.sub(r'^(?:apunta en mi agenda|anota en (?:mi |la )?agenda|tengo una cita|agéndame)\s+', 'crea un evento ',text,flags=re.I)
    text=re.sub(r'^(?:avísame|hazme acordar|recordarme|ponme un recordatorio|recuérdame que)\s+', 'recuérdame ',text,flags=re.I)
    text=re.sub(r'^(?:crear|añadir|programar|anota|apunta|crees) (?:una? )?(?=tarea|evento|recordatorio|cita)', 'crea ',text,flags=re.I)
    text=re.sub(r'\ba las? (\d{1,2})(?![\d:])\b',r'a las \1:00',text,flags=re.I)
    if re.fullmatch(r'¿?(?:qué tengo|qué tareas tengo|qué tengo pendiente|qué hay en mi agenda)(?: para)? mañana',text,re.I):return ('tomorrow',)

    if re.fullmatch(r'¿?(?:qué tengo|mi agenda|ver agenda|mis tareas|listar tareas|qué tareas tengo)(?: (?:para )?hoy)?',text,re.I):
        return ('list',text.lower().endswith('hoy'))
    m=re.fullmatch(r'(?:completa|termina|marca como hecha) (?:la )?tarea #?(\d+)',text,re.I)
    if m:return ('done',int(m[1]))
    m=re.fullmatch(r'(?:corrige|recuerda|corrección)\s*:\s*(.+)',text,re.I|re.S)
    if m:return ('learn',m[1])
    m=re.match(r'(?:crea|añade|agrega|programa|agenda) (?:un |una |la |el )?(tarea|evento|cita|recordatorio)\s*:?\s*|recuérdame\s+|(?:mueve|cambia|aplaza) (?:la |el )?(?:tarea|evento|cita) #?(\d+)\s+',text,re.I)
    if not m:return
    rest=text[m.end():]
    d=re.search(r'\b(hoy|mañana|pasado mañana|\d{4}-\d\d-\d\d)\b',rest,re.I)
    t=re.search(r'\b(?:a las?\s+)?(\d{1,2}):(\d\d)\b',rest,re.I)
    day=date.today()
    if d:
        val=d[1].lower()
        day=date.fromisoformat(val) if '-' in val else day+timedelta(days=['hoy','mañana','pasado mañana'].index(val))
    when=datetime.combine(day,datetime.min.time()).replace(hour=int(t[1]) if t else 9,minute=int(t[2]) if t else 0)
    if m[2]:
        if not (t or d):raise ValueError('Indica fecha u hora.')
        return ('move',int(m[2]),when)
    p=re.search(r'prioridad (alta|media|baja)',rest,re.I)
    rec=re.search(r'cada (día|semana)|diaria|semanal',rest,re.I)
    for part in [d,t,p,rec]:
        if part:rest=rest.replace(part[0],'')
    title=re.sub(r'\s+',' ',rest).strip(' ,')
    title=re.sub(r'\s+para$','',title)
    if not title:raise ValueError('Indica el título de la tarea o evento.')
    return ('create','Agenda' if (m[1] or '').lower() in ('evento','cita') else 'Tareas',title,when,p[1].lower() if p else 'normal',(7 if 'seman' in rec[0] else 1) if rec else 0)

def listing(store,start='',end='9999'):
    rows=store.run("""select n.id,n.section,n.body,coalesce(c.momento,n.day,''),c.prioridad,n.done from notes n
    left join citas c on c.id=n.id where n.section in ('Tareas','Agenda')
    and coalesce(n.day,'') between ? and ? order by n.done,4,n.id""",start,end)
    return '\n'.join(f"{'✓' if done else '•'} {section} #{k} · {day.replace('T',' ')} · {body} {priority or ''}" for k,section,body,day,priority,done in rows) or 'Sin tareas ni eventos.'

def execute(store,cmd):
    action,*args=cmd
    if action=='projects':
        return '\n'.join('• '+body for body, in store.run("select body from notes where section='Proyectos' order by id desc")) or 'No hay proyectos.'
    if action=='project':
        store.run("insert into notes(section,body,day) values('Proyectos',?,?)",args[0],date.today().isoformat())
        return 'Proyecto creado: '+args[0]
    if action=='tomorrow':
        day=(date.today()+timedelta(days=1)).isoformat()
        return listing(store,day,day)
    if action=='list':
        today=date.today().isoformat()
        return listing(store,today,today) if args[0] else listing(store)
    if action=='create':
        key=create(store,*args)
        return f'Guardado en {args[0]} con número {key} para {args[2]:%d/%m/%Y %H:%M}.'
    if action=='learn':
        if store.run("select 1 from notes where section='Memoria' and body=?",args[0]).fetchone():return 'Ya estaba en Memoria.'
        store.run("insert into notes(section,body,day) values('Memoria',?,?)",args[0],date.today().isoformat())
        return 'Guardado en Memoria para futuros chats locales.'
    k=args[0]
    row=store.run("select section from notes where id=? and section in ('Tareas','Agenda')",k).fetchone()
    if not row:return 'No existe ese número.'
    if action=='done':
        if row[0]!='Tareas':return 'El número pertenece a un evento.'
        store.run('update notes set done=1 where id=?',k)
        return f'Tarea #{k} completada.'
    when=args[1]
    with store.transaction() as db:
        db.execute('update notes set day=?,done=0 where id=?',(when.date().isoformat(),k))
        db.execute("""insert into citas values(?,?,'normal',0,0,?) on conflict(id) do update set
        momento=excluded.momento,avisado=0""",(k,when.isoformat(timespec='minutes'),str(uuid4())))
    return f'#{k} actualizado para {when:%d/%m/%Y %H:%M}.'

def reminders(store,now):
    rows=list(store.run("""select c.id,n.body,c.momento,c.ciclo from citas c join notes n on n.id=c.id
    where n.done=0 and c.avisado=0 and c.momento<=? order by c.momento limit 5""",now.isoformat(timespec='minutes')))
    for k,title,stamp,days in rows:
        if days:
            target=datetime.fromisoformat(stamp)
            while target<=now:target+=timedelta(days=days)
            execute(store,('move',k,target))
        else:store.run('update citas set avisado=1 where id=?',k)
        yield title

def export_calendar(store,path):
    from icalendar import Calendar,Event
    cal=Calendar()
    cal.add('version','2.0')
    cal.add('prodid','-//Dirix24//Agenda//ES')
    for title,day,stamp,uid,k in store.run("""select body,day,momento,uid,n.id from notes n left join citas c on n.id=c.id
        where section in ('Agenda','Tareas') and day<>''"""):
        item=Event()
        item.add('uid',uid or f'nota-{k}@daras')
        item.add('summary',title)
        item.add('dtstart',datetime.fromisoformat(stamp) if stamp else date.fromisoformat(day))
        cal.add_component(item)
    Path(path).write_bytes(cal.to_ical())

def import_calendar(store,path):
    from icalendar import Calendar
    if Path(path).stat().st_size>2000000:raise ValueError('Calendario demasiado grande')
    count=0
    for event in Calendar.from_ical(Path(path).read_bytes()).walk('VEVENT')[:500]:
        uid=str(event.get('uid') or uuid4())
        if store.run('select 1 from citas where uid=?',uid).fetchone():continue
        point=event.decoded('dtstart')
        if not isinstance(point,datetime):point=datetime.combine(point,datetime.min.time()).replace(hour=9)
        if point.tzinfo:point=point.astimezone().replace(tzinfo=None)
        create(store,'Agenda',str(event.get('summary','Evento')),point,uid=uid)
        count+=1
    return count

def grade(store,key,answer):
    correct,level=store.run('select respuesta,nivel from fichas where id=?',key).fetchone()
    ok=correct.strip().casefold()==answer.strip().casefold()
    level=min(6,level+1) if ok else 0
    due=date.today()+timedelta(days=[1,2,4,7,14,30,60][level])
    store.run('update fichas set nivel=?,vence=?,intentos=intentos+1,aciertos=aciertos+? where id=?',level,due.isoformat(),int(ok),key)
    return ok,correct,due

SENSIBLE=re.compile(r'@|(?:\d[ -]?){7,}|\b(?:mi nombre|me llamo|apellido|clave|password|contraseñas?|contraseña|token|secreto|privad[oa]|api[_ -]?key|tarjeta|banco|iban|dni|pasaporte|diagnóstico|medicación|enfermedad|teléfono|dirección|salud|médic[oa]|alergia|pin|credencial|salario)\b',re.I)
STUDY=re.compile(r'^(?:estoy (?:estudiando|aprendiendo)|estudio|curso)\s+(.+)',re.I)
UNDO="""
create table if not exists acciones_locales(
 nota integer primary key references notes(id) on delete cascade, serie integer unique);
create trigger if not exists invalidar_deshacer after update on notes
 begin delete from acciones_locales where nota=old.id; end;
create trigger if not exists invalidar_cita after update on citas
 begin delete from acciones_locales where nota=old.id; end;
"""

def memoria_activa(store):
    if store.core.pref('memory','1')!='1':return []
    return [s for s, in store.run("select body from notes join permisos on nota=id where section='Memoria' and usar=1 order by id desc limit 60")]

def semanal(store):
    match=next((m for s in memoria_activa(store) if (m:=STUDY.match(s))),None)
    if not match:return '¿Qué materia quieres planificar? Puedes decir «Recuerda que estoy estudiando…» y pedirme después que organice tu semana.'
    subject=match[1]
    result=[f'Te propongo esta semana de {subject}. Aún no he cambiado tu agenda.']
    for i,exercise in enumerate(['Haz un diagnóstico y anota dudas','Repasa los conceptos difíciles','Resuelve dos ejercicios guiados','Explica un concepto sin mirar apuntes','Practica con un problema nuevo','Haz una prueba corta','Revisa errores y prepara el próximo repaso']):
        day=date.today()+timedelta(days=i)
        busy=store.run("select count(*) from notes where day=? and section in ('Tareas','Agenda') and done=0",day.isoformat()).fetchone()[0]
        result.append(f'- {day:%d/%m} · {15 if busy else 35} min · {exercise}'+(f' ({busy} compromisos pendientes)' if busy else ''))
    return '\n'.join(result)

def local(store,cmd):
    action,*args=cmd
    if action=='weekly':return semanal(store)
    if action=='memories':
        return '\n'.join('• '+s for s in memoria_activa(store)) or 'No hay recuerdos disponibles con permiso de uso.'
    if action=='undo':
        with store.transaction() as db:
            row=db.execute('select nota from acciones_locales order by serie desc limit 1').fetchone()
            if not row:return 'No hay una creación reciente que se pueda deshacer.'
            db.execute('delete from notes where id=?',row)
        return 'He deshecho la última creación local. El historial de la conversación se conserva.'
    if action not in ('learn','note','create','project'):return execute(store,cmd)
    if action=='learn' and store.core.pref('memory','1')!='1':
        return 'La memoria está desactivada. No he guardado el dato como recuerdo.'
    with store.transaction() as db:
        if action=='create':
            section,title,when,priority,repeat=args
            key=db.execute('insert into notes(section,body,day) values(?,?,?)',(section,title,when.date().isoformat())).lastrowid
            db.execute('insert into citas values(?,?,?,?,0,?)',(key,when.isoformat(timespec='minutes'),priority,repeat,str(uuid4())))
            response=f'He anotado «{title}» en {section} para el {when:%d/%m a las %H:%M} (#{key}).'
        else:
            section={'learn':'Memoria','note':'Biblioteca','project':'Proyectos'}[action]
            body=args[0].strip()
            if db.execute('select 1 from notes where section=? and body=?',(section,body)).fetchone():
                return f'Ya lo tenía guardado en {section}.'
            key=db.execute('insert into notes(section,body,day) values(?,?,?)',(section,body,date.today().isoformat())).lastrowid
            study=STUDY.match(body)
            response={'learn':'Lo recordaré. Tendré en cuenta esa información en nuestras conversaciones.',
                      'note':'He guardado la nota en Biblioteca.','project':'He creado el proyecto «'+body+'».'}[action]
            if action=='learn' and study:
                response=f'Lo recordaré. Tendré en cuenta que estás estudiando {study[1]} cuando te ayude con tus estudios.'
        db.execute('insert into acciones_locales select ?,coalesce(max(serie),0)+1 from acciones_locales',(key,))
        db.execute('delete from acciones_locales where serie <= (select max(serie)-20 from acciones_locales)')
    return response
