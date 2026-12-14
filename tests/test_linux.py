import os,random,unittest,tempfile
from pathlib import Path
from datetime import date,datetime,timedelta
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
try:
    from noche import Store,Window,QApplication
    import aula,conocimiento as k,recursos
except ModuleNotFoundError as e:
    if e.name not in ('PySide6','psutil'):raise
    raise unittest.SkipTest('Instala los módulos de escritorio')
app=QApplication.instance() or QApplication([])

class Adaptive(unittest.TestCase):
    def setUp(self):self.s=Store(':memory:')
    def tearDown(self):self.s.db.close()
    def test_examples(self):
        for topic in aula.TEMAS:
            for level in range(1,5):
                for seed in range(20):
                    item=aula.exercise(topic,level,random.Random(seed))
                    self.assertTrue(item.check(item.answer))
                    self.assertFalse(item.check('X respuesta imposible'))
                    self.assertTrue(item.reason)
    def test_equivalent(self):
        q=aula.Exercise('','1/2','')
        for s in ('0,5','1/2','0.5','2/4'):self.assertTrue(q.check(s))
        for s in ('1/0','nan','1e99','+','2'):self.assertFalse(q.check(s))
    def test_adapt(self):
        for i in range(2):aula.record(self.s,'Cálculo',1,True)
        self.assertEqual(aula.profile(self.s,'Cálculo')[0],2)
        aula.record(self.s,'Cálculo',2,False)
        self.assertEqual(aula.profile(self.s,'Cálculo')[0],1)
        for i in range(8):
            aula.record(self.s,'Español',4,True)
            aula.record(self.s,'Fracciones',1,False)
        plan=aula.plan(self.s,['Español','Fracciones'],14)
        self.assertGreater(plan.count('Fracciones'),plan.count('Español'))
    def test_dialog(self):
        w=Window(':memory:')
        d=aula.Tutor(w)
        d.show()
        d.count.setValue(3)
        d.subject.setCurrentIndex(1)
        d.advance()
        for i in range(3):
            d.entry.setText(d.item.answer)
            d.advance()
            self.assertFalse(d.waiting)
            d.advance()
        self.assertEqual(d.right,3)
        self.assertFalse(d.running)
        self.assertEqual(d.level,2)
        d.close()
        self.assertFalse(d.isVisible())
        w.close()
    def test_learn(self):
        for v in ['Mi color es azul','Mi color es verde','Mi color es verde']:
            self.s.run("insert into notes(section,body) values('Memoria',?)",v)
        self.assertTrue(k.consolidate(self.s))
        self.assertFalse(k.consolidate(self.s))
        self.assertEqual(self.s.run('select incorporaciones,repetidas,conflictos from diario').fetchone(),(3,1,1))
        self.assertEqual(self.s.context(1,'mi color')['memory'],'Mi color es verde')
        self.assertTrue(k.consolidate(self.s,date.today()+timedelta(days=1)))
        self.s.run('delete from notes')
        self.assertEqual(self.s.run('select count(*) from indice').fetchone()[0],0)
        self.assertNotIn('azul',k.report(self.s))
    def test_research(self):
        pages=[dict(title='A',url='https://a.org',extract='La superficie tiene 135 kilómetros de longitud.'),
               dict(title='B',url='https://b.org',extract='La longitud es de 150 kilómetros según el autor.'),
               dict(title='X',url='file:///tmp/x',extract='Texto local que debe rechazarse por la URL.')]
        output=k.contrast(pages+pages,'longitud')
        for s in ('2 dominios','135','150','kilómetros'):self.assertIn(s,output)
        self.assertNotIn('Texto local',output)
        self.assertEqual(output.count('https://'),2)
    def test_recurrence(self):
        now=datetime(2026,1,1,8,0)
        self.s.run("insert into cola(tema,estado,fecha) values('a','activa','2026')")
        self.s.run("insert into agenda_web values(1,7)")
        self.assertEqual(k.next_run(self.s,1,now),('pendiente','2026-01-08T08:00'))
        self.s.run('delete from cola')
        self.assertFalse(list(self.s.run('select * from agenda_web')))
    def test_profiles(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            base=root/'qwen.gguf'
            base.write_bytes(b'GGUF')
            folder=root/'modelos/chatml'
            folder.mkdir(parents=True)
            larger=folder/'big.gguf'
            larger.write_bytes(b'GGUF000000')
            self.assertEqual(recursos.choose(root,1,False)[0],base)
            self.assertEqual(recursos.choose(root,5*2**30,False)[0],larger)
            self.assertEqual(recursos.choose(root,5*2**30,True),(base,1))
    def test_numeric(self):
        self.assertEqual(aula.simple_math('¿Cuánto es 0,25 por 2?'),'1/2')
        self.assertEqual(aula.simple_math('¿Cuál es menor, -3 o 4?'),'-3')
        self.assertEqual(aula.simple_math('1/0'),'No se puede dividir entre cero.')
        self.assertIsNone(aula.simple_math('Escribe 2 + 3 en Python'))
        self.assertIsNone(aula.simple_math('2026-03-10'))
