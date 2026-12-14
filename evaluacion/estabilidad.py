"""Escenario sintético de 5000 turnos. Solo usa una base temporal."""
import sys,time,tempfile,resource,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from noche import Store
import boveda

def measure():
    start=time.monotonic()
    with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
        path=Path(tmp)/'prueba.sqlite3'
        s=Store(path)
        key=s.run("insert into chats(title) values('prueba')").lastrowid
        with s.transaction() as db:
            db.executemany("insert into turns(chat,role,body) values(1,?,?)",
                [('assistant' if i%2 else 'user',f'Nota {i} '+('Objetivo: estación Amatista, referencia AQ319' if i==3 else 'Lectura de notas sobre filosofía. '*18)) for i in range(5000)])
        load=time.monotonic()-start
        ts=time.monotonic()
        result=s.context(key,'¿Qué referencia tiene Amatista?')
        lookup=time.monotonic()-ts
        assert 'AQ319' in str(result['candidates'])
        blocks=s.run('select count(*) from bloques').fetchone()[0]
        assert blocks>100
        ts=time.monotonic()
        vault=boveda.Vault.migrate(path,s.db,'prueba de laboratorio')
        s.db.close()
        vault.db.close()
        s=Store(path,'prueba de laboratorio')
        encrypted=time.monotonic()-ts
        size=path.stat().st_size
        assert s.run('select count(*) from turns').fetchone()[0]==5000
        ts=time.monotonic()
        assert 'AQ319' in str(s.context(key,'referencia Amatista')['candidates'])
        repeat=time.monotonic()-ts
        s.run('delete from chats')
        s.db.close()
        s=Store(path,'prueba de laboratorio')
        for table in ('turns','pendientes','bloques','chats'):
            assert s.run('select count(*) from '+table).fetchone()==(0,),table
        assert not list(s.run("select rowid from busqueda where busqueda match 'Amatista'"))
        s.db.close()
        return dict(turnos=5000,bloques=blocks,escritura_s=round(load,3),primera_consulta_s=round(lookup,3),
            reapertura_cifrada_s=round(encrypted,3),consulta_repetida_s=round(repeat,4),bytes_cifrados=size,
            rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,registros_tras_borrado=0)
if __name__=='__main__':print(json.dumps(measure(),indent=2))
