"""Auto Connect en sesión voluntaria. No instala servicios ni modifica el arranque."""
from pathlib import Path
import hashlib,json,sys,stat
from concurrent.futures import ThreadPoolExecutor
from PySide6.QtCore import QStorageInfo,QProcess,QTimer
from PySide6.QtWidgets import QApplication,QWidget,QLabel,QPushButton,QVBoxLayout,QFileDialog,QMessageBox

def ejecutable():
    if sys.platform=='win32':return Path('Daras.exe')
    if sys.platform=='darwin':return Path('Daras.app/Contents/MacOS/Daras')
    return Path('Daras')

def sello(folder):
    folder=folder.resolve(strict=True)
    exe=folder/ejecutable()
    if not exe.is_file() or exe.is_symlink() or not (folder/'qwen.gguf').is_file():
        raise ValueError('Selecciona la carpeta portable completa.')
    digest=hashlib.sha256()
    for path in sorted(folder.rglob('*')):
        name=path.relative_to(folder).as_posix()
        if path.is_symlink():
            if not path.resolve(strict=True).is_relative_to(folder):
                raise ValueError('Enlace externo no permitido.')
            info=['enlace',name,str(path.readlink())]
        elif path.is_dir():continue
        elif not stat.S_ISREG(path.stat().st_mode):raise ValueError('Archivo especial no permitido.')
        elif name in ('espacio.sqlite3','espacio.sqlite3-journal','espacio.sqlite3-wal','espacio.sqlite3-shm','daras.lock'):
            continue
        else:
            with path.open('rb') as stream:
                info=['archivo',name,hashlib.file_digest(stream,'sha256').hexdigest()]
        digest.update(json.dumps(info,ensure_ascii=True).encode()+b'\n')
    return digest.hexdigest()

def identidad(volume):
    return (volume.rootPath(),bytes(volume.device()),bytes(volume.fileSystemType()),volume.name())

class Agente(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Auto Connect')
        self.setMinimumWidth(440)
        layout=QVBoxLayout(self)
        self.estado=QLabel('Sin autorización. Cerrar la ventana revoca el permiso.')
        self.estado.setWordWrap(True)
        layout.addWidget(self.estado)
        for label,slot in [('Autorizar unidad para esta sesión',self.autorizar),('Revocar',self.revocar)]:
            button=QPushButton(label)
            button.clicked.connect(slot)
            layout.addWidget(button)
        self.pool=ThreadPoolExecutor(max_workers=1)
        self.registro=self.trabajo=None
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(2000)
    def revocar(self):
        self.registro=self.trabajo=None
        self.estado.setText('Permiso revocado. No se abrirá la aplicación.')
    def closeEvent(self,event):
        self.revocar()
        self.timer.stop()
        self.pool.shutdown(wait=False,cancel_futures=True)
        event.accept()
    def autorizar(self):
        self.revocar()
        selected=QFileDialog.getExistingDirectory(self,'Carpeta Daras de la unidad')
        if not selected:return
        folder=Path(selected).resolve()
        volume=QStorageInfo(str(folder))
        if not volume.isReady() or volume.isRoot() or volume.isReadOnly():
            self.estado.setText('Selecciona una unidad independiente con escritura.')
            return
        if QMessageBox.question(self,'Confirmar unidad',f'¿Confías en esta copia y autorizas su apertura al reconectar la misma unidad mientras esta ventana esté abierta?\n{folder}',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        self.registro=(folder,identidad(volume))
        self.presente=True
        self.firma=None
        self.verificar()
    def verificar(self):
        self.estado.setText('Verificando la aplicación y sus modelos…')
        self.trabajo=self.pool.submit(sello,self.registro[0])
    def tick(self):
        if not self.registro:return
        folder,device=self.registro
        volume=QStorageInfo(str(folder))
        if not folder.is_dir() or not volume.isReady() or identidad(volume)!=device:
            if self.firma is None:return self.revocar()
            self.presente=False
            self.trabajo=None
            self.estado.setText('Esperando la misma unidad y ruta de montaje.')
            return
        if not self.presente:
            self.presente=True
            self.verificar()
        if not self.trabajo or not self.trabajo.done():return
        job,self.trabajo=self.trabajo,None
        try:
            actual=job.result()
            if self.firma is None:
                self.firma=actual
                self.estado.setText('Autorizada. Se abrirá en la siguiente reconexión. Mantén esta ventana abierta.')
            elif self.firma!=actual:raise ValueError('La distribución ha cambiado.')
            else:
                ok,_=QProcess.startDetached(str(folder/ejecutable()),[],str(folder))
                if not ok:raise OSError('El sistema ha impedido el inicio.')
                self.estado.setText('Inicio solicitado. Cierra Daras antes de extraer la unidad.')
        except (OSError,ValueError,RuntimeError) as error:
            self.revocar()
            self.estado.setText('Permiso revocado. '+str(error))

if __name__=='__main__':
    app=QApplication(sys.argv)
    window=Agente()
    window.show()
    sys.exit(app.exec())
