"""Consolidación local de notas autorizadas y comparación descriptiva de fuentes."""
from datetime import date,datetime,timedelta
from collections import Counter
import re, hashlib, html
from urllib.parse import urlparse
from continuidad import terms,digest

SCHEMA="""
create table if not exists indice(
 nota integer primary key references notes(id) on delete cascade,
 huella text not null, extracto text not null, clave text, valor text);
create index if not exists por_huella on indice(huella);
create table if not exists diario(
 dia text primary key, incorporaciones integer, repetidas integer, conflictos integer);
create table if not exists agenda_web(
 tarea integer primary key references cola(id) on delete cascade, intervalo integer not null);
create trigger if not exists invalidar_nota after update of body,section on notes
 begin delete from indice where nota=old.id; end;
"""
def normalize(s):
    return ' '.join(s.casefold().split()).strip(' .')

def preference(text):
    m=re.fullmatch(r'(?:mi |el |la )?([\wáéíóú ñ]{2,65}?)\s*(?: es |:|=)\s*(.+)',normalize(text))
    return (m[1],m[2]) if m else (None,None)

def consolidate(store,today=None,force=False):
    day=(today or date.today()).isoformat()
    if not force and store.run('select 1 from diario where dia=?',day).fetchone():
        if not store.run('''select 1 from notes n left join indice i on i.nota=n.id
            where i.nota is null and n.section in ('Memoria','Biblioteca','Investigación') limit 1''').fetchone():
            return False
    rows=list(store.run("""select n.id,n.body,n.section from notes n left join indice i on i.nota=n.id
        where i.nota is null and n.section in ('Memoria','Biblioteca','Investigación')"""))
    with store.transaction() as db:
        for key,text,section in rows:
            normalized=normalize(text)
            attr,value=preference(text) if section=='Memoria' else (None,None)
            db.execute('insert into indice values(?,?,?,?,?)',(key,hashlib.sha256(normalized.encode()).hexdigest(),digest(text,350),attr,value))
        repeated=db.execute('select count(*)-count(distinct huella) from indice').fetchone()[0]
        conflicts=db.execute('select count(*) from (select clave from indice where clave is not null group by clave having count(distinct valor)>1)').fetchone()[0]
        db.execute("""insert into diario values(?,?,?,?) on conflict(dia) do update set
         incorporaciones=incorporaciones+excluded.incorporaciones,repetidas=excluded.repetidas,conflictos=excluded.conflictos""",
         (day,len(rows),repeated,conflicts))
    return True

def report(store):
    consolidate(store,force=True)
    lines=['Últimas consolidaciones · incorporaciones / duplicados / posibles conflictos']
    for d,a,b,c in store.run('select * from diario order by dia desc limit 14'):
        lines.append(f'{d}    {a} / {b} / {c}')
    lines.append('\nPreferencias para revisar en Memoria')
    for key,vals in store.run('select clave,group_concat(distinct valor) from indice where clave is not null group by clave having count(distinct valor)>1'):
        lines.append(f'{key}: {vals}')
    lines.append('\nExtractos de tus últimas notas y fuentes')
    for s, in store.run('select extracto from indice where nota in (select max(nota) from indice group by huella) order by nota desc limit 15'):
        lines.append('• '+s)
    return '\n'.join(lines)

def contrast(pages,query):
    docs=[]
    seen=set()
    ignore=terms('para entre desde cuando como sobre pero porque esta este está estos sido hace también tiene donde hasta puede años cada todas más según solo parte antes después otros estas todo otro')
    def clean(s):
        return ' '.join(re.sub('<[^>]*>',' ',html.unescape(str(s))).split())
    for item in pages:
        url=str(item.get('url','')).strip()
        try:link=urlparse(url)
        except ValueError:continue
        if link.scheme not in ('http','https') or not link.hostname or link.username or re.search(r'[\s<>]',url):continue
        host=link.hostname.removeprefix('www.')
        text=clean(item.get('extract',''))[:1200]
        if len(text)<20 or normalize(text) in seen:continue
        seen.add(normalize(text))
        docs.append((host,url,clean(item.get('title',''))[:120],text))
    if not docs:return ''
    # Preferir editores distintos antes de rellenar los huecos.
    first={}
    for doc in docs:first.setdefault(doc[0],doc)
    selected=(list(first.values())+[d for d in docs if d!=first[d[0]]])[:6]
    groups={}
    lines=[]
    for i,(host,url,title,text) in enumerate(selected,1):
        groups.setdefault(host,set()).update(terms(text)-ignore-terms(query))
        lines.append(f'[{i}] {title} · {host}\n\n{text}\n\n{url}')
    top=[f'Consulta del {date.today().isoformat()} · {len(groups)} dominios · {len(selected)} extractos']
    if len(groups)<2:top.append('Solo hay un dominio. Falta contraste externo.')
    else:
        tally=Counter(term for words in groups.values() for term in sorted(words) if len(term)>=5)
        shared=[w for w,n in tally.most_common() if n>=2][:7]
        top.append('Términos comunes: '+(', '.join(shared) if shared else 'sin coincidencias destacables.'))
        medidas={}
        for i,(host,_,_,text) in enumerate(selected,1):
            for num,unidad in re.findall(r'(?<![\w.,-])(\d+(?:[.,]\d+)?)\s*(%|km|kg|millones)(?!\w)',text,re.I):
                medidas.setdefault(unidad.casefold(),{}).setdefault(host,set()).add(num.replace(',','.'))
            values=re.findall(r'(?<!\w)\d+(?:[.,]\d+)?(?:\s*%|\s*km|\s*kg|\s*millones)?(?!\w)',text)
            if values:top.append(f'[{i}] Cifras para comparar: '+', '.join(dict.fromkeys(values[:6])))
        for unidad,datos in medidas.items():
            if len(datos)<2:continue
            comunes=set.intersection(*datos.values())
            detalle=' · '.join(host+' '+', '.join(sorted(nums)[:5]) for host,nums in datos.items())
            top.append(('Valores compartidos en ' if comunes else 'Valores distintos en ')+unidad+' · '+detalle+
                       '. Comprueba fecha, magnitud y población antes de comparar.')
        top.append('Los dominios pueden compartir origen. Coincidir en palabras o cifras no verifica una afirmación.')
    return '\n\n'.join(top+lines)

def next_run(store,key,now):
    row=store.run('select intervalo from agenda_web where tarea=?',key).fetchone()
    if row:
        return ('pendiente',(now+timedelta(days=row[0])).isoformat(timespec='minutes'))
    return ('lista',now.isoformat(timespec='minutes'))
