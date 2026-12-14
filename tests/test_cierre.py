from pathlib import Path
import tempfile,unittest
from unittest.mock import Mock
from cryptography.fernet import InvalidToken
import boveda,recursos,instrucciones,conocimiento
from noche import Store

class Cierre(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.dest=self.root/'nueva.sqlite3'
        self.src=self.root/'anterior.sqlite3'
        self.password='prueba migración'
    def datos(self):
        s=Store(self.src)
        s.run("insert into chats(title) values('prueba')")
        s.run("insert into turns(chat,role,body) values(1,'user','Historia')")
        s.run("insert into notes(section,body) values('Memoria','Mi idioma es español')")
        s.core.set('history','0')
        return s
    def verificar(self,password=None):
        original=self.src.read_bytes()
        boveda.importar(self.src,self.dest,password)
        self.assertEqual(self.src.read_bytes(),original)
        t=Store(self.dest,password)
        self.addCleanup(t.db.close)
        self.assertEqual(t.core.pref('history'),'0')
        self.assertEqual(t.context(1,'Historia')['messages'],[('user','Historia')])
        self.assertIn('español',t.context(1,'idioma')['memory'])
        with self.assertRaises(FileExistsError):boveda.importar(self.src,self.dest,password)
    def test_importar(self):
        self.datos().db.close()
        self.verificar()
    def test_cifrada(self):
        s=self.datos()
        v=boveda.Vault.migrate(self.src,s.db,self.password)
        s.db.close()
        v.db.close()
        with self.assertRaises(InvalidToken):boveda.importar(self.src,self.dest,'incorrecta')
        self.assertFalse(self.dest.exists())
        self.verificar(self.password)
        self.assertNotIn(b'Historia',self.dest.read_bytes())
    def test_formato(self):
        self.assertEqual(instrucciones.opciones('Pregunta. Responde solo A o B.\nA) uno\nB) dos'),'AB')
        self.assertEqual(instrucciones.opciones('A. rojo\nB. azul\nC. verde\nContesta únicamente A, B o C.'),'ABC')
        for q in ['A) sí\nB) no','Responde solo A o B.\nA) uno','No responde solo A o B.\nA) a\nB) b']:
            self.assertFalse(instrucciones.opciones(q))
    def test_adaptador(self):
        (self.root/'qwen.gguf').write_bytes(b'GGUF')
        path=self.root/'modelos/lora/test.gguf'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'GGUFtest')
        cfg=recursos.autorizar(self.root,path)
        loader=Mock()
        recursos.cargar(self.root,cfg,loader)
        self.assertEqual(loader.call_args.kwargs['lora_path'],str(path))
        path.write_bytes(b'GGUFotra')
        with self.assertRaises(ValueError):recursos.cargar(self.root,cfg,loader)
    def test_actualizar(self):
        s=self.datos()
        self.addCleanup(s.db.close)
        conocimiento.consolidate(s)
        s.run("insert into notes(section,body) values('Memoria','Mi idioma es francés')")
        self.assertTrue(conocimiento.consolidate(s))
        self.assertFalse(conocimiento.consolidate(s))
        self.assertEqual(s.run('select incorporaciones,conflictos from diario').fetchone(),(2,1))
    def test_fuentes(self):
        data=[dict(url=f'https://{i}.example.org',extract=f'El recorrido medido es de {i} km en total.') for i in (3,5)]
        self.assertIn('Valores distintos en km',conocimiento.contrast(data,'recorrido'))
    def test_vision(self):
        from PIL import Image
        from io import BytesIO
        import vision,base64
        source=self.root/'foto.png'
        Image.new('RGB',(1800,900),'navy').save(source)
        url=vision.preparar(source)
        self.assertTrue(url.startswith('data:image/png;base64,'))
        with Image.open(BytesIO(base64.b64decode(url.split(',')[1]))) as image:
            self.assertEqual(image.size,(1280,640))
        self.assertIsNone(vision.modelos(self.root))
    def test_bateria(self):
        base=self.root/'qwen.gguf'
        base.write_bytes(b'GGUFprueba')
        small=self.root/'modelos/chatml/ligero.gguf'
        small.parent.mkdir(parents=True)
        small.write_bytes(b'GGUF1')
        self.assertEqual(recursos.choose(self.root,5*2**30,True),(small,1))
        self.assertEqual(recursos.choose(self.root,5*2**30,False)[0],base)
