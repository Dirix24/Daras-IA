"""Diagnóstico reproducible del ejecutable. No abre la base personal ni usa red."""
from pathlib import Path
import tempfile,sys,json
def check(module,base):
    import documentos,aula,continuidad,vosk
    from PIL import Image,ImageDraw,ImageFont
    from PySide6.QtCore import QEventLoop,QTimer
    from PySide6.QtWidgets import QApplication
    app=QApplication.instance() or QApplication([])
    passed=[]
    def verify(name,result):
        if not result:raise RuntimeError('Fallo en '+name)
        passed.append(name)
        print(name,flush=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        folder=Path(tmp)
        win=module.Window(folder/'prueba.db')
        win.show()
        app.processEvents()
        verify('Qt',win.isVisible())
        tutor=aula.Tutor(win)
        tutor.show()
        tutor.advance()
        tutor.entry.setText(tutor.item.answer)
        tutor.advance()
        verify('Aula',tutor.right==1)
        tutor.close()
        for ext in ('docx','pdf','xlsx','pptx','md'):
            target=folder/('control.'+ext)
            documentos.export(target,'Control de lectura\nEstudio')
            if ext in ('pdf','docx','md'):
                verify(ext,'Control' in module.read_file(target))
            elif ext=='xlsx':
                import openpyxl
                verify(ext,openpyxl.load_workbook(target).active['A1'].value=='Control de lectura')
            else:
                from pptx import Presentation
                verify(ext,len(Presentation(target).slides)==1)
        image=Image.new('RGB',(800,165),'white')
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',50)
        ImageDraw.Draw(image).text((40,34),'Control de lectura',font=font,fill='black')
        verify('OCR',documentos.ocr(image,base/'modelos'/'ocr')=='Control de lectura')
        vosk.SetLogLevel(-1)
        voice=vosk.Model(str(base/'modelos'/'vosk-model-small-es-0.42'))
        verify('Vosk',voice is not None)
        del voice
        win.sql("insert into notes(section,body) values('Biblioteca','La etiqueta del proyecto Lirio es LUNA.')")
        win.prefill('¿Qué etiqueta tiene el proyecto Lirio? Responde únicamente con su etiqueta.')
        win.submit()
        loop=QEventLoop()
        win.worker.finished.connect(loop.quit)
        QTimer.singleShot(150000,loop.quit)
        loop.exec()
        verify('Inferencia con biblioteca',not win.worker and not win.failed and 'LUNA' in win.answer.upper())
        verify('E5',continuidad.encoder.cache_info().currsize==1)
        choice='Contesta únicamente A o B.\n¿Cuál es un color?\nA) azul\nB) lunes'
        output=''.join(module.generate(dict(messages=[('user',choice)],orden=choice)))
        verify('Formato restringido',output in ('A','B'))
        win.new()
        win.modo('Offline')
        win.confirm=lambda _:True
        for prompt in ['Recuerda que estoy estudiando astronomía','¿Qué estoy estudiando?',
                       'Crea un proyecto llamado Observatorio','Avísame mañana a las 17 para observar','¿Qué tengo mañana?']:
            win.prefill(prompt)
            win.send.click()
            app.processEvents()
        verify('Memoria natural','astronomía' in win.rows()[3][1])
        verify('Agenda y proyectos','17:00' in win.rows()[-1][1] and win.sql("select count(*) from notes where section='Proyectos'").fetchone()==(1,))
        win.confirm=lambda _:False
        win.prefill('Organiza mi semana')
        win.send.click()
        verify('Plan semanal','astronomía' in win.rows()[-1][1])
        panel=module.laboratorio.Panel(win)
        panel.show()
        win.lab.delay=float('inf')
        panel.goal.setText('32 × 15')
        panel.start.click()
        panel.change('pausa')
        verify('Cola Qt',win.sql('select estado from ensayos').fetchone()==('pausa',))
        panel.close()
        win.toggle_archive()
        verify('Archivo',len(win.store.history('',True))==1)
        win.sql('delete from chats where archived=1')
        win.revocar_red()
        verify('Sin red',win.mode=='Offline' and not win.store.core.pref('publicos'))
        win.close()
        db=module.Store(folder/'prueba.db')
        verify('Continuidad',db.run('select count(*) from turns').fetchone()==(2,))
        db.db.close()
    print(json.dumps(passed),flush=True)
    return 0
