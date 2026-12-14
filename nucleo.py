"""Coordinación de servicios locales. Contrato de almacenamiento 1."""
from contextlib import contextmanager
from datetime import date,timedelta
from fractions import Fraction
from statistics import median,mean
import re,sqlite3
from continuidad import digest,terms
import aula,gestion

SCHEMA="""
create index if not exists turns_chat_id on turns(chat,id);
create table if not exists etiquetas(
 chat integer primary key references chats(id) on delete cascade,
 proyecto text default '',fijado integer default 0,compartir integer default 0);
create table if not exists bloques(
 chat integer references chats(id) on delete cascade,
 nivel integer, tramo integer, texto text, primary key(chat,nivel,tramo));
create table if not exists pendientes(
 chat integer references chats(id) on delete cascade, tramo integer, primary key(chat,tramo));
create table if not exists permisos(
 nota integer primary key references notes(id) on delete cascade,
 origen text default 'Usuario', fecha text default current_date, usar integer default 1,
 confianza integer default 100, relevancia integer default 5);
create trigger if not exists permiso_nuevo after insert on notes when new.section='Memoria' begin
 insert or ignore into permisos(nota) values(new.id);
end;
insert or ignore into permisos(nota,fecha) select id,coalesce(nullif(day,''),'sin fecha') from notes where section='Memoria';
"""
INDEX="""
create virtual table if not exists busqueda using fts5(body,content='turns',content_rowid='id',tokenize='unicode61 remove_diacritics 2');
create trigger if not exists buscar_nuevo after insert on turns begin
 insert into busqueda(rowid,body) values(new.id,new.body);
 insert or ignore into pendientes values(new.chat,new.id/32);
end;
create trigger if not exists buscar_borrar after delete on turns begin
 insert into busqueda(busqueda,rowid,body) values('delete',old.id,old.body);
 delete from bloques where chat=old.chat and ((nivel=1 and tramo=old.id/32) or (nivel=2 and tramo=old.id/512));
 insert or ignore into pendientes select old.chat,old.id/32 where exists(select 1 from chats where id=old.chat);
end;
create trigger if not exists buscar_editar after update of body on turns begin
 insert into busqueda(busqueda,rowid,body) values('delete',old.id,old.body);
 insert into busqueda(rowid,body) values(new.id,new.body);
 delete from bloques where chat=old.chat and ((nivel=1 and tramo=old.id/32) or (nivel=2 and tramo=old.id/512));
 insert or ignore into pendientes values(new.chat,new.id/32);
end;
"""
class Core:
    version=1
    def __init__(self,store):
        self.store=store
        db=store.db
        db.executescript(SCHEMA)
        self.fts=bool(db.execute("select sqlite_compileoption_used('ENABLE_FTS5')").fetchone()[0])
        if self.fts:
            db.executescript(INDEX)
            if not self.pref('fts1'):
                with store.transaction():
                    db.execute("insert into busqueda(busqueda) values('rebuild')")
                    db.execute('insert or ignore into pendientes select chat,id/32 from turns')
                    db.execute("insert into prefs values('fts1','1')")
    def pref(self,key,default=''):
        row=self.store.db.execute('select val from prefs where key=?',(key,)).fetchone()
        return row[0] if row else default
    def set(self,key,value):
        self.store.run('insert or replace into prefs values(?,?)',key,str(value))

    def compact(self,chat):
        db=self.store.db
        if not self.fts:return
        pending=list(db.execute('select tramo from pendientes where chat=?',(chat,)))
        if not pending:return
        with self.store.transaction():
            for (n,) in pending:
                texts=db.execute('select id,body from turns where chat=? and id between ? and ? order by id',(chat,32*n,32*n+31))
                group='\n'.join(f'#{k} {digest(t,120)}' for k,t in texts)
                if group:db.execute('insert or replace into bloques values(?,1,?,?)',(chat,n,digest(group,650)))
            for n in {v//16 for v, in pending}:
                rows=db.execute('select texto from bloques where chat=? and nivel=1 and tramo between ? and ? order by tramo',(chat,n*16,n*16+15))
                group='\n'.join(t for t, in rows)
                if group:db.execute('insert or replace into bloques values(?,2,?,?)',(chat,n,digest(group,900)))
            db.execute('delete from pendientes where chat=?',(chat,))

    def older(self,chat,before,question):
        self.compact(chat)
        words=sorted(terms(question),key=lambda t:(-len(t),t))[:12]
        db=self.store.db
        if self.fts and words:
            expr=' OR '.join('"'+w[:64]+'"' for w in words)
            rows=db.execute("""select t.id,t.body from busqueda join turns t on t.id=busqueda.rowid
             left join etiquetas e on e.chat=t.chat where busqueda match ? and
             ((t.chat=? and t.id<?) or (t.chat<>? and e.compartir=1))
             order by rank limit 18""",(expr,chat,before,chat))
            for ident,body in rows:yield f'[Mensaje {ident}] '+body
        else:
            for body, in db.execute('select body from turns where chat=? and id<? order by id desc limit 60',(chat,before)):
                yield body
        for txt, in db.execute('select texto from bloques where chat=? and nivel=2 and tramo<? order by tramo desc limit 8',(chat,before//512)):
            yield txt

    @staticmethod
    def calculate(text):
        answer=aula.simple_math(text)
        if answer is not None:return answer
        if len(text)>400:return
        s=text.strip().casefold().strip('¿?')
        sequence=re.fullmatch(r'(media|mediana|suma)(?: de|:)\s*([-\d.,; ]+)',s)
        if sequence:
            try:values=[Fraction(v) for v in re.split(r'[ ,;]+',sequence[2].strip())]
            except ValueError:return
            return str({'suma':sum,'media':mean,'mediana':median}[sequence[1]](values))
        convert=re.fullmatch(r'(?:convierte )?(-?\d+(?:[.,]\d+)?)\s*(mm|cm|m|km|g|kg|min|h|s) (?:a|en) (\w+)',s)
        if convert:
            _,source,target=convert.groups()
            for units in ({'mm':1,'cm':10,'m':1000,'km':1000000},{'g':1,'kg':1000},{'s':1,'min':60,'h':3600}):
                if source in units and target in units:
                    return f"{Fraction(convert[1].replace(',','.'))*units[source]/units[target]} {target}"
        dates=re.fullmatch(r'(\d{4}-\d\d-\d\d)\s*([+-])\s*(\d{1,5}) días?',s)
        if dates:
            try:return str(date.fromisoformat(dates[1])+timedelta(days=int(dates[2]+dates[3])))
            except (ValueError,OverflowError):return 'Fecha fuera de rango.'

    def history(self,query,archived):
        q=query.casefold()
        rows=self.store.run("""select c.id,c.title,coalesce(e.proyecto,''),coalesce(e.fijado,0)
         from chats c left join etiquetas e on e.chat=c.id where c.archived=?
         order by 4 desc,3 collate nocase,(select max(id) from turns where chat=c.id) desc""",archived)
        for key,title,project,pin in rows:
            if q and q not in (title+' '+project).casefold() and not self.store.db.execute(
                    'select 1 from turns where chat=? and instr(casefold(body),?) limit 1',(key,q)).fetchone():continue
            yield key,('★ ' if pin else '')+(project+' · ' if project else '')+title
