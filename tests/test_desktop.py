import os
import unittest
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
try:
    from noche import QApplication,Window,SECTIONS,read_file,Path
    from PySide6.QtCore import QTimer
except ModuleNotFoundError as e:
    if e.name!='PySide6': raise
    raise unittest.SkipTest('Instala PySide6-Essentials para las pruebas de escritorio')

app=QApplication.instance() or QApplication([])
class Desktop(unittest.TestCase):
    def setUp(self):
        self.w=Window(':memory:')
        self.w.show()
        app.processEvents()
    def tearDown(self):
        self.w.close()
    def test_chat_archive_delete(self):
        w=self.w
        w.chat=w.sql("insert into chats(title) values('Prueba')").lastrowid
        w.add('user','capital de Italia')
        w.add('assistant','Roma')
        w.refresh()
        self.assertEqual(len(w.store.history('Roma')),1)
        w.toggle_archive()
        self.assertFalse(w.store.history())
        w.archives()
        w.open_chat(w.history.item(0))
        self.assertIn('Roma',w.transcript.toPlainText())
        w.confirm=lambda _:True
        w.remove()
        self.assertEqual(w.sql('select count(*) from turns').fetchone()[0],0)
    def test_private(self):
        w=self.w
        w.new(True)
        w.add('user','privado')
        w.new()
        self.assertFalse(w.temp_rows)
        self.assertFalse(w.store.history())
    def test_memory(self):
        w=self.w
        w.sql("insert into notes(section,body) values('Memoria','Prefiero ejemplos')")
        self.assertIn('ejemplos',w.store.context(1,'hola')['memory'])
    def test_web_denied(self):
        w=self.w
        w.network(True)
        w.confirm=lambda _:False
        w.prefill('consulta')
        w.submit()
        self.assertIsNone(w.worker)
        self.assertFalse(w.store.history())
    def test_sections(self):
        for name in SECTIONS:
            QTimer.singleShot(30,lambda:app.activeModalWidget().reject())
            self.w.section(name)
    def test_theme(self):
        self.w.switch()
        self.assertTrue(self.w.light)
    def test_attachment(self):
        self.assertIn('MIT',read_file(Path(__file__).resolve().parents[1]/'LICENSE'))
