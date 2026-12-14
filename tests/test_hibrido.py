import os,unittest,tempfile
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from datetime import date
from pathlib import Path
from unittest.mock import patch
import gestion,hibrido
from noche import QApplication,Window,Worker

app=QApplication.instance() or QApplication([])
def page(title='Dinámica',host='es.wikipedia.org',**kwargs):
    return dict(title=title,url='https://'+host+'/article',extract='La dinámica es una rama de la física que estudia el movimiento y las fuerzas.',**kwargs)

class Chat(unittest.TestCase):
    def setUp(self):
        self.w=Window(':memory:')
        self.w.confirm=lambda _:True
        self.addCleanup(self.w.close)

    def test_natural(self):
        for text in ['Recuerda que estoy estudiando mecánica','¿Qué estoy estudiando?','Crea un proyecto llamado Taller','Avísame mañana a las 16 para repasar','Apunta en mi agenda el examen mañana a las 12','¿Qué tengo mañana?']:
            self.w.prefill(text)
            self.w.submit()
            self.assertIsNone(self.w.worker)
        self.assertIn('mecánica',self.w.rows()[3][1])
        self.assertIn('16:00',self.w.rows()[-1][1])
        self.assertIn('12:00',self.w.rows()[-1][1])
        self.assertEqual(gestion.execute(self.w.store,('projects',)),'• Taller')
        self.w.confirm=lambda _:False
        self.assertTrue(self.w.command('Recuerda que mi nombre es Azul'))
        self.assertNotIn('Azul',self.w.store.context(1,'nombre')['memory'])

    def test_privacidad(self):
        self.assertEqual(hibrido.autorizada('Explícame la dinámica del cuerpo','dinámica'),'dinámica')
        for q in ['Mi dinámica familiar','dinámica a@b.com','dinámica de mi paciente','dinámica 912345678']:
            self.assertFalse(hibrido.autorizada(q,'dinámica'))
        self.w.store.core.set('publicos','dinámica')
        self.w.sql("insert into cola(tema,estado,fecha) values('prueba','pendiente','2020')")
        self.w.revocar_red()
        self.w.tick()
        self.assertIsNone(self.w.job)
        self.assertFalse(self.w.store.core.pref('publicos'))
        self.assertEqual(self.w.mode,'Offline')

    def test_incertidumbre(self):
        for q,intent in [('Hola','local'),('¿Qué es una célula?','consulta'),('¿Qué afirma el teorema de Quelvia?','verificar'),('Precio de hoy','actual'),('Explica las ocho leyes de la óptica','verificar')]:
            self.assertEqual(hibrido.intencion(q),intent)
        self.assertEqual(hibrido.tema('Explícame las cinco leyes de Newton'),'leyes de Newton')
        pages=[page(),page('Dinámica','example.net'),page('Dinámica','wikidata.org')]
        self.assertEqual(len(hibrido.seleccionar(pages,'dinámica')),1)
        self.assertFalse(hibrido.seleccionar(pages,'dinámica',True))
        self.assertTrue(hibrido.seleccionar([page(published=date.today().isoformat())],'dinámica',True))
        self.assertFalse(hibrido.seleccionar([page('Pena capital en Portugal')],'capital de Portugal'))

    def test_cache(self):
        s=self.w.store
        hibrido.guardar(s,'dinámica',[page()])
        hibrido.guardar(s,'dinámica',[page('Dinámica clásica')])
        self.assertEqual(s.run("select count(*) from notes").fetchone()[0],1)
        self.assertEqual(hibrido.recuperar(s,'Define dinámica')[2][0]['title'],'Dinámica clásica')
        s.run('delete from notes')
        self.assertFalse(hibrido.recuperar(s,'dinámica')[2])

    def test_hibrido(self):
        q='Explícame la dinámica'
        def run(web='',**kwargs):
            result=[]
            w=Worker(dict(messages=[('user',q)],**kwargs),web)
            w.piece.connect(result.append)
            w.run()
            return ''.join(result)
        with patch('hibrido.buscar',return_value=[page()]) as search,patch('noche.generate',return_value=['Texto sintetizado']) as llm:
            answer=run('dinámica')
            self.assertIn('Texto sintetizado',answer)
            self.assertIn('https://es.wikipedia.org/',answer)
            self.assertIn('fuerzas',llm.call_args.args[0]['evidence'])
            search.reset_mock()
            self.assertIn('sin consulta externa',run(cache=('dinámica','2020-01-01',[page()])))
            q='¿Qué ha pasado hoy?'
            self.assertIn('No he podido',run())
            search.assert_not_called()

    def test_extractos(self):
        intro='Los procesos celulares necesitan energía. '
        self.assertEqual(hibrido.recortar(intro+'Sigue una frase extensa '*50),intro.strip())
        item=dict(source='Wikipedia',pageid=1,extract=intro)
        with patch('companiona.request_json',return_value={'parse':{'sections':[{'line':'Historia'},{'line':'Biología'}]}}):
            hibrido.ampliar([item])
        self.assertEqual(item['extract'],intro)
        self.assertTrue(hibrido.dudosa('No tengo información fiable.'))
