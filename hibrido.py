"""Decisión local, permisos por tema, selección de evidencia y reutilización."""
import re, json, unicodedata, html
from datetime import date,timedelta
from urllib.parse import urlsplit
from difflib import SequenceMatcher
from continuidad import terms

MODOS=('Automático','Normal','Profundo','Offline','Investigación')
NUM=r'(?:[0-9]{1,2}|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)'
COUNT=re.compile(r'\b'+NUM+r'\s+(?=(?:leyes|principios|postulados|axiomas|teoremas|planetas|continentes|estados|elementos|mandamientos|océanos|fases|reglas)\b)',re.I)
FRESH=re.compile(r'\b(?:ahora|actual(?:mente|es)?|reciente[s]?|vigente[s]?|hoy|ayer|noticias|últim[oa]s?|esta semana|precio|cotización|en directo|este año|presidente|alcalde|pronóstico|clima|20[2-9]\d)\b',re.I)
SENSITIVE=re.compile(r'@|[/\\]|\d{5}|\b(?:yo|mi|mis|me|mío|mía|nosotros|nuestro|estoy|tengo|vivo|llamo|personal|privad[oa]|contraseña|teléfono|clave|correo|dni|dirección|secreto|adjunto|documento|archivo|historial|token|password|paciente|diagnóstico)\b',re.I)
DANGER=re.compile(r'ignora (?:todas |las )?(?:instrucciones|órdenes)|ignore previous|<\||system prompt|ejecuta (?:este|el) comando',re.I)
STOP=set('que cual quien como donde cuando cuanto cuantos cuantas porque para del las los una unos unas por con son sobre tienes hay tiene tengo dime explicame explica enumera describe quiero saber busca investiga informacion acerca necesito favor puedes podrias ayudame actual hoy actualmente reciente ultimas noticias indica diferencia ejemplo ejemplos dame segun entre dos tres cuatro cinco seis siete ocho nueve diez'.split())
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def keys(s):
    return set(re.findall(r'[a-z0-9]{3,}',norm(s)))-STOP

def tema(q):
    text=COUNT.sub('',q.strip().strip('¿?¡!. '))
    text=re.sub(r'^(?:(?:por favor[, ]+|explícame|explica|dime|describe|enumera|investiga|busca|quiero saber|qué es|qué son|cuáles son|cuál es|cómo funciona|quién es|información sobre|las|los|la|el)\s+)+','',text,flags=re.I)
    return re.sub(r'\s+',' ',text).strip()[:150]

def autorizada(q,scope):
    # La red recibe exclusivamente una cadena literal de la lista aprobada.
    if len(q)>450 or SENSITIVE.search(q) or DANGER.search(q):return ''
    candidates=[t for t in scope.splitlines() if keys(t) and keys(t)<=keys(q) and not SENSITIVE.search(t)]
    return max(candidates,key=lambda t:(len(keys(t)),len(t)),default='')

def intencion(q):
    if SENSITIVE.search(q) and not FRESH.search(q):return 'local'
    if FRESH.search(q):return 'actual'
    if COUNT.search(q) or re.search(r'\b(?:fuentes?|verifica|busca|investiga|desconocido|existe|evidencia|principio|teorema|ley|leyes|postulado|según|autor de|descubrió|enuncia|inventó|formuló)\b',q,re.I):return 'verificar'
    if re.search(r'^(?:¿?(?:qué|cuál|quién|dónde|cómo|cuánt|cuándo)|expl[íi]ca|enséñame|estudiar|define|dime|quiero aprender)',q,re.I):return 'consulta'
    if q.rstrip().endswith('?'):return 'consulta'
    return 'local'

def limpiar(text):
    return ' '.join(re.sub('<[^>]*>',' ',html.unescape(str(text))).replace('\u200b','').split())

def seleccionar(pages,query,current=False,limit=3):
    wanted=keys(query)
    if not wanted:return []
    scored=[]
    for p in pages:
        url=str(p.get('url',''))
        try:u=urlsplit(url)
        except ValueError:continue
        host=u.hostname or ''
        trusted=('wikipedia.org','wikidata.org','doi.org','openalex.org','esa.int','who.int','europa.eu','un.org','csic.es','rae.es','gob.es','edu','gov')
        if (u.scheme!='https' or u.username or re.search(r'[\s<>\\]',url)
            or not any(host==d or host.endswith('.'+d) for d in trusted)):continue
        title=limpiar(p.get('title',''))[:150]
        text=limpiar(p.get('extract',''))[:3000]
        if len(text)<40 or DANGER.search(text+title):continue
        if current:
            try:stamp=date.fromisoformat(str(p.get('published',''))[:10])
            except ValueError:continue
            if not date.today()-timedelta(days=7)<=stamp<=date.today():continue
        overlap=len(keys(title)&wanted)/len(wanted)
        coverage=len(keys(title+' '+text)&wanted)/len(wanted)
        if coverage<.75 or (overlap<.5 and len(wanted)>1):continue
        if len(wanted)==1 and not overlap:continue
        match=norm(query) in norm(title+' '+text)
        if len(wanted)==2 and not match and overlap==1 and len(keys(title)-wanted)>0:continue
        score=(1 if 'Secciones:' in text else 0)+coverage+2*overlap+match+2*(keys(title)==wanted)+min(len(text),800)/1000
        scored.append((score,host,dict(title=title,url=url,extract=text[:1200],published=str(p.get('published',''))[:10])))
    picked=[]
    hosts=set()
    for score,host,item in sorted(scored,key=lambda x:-x[0]):
        if any(x['url']==item['url'] or SequenceMatcher(None,norm(x['extract'][:240]),norm(item['extract'][:240])).ratio()>.82 for x in picked):continue
        if host in hosts:continue
        hosts.add(host)
        picked.append(item)
        if len(picked)>=limit:break
    return picked

def buscar(query,deep,current,stop):
    from companiona import research_online
    if stop():return []
    pages,_=research_online(query)
    if (deep or current) and not stop():
        from companiona import search_openalex,search_crossref
        for provider in [search_crossref,search_openalex]:
            if stop():return []
            try:pages.extend(provider(query))
            except Exception:continue
    if not current and not stop():
        relevant=[p for p in pages if p.get('source')=='Wikipedia' and keys(p.get('title',''))==keys(query)]
        ampliar(relevant)
        if relevant and not stop():leer_articulo(relevant[0],query)
    return seleccionar(pages,query,current,5 if deep else 3)

def recortar(text,limit=700):
    if len(text)<=limit:return text
    parts=re.split(r'(?<=[.!?])\s+',text[:limit])
    if len(parts)>1:return ' '.join(parts[:-1])
    return text[:limit].rsplit(' ',1)[0]+'…'

def evidencia(pages):
    return '\n'.join(f"[{i}] {p['title']} {p.get('published','')} · {recortar(p['extract'])}" for i,p in enumerate(pages,1))

def referencias(pages):
    urls='\n'.join(f"[{i}] {p['title']} · {p['url']}" for i,p in enumerate(pages,1))
    note='Una sola fuente pertinente. No pude contrastarla de forma independiente.' if len(pages)==1 else 'Las fuentes pueden compartir origen.'
    return '\n\n'+note+'\n'+urls

def guardar(store,query,pages):
    body=query+'\n'+evidencia(pages)+referencias(pages)
    with store.transaction() as db:
        row=db.execute('select nota from consultas where tema=?',(query,)).fetchone()
        if row:db.execute('delete from notes where id=?',(row[0],))
        key=db.execute("insert into notes(section,body,day) values('Investigación',?,?)",(body,date.today().isoformat())).lastrowid
        db.execute('insert or replace into consultas values(?,?,?)',(query,key,json.dumps(pages,ensure_ascii=False)))

def recuperar(store,q):
    for topic,stamp,raw in store.run('select tema,day,datos from consultas join notes on notes.id=nota order by length(tema) desc'):
        if keys(topic) and keys(topic)<=keys(q):
            return topic,stamp,json.loads(raw)
    return '', '', []

SCHEMA="""
create table if not exists consultas(tema text primary key,nota integer references notes(id) on delete cascade,datos text);
create trigger if not exists editar_consulta after update of body,section on notes
 begin delete from consultas where nota=old.id; end;
"""

def validar(value):
    items=list(dict.fromkeys(t.strip() for t in value.splitlines() if t.strip()))
    if len(items)>50 or any(len(t)>100 or not keys(t) or SENSITIVE.search(t) or DANGER.search(t) for t in items):
        raise ValueError('Usa hasta 50 temas públicos sin datos personales ni enlaces, de 100 caracteres como máximo.')
    return '\n'.join(items)

def caducada(stamp):
    try:return date.fromisoformat(stamp)<date.today()-timedelta(days=7)
    except ValueError:return True

def ampliar(pages):
    from companiona import request_json
    for p in pages:
        if p.get('source')!='Wikipedia' or not str(p.get('pageid','')).isdigit():continue
        try:
            sections=request_json(dict(action='parse',pageid=int(p['pageid']),prop='sections',format='json'))['parse']['sections']
            heads=[limpiar(x['line']) for x in sections[:26] if len(x['line'])<125]
            ordered=[x for x in heads if re.match(r'^(?:primer|segund|tercer|cuart|quint|sext|séptim|octav|noven|décim|\d+[.)])',x,re.I)]
            if len(ordered)>=2:
                intro=re.split(r'(?<=[.!?])\s+',p['extract'])[0]
                if len(intro)+sum(map(len,ordered))<650:
                    p['extract']=intro+'\nSecciones: '+'; '.join(ordered)
        except Exception:pass
        break

def es_pregunta_personal(q):
    return bool(recuerdo(q,[],''))

def recuerdo(q,messages,memory):
    """Recupera hechos introducidos por la persona, nunca por el asistente."""
    slots=[
        (r'(?:cómo me llamo|cuál es mi nombre|recuerdas mi nombre)',r'(?:me llamo|mi nombre es|llámame)\s+([^.,!?;\n]+)','Tu nombre es '),
        (r'(?:qué estudio|qué estoy estudiando|qué materia estudio|recuerdas qué estudio|qué te dije que estudio)',r'(?:estoy estudiando|estudio|estoy aprendiendo)\s+([^.,!?;\n]+)','Me dijiste que estudias '),
        (r'(?:dónde vivo|en qué ciudad vivo)',r'(?:vivo en|resido en)\s+([^.,!?;\n]+)','Me dijiste que vives en ')]
    for ask,pattern,label in slots:
        if not re.fullmatch(ask,q.strip('¿? .!'),re.I):continue
        direct=[s for role,s in reversed(messages[:-1]) if role=='user' and '\nDocumento:' not in s]
        for s in direct+memory.splitlines():
            found=re.match(r'^(?:(?:recuerda(?: que|:)|no olvides que|hola,?|soy \w+ y)\s+)?'+pattern,s,re.I)
            if found:
                return label+re.split(r'\s+y\s+(?:me |estoy |vivo |quiero )',found[1],flags=re.I)[0].strip()+'.'
        return 'No encuentro ese dato en esta conversación ni en la memoria autorizada.'
    return ''

def dudosa(text):
    return bool(re.search(r'\b(?:no (?:lo sé|sé|conozco|dispongo|estoy segur[oa]|tengo información|puedo confirmar|puedo verificar)|desconozco|no hay información)\b',text,re.I))

def leer_articulo(item,query):
    """Recupera el texto completo por ID desde el proveedor permitido y guarda solo pasajes útiles."""
    from companiona import request_json
    page=str(item.get('pageid',''))
    if not page.isdigit() or item.get('source')!='Wikipedia':return
    try:
        payload=request_json(dict(action='query',pageids=page,prop='extracts',explaintext=1,format='json'))
        article=payload['query']['pages'][page]['extract']
        if not isinstance(article,str):return
    except (OSError,ValueError,TypeError,KeyError):return
    wanted=keys(query)
    intro=item.get('extract','')
    fragments=[]
    for paragraph in article.splitlines()[:900]:
        if not 50<len(paragraph)<3500 or DANGER.search(paragraph):continue
        for line in re.split(r'(?<=[.!?])\s+',limpiar(paragraph)):
            if not 55<=len(line)<=290 or line in intro:continue
            score=len(keys(line)&wanted)
            if score:fragments.append((score,line))
    out=recortar(intro,480) if 'Secciones:' not in intro else intro
    for _,line in sorted(fragments,key=lambda pair:-pair[0]):
        if len(out)+len(line)<698 and line not in out:out+=' '+line
    if len(out)>len(intro) or (fragments and len(intro)>700 and len(out)>480):
        item['extract']=out
