import os, tempfile, unittest
from pathlib import Path
from datetime import datetime, timedelta, date
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
try:
    import cryptography, icalendar
    from noche import Store, Window, QApplication
except ModuleNotFoundError as e:
    if e.name not in ('PySide6','cryptography','icalendar'):raise
    raise unittest.SkipTest('Instala requirements-desktop.txt')
from cryptography.fernet import InvalidToken
import gestion as g, boveda, continuidad
app=QApplication.instance() or QApplication([])

class Local(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'base.sqlite3'
        self.s=Store(self.path)
    def tearDown(self):
        self.s.db.close()
        self.tmp.cleanup()
    def test_calendar(self):
        g.execute(self.s,g.parse('crea una tarea terminar trabajo mañana a las 16:00 prioridad alta cada semana'))
        self.assertIn('terminar trabajo alta',g.listing(self.s))
        g.execute(self.s,g.parse('mueve la tarea 1 mañana a las 17:00'))
        self.assertIn('17:00',g.listing(self.s))
        self.assertEqual(list(g.reminders(self.s,datetime.now()+timedelta(days=2))),['terminar trabajo'])
        self.assertEqual(list(g.reminders(self.s,datetime.now()+timedelta(days=2))),[])
        g.execute(self.s,g.parse('completa tarea 1'))
        self.assertIn('✓',g.listing(self.s))
    def test_ics(self):
        g.execute(self.s,g.parse('crea un evento café mañana a las 12:00'))
        path=self.path.with_suffix('.ics')
        g.export_calendar(self.s,path)
        self.s.run('delete from notes')
        self.assertEqual(g.import_calendar(self.s,path),1)
        self.assertEqual(g.import_calendar(self.s,path),0)
        self.assertIn('café',g.listing(self.s))
    def test_review(self):
        self.s.run("insert into fichas(materia,pregunta,respuesta,vence) values('A','2+2','4','')")
        ok,_,due=g.grade(self.s,1,'4')
        self.assertTrue(ok)
        self.assertEqual(due,date.today()+timedelta(days=2))
        self.assertFalse(g.grade(self.s,1,'0')[0])
    def test_vault(self):
        password='ejemplo local de prueba'
        g.execute(self.s,g.parse('recuerda: contenido secreto'))
        vault=boveda.Vault.migrate(self.path,self.s.db,password)
        backup=self.path.with_suffix('.vault')
        vault.save(backup)
        vault.db.close()
        self.s.db.close()
        self.assertNotIn(b'contenido secreto',self.path.read_bytes())
        with self.assertRaises(InvalidToken):Store(self.path,'otra')
        self.s=Store(self.path,password)
        self.assertIn('contenido secreto',self.s.context(1,'contenido')['memory'])
        self.s.run('delete from notes')
        self.s.db.close()
        self.s=Store(self.path,password)
        self.assertFalse(self.s.context(1,'contenido')['memory'])
        old=Store(backup,password)
        self.assertIn('contenido secreto',old.context(1,'contenido')['memory'])
        old.db.close()
        backup.write_bytes(backup.read_bytes()[:-3])
        with self.assertRaises(InvalidToken):Store(backup,password)
    def test_long(self):
        self.s.run("insert into chats(title) values('uno')")
        for i in range(160):
            self.s.run("insert into turns(chat,role,body) values(1,'user',?)",'proyecto mercurio: kiwi' if i==0 else 'otros datos '*200)
        self.assertIn('kiwi',continuidad.recall(self.s.context(1,'mercurio'),Path(self.tmp.name)))
        self.s.run('delete from chats')
        self.assertFalse(self.s.context(1,'mercurio')['candidates'])
    def test_actions(self):
        w=Window(':memory:')
        w.confirm=lambda _:True
        w.prefill('crea una tarea leer mañana a las 16:00')
        w.submit()
        self.assertIn('leer',g.listing(w.store))
        w.prefill('corrige: mi color preferido es verde')
        w.submit()
        w.new()
        self.assertIn('verde',w.store.context(1,'color')['memory'])
        w.close()
    def test_pagination(self):
        w=Window(':memory:')
        w.chat=w.sql("insert into chats(title) values('ejemplo')").lastrowid
        for n in range(110):w.add('user',str(n))
        self.assertEqual(len(w.rows()),40)
        w.more()
        self.assertEqual(len(w.rows()),80)
        w.close()
