import os,tempfile,unittest,sqlite3
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from noche import Store,Window,QApplication,read_file
from nucleo import Core
from personal import inspect_python
from documentos import export
import boveda
from zipfile import ZipFile

app=QApplication.instance() or QApplication([])
class Nuevo(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.s=Store(self.root/'notas.db')
    def tearDown(self):
        self.s.db.close()
        self.tmp.cleanup()
    def test_exact(self):
        for q,a in [('media de 1 4 7','4'),('mediana: 1 2 3 6','5/2'),('1,5 km en m','1500 m'),('2028-02-28 + 1 día','2028-02-29')]:
            self.assertEqual(Core.calculate(q),a)
        self.assertIsNone(Core.calculate('12 m en kg'))
    def test_no_exec(self):
        file=self.root/'marcador'
        output=inspect_python(f"import os\nopen({str(file)!r},'w')")
        self.assertIn('os',output)
        self.assertFalse(file.exists())
        self.assertIn('Error',inspect_python('def :'))
    def test_disk(self):
        db=self.s
        db.run("insert into chats(title) values('uno')")
        vault=boveda.Vault.migrate(db.path,db.db,'prueba de escritura')
        db.db.close()
        vault.db.close()
        self.s=db=Store(db.path,'prueba de escritura')
        with patch('boveda.os.replace',side_effect=OSError(28,'sin espacio')):
            with self.assertRaises(OSError):db.run("insert into chats(title) values('dos')")
        self.assertEqual(len(db.history()),1)
        self.assertEqual(len(list(self.root.iterdir())),1)
        db.run("insert into turns(chat,role,body) values(1,'user','hola')")
        db.run('delete from chats')
        self.assertEqual(db.run('select count(*) from turns').fetchone()[0],0)
    def test_cross(self):
        s=self.s
        for title in ['A','B']:s.run('insert into chats(title) values(?)',title)
        s.run("insert into turns(chat,role,body) values(1,'user','Viaje a Aragón con maleta naranja')")
        self.assertFalse(s.context(2,'Aragón')['candidates'])
        s.run('insert into etiquetas(chat,compartir) values(1,1)')
        self.assertIn('naranja',str(s.context(2,'Aragón')['candidates']))
        s.run('update etiquetas set compartir=0')
        self.assertFalse(s.context(2,'Aragón')['candidates'])
        self.assertEqual(len(s.history('ARAGÓN')),1)
        s.run('delete from chats')
        self.assertEqual(s.run('select count(*) from etiquetas').fetchone()[0],0)
    def test_memory_permissions(self):
        s=self.s
        s.run("insert into notes(section,body) values('Memoria','Luna')")
        self.assertIn('Luna',s.context(1,'hola')['memory'])
        s.run('update permisos set usar=0')
        self.assertFalse(s.context(1,'hola')['memory'])
        s.run('update permisos set usar=1')
        s.core.set('memory',0)
        self.assertFalse(s.context(1,'hola')['memory'])
        s.run('delete from notes')
        self.assertFalse(list(s.run('select * from permisos')))
    def test_pin(self):
        w=Window(':memory:')
        w.chat=w.sql("insert into chats(title) values('A')").lastrowid
        w.sql("insert into chats(title) values('B')")
        w.tags('pin')
        self.assertIn('★',w.store.history()[0][1])
        w.toggle_pref('history')
        self.assertTrue(w.temp)
        w.close()
    def test_office(self):
        from pptx import Presentation
        from openpyxl import load_workbook
        body='Laboratorio\nAgua y luz'
        for ext in ['.pdf','.docx','.pptx','.xlsx','.md','.txt']:
            path=self.root/('ensayo'+ext)
            export(path,body)
            if ext=='.pptx':
                self.assertEqual(len(Presentation(path).slides),1)
            elif ext=='.xlsx':
                self.assertEqual(load_workbook(path).active['A1'].value,'Laboratorio')
            else:self.assertIn('Laboratorio',read_file(path))
        path=self.root/'formula.xlsx'
        export(path,'=1+2')
        self.assertEqual(load_workbook(path).active['A1'].data_type,'s')
    def test_epub(self):
        path=self.root/'book.epub'
        with ZipFile(path,'w') as z:z.writestr('Text/cap1.xhtml','<p>Lectura</p><script>NO_EJECUTAR</script>')
        self.assertIn('Lectura',read_file(path))
        self.assertNotIn('NO_EJECUTAR',read_file(path))
    def test_encrypted_schema(self):
        path=self.root/'legacy'
        with sqlite3.connect(path) as old:
            old.executescript("create table chats(id integer primary key,title text,archived integer default 0); insert into chats(title) values('ahora');")
        old.close()
        current=Store(path)
        self.assertEqual(current.history(),[(1,'ahora')])
        current.db.close()
