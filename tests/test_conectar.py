import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
from concurrent.futures import Future
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from conectar import Agente,sello,ejecutable,QApplication,identidad

app=QApplication.instance() or QApplication([])

class Sesion(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        self.exe=self.folder/ejecutable()
        self.exe.parent.mkdir(parents=True,exist_ok=True)
        self.exe.write_bytes(b'prueba')
        (self.folder/'qwen.gguf').write_bytes(b'GGUF')
    def test_sello(self):
        firma=sello(self.folder)
        (self.folder/'espacio.sqlite3').write_bytes(b'cambio')
        self.assertEqual(firma,sello(self.folder))
        self.exe.write_bytes(b'otra version')
        self.assertNotEqual(firma,sello(self.folder))
    @patch('conectar.QStorageInfo')
    @patch('conectar.QProcess')
    def test_permisos(self,process,storage):
        agente=Agente()
        self.addCleanup(agente.close)
        proc=process.startDetached
        proc.return_value=(True,1)
        volume=storage.return_value
        volume.device.return_value=b'prueba'
        volume.fileSystemType.return_value=b'prueba'
        agente.tick()
        proc.assert_not_called()
        agente.registro=(self.folder,identidad(volume))
        agente.presente=True
        agente.firma=sello(self.folder)
        def reconectar():
            volume.isReady.return_value=False
            agente.tick()
            volume.isReady.return_value=True
            agente.tick()
            if agente.trabajo is not None:
                agente.trabajo.result(timeout=5)
            agente.tick()
        reconectar()
        agente.tick()
        proc.assert_called_once_with(str(self.exe),[],str(self.folder))
        self.exe.write_bytes(b'cambio')
        reconectar()
        self.assertIsNone(agente.registro)
        self.assertEqual(proc.call_count,1)
        agente.revocar()
        agente.tick()
        self.assertEqual(proc.call_count,1)
