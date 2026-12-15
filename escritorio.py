"""Funciones de escritorio que usan la misma base de datos que el chat."""
import re,json,shutil,subprocess
from datetime import datetime,date,timedelta
from pathlib import Path
from PySide6.QtCore import QEvent,QThread,Signal,QTimer,QProcess,Qt
from PySide6.QtWidgets import (QInputDialog,QMessageBox,QFileDialog,QMenu,QDialog,QVBoxLayout,
    QTextBrowser,QSystemTrayIcon,QApplication,QLineEdit)
import gestion, conocimiento, recursos, hibrido

class Dictado(QThread):
    result=Signal(str)
    error=Signal(str)
    def __init__(self,folder):
        super().__init__()
        self.folder=folder
        self.proc=None
    def run(self):
        try:
            import vosk
            vosk.SetLogLevel(-1)
            engine=vosk.Model(str(self.folder/'vosk-model-small-es-0.42'))
            rec=vosk.KaldiRecognizer(engine,16000)
            if self.isInterruptionRequested():return
            self.proc=subprocess.Popen(['arecord','-q','-t','raw','-f','S16_LE','-r','16000','-c','1','-d','30'],stdout=subprocess.PIPE)
            parts=[]
            while not self.isInterruptionRequested():
                chunk=self.proc.stdout.read(4096)
                if not chunk:break
                if rec.AcceptWaveform(chunk):
                    parts.append(json.loads(rec.Result())['text'])
                    if getattr(self,'single',False) and any(parts):break
            parts.append(json.loads(rec.FinalResult())['text'])
            text=' '.join(parts).strip()
            if text:self.result.emit(text)
            else:self.error.emit('Sin audio reconocible. Revisa los permisos y el micrófono.')
        except Exception as exc:self.error.emit(str(exc))
        finally:
            if self.proc:
                if self.proc.poll() is None:self.proc.terminate()
                self.proc.wait()

class Research(QThread):
    def __init__(self,key,topic):
        super().__init__()
        self.key=key
        self.topic=topic
        self.body=''
        self.problem=''
    def run(self):
        try:
            pages=hibrido.buscar(self.topic,True,bool(hibrido.FRESH.search(self.topic)),self.isInterruptionRequested)
            self.pages=pages
            self.body=conocimiento.contrast(pages,self.topic)
            if not self.body:self.problem='Sin resultados accesibles. Reanuda para reintentar.'
        except Exception as exc:self.problem=str(exc)[:180]

class Tools:
    def initialize(self,base):
        self.home=base
        self.handsfree=False
        self.voice_name='es'
        self.volume=90
        self.voice_active=False
        self.job=self.dictation=None
        self.speech=QProcess(self)
        self.speech.finished.connect(self.voice_done)
        self.speech.errorOccurred.connect(lambda _:self.voice_problem('No se pudo reproducir la voz.'))
        self.sql("update cola set estado='pendiente' where estado='activa'")
        self.tray=QSystemTrayIcon(self.windowIcon(),self)
        if self.tray.isSystemTrayAvailable():self.tray.show()
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(15000)
        self.last_day=None
        self.idle=QTimer(self)
        self.idle.setSingleShot(True)
        self.idle.timeout.connect(self.lock_session)
        row=self.sql("select val from prefs where key='idle'").fetchone()
        self.minutes=int(row[0]) if row else 15
        QApplication.instance().installEventFilter(self)
        self.reset_idle()

    def eventFilter(self,obj,event):
        if event.type() in (QEvent.KeyPress,QEvent.MouseButtonPress,QEvent.Wheel):
            self.reset_idle()
        return False

    def reset_idle(self):
        if self.minutes and self.store.vault:self.idle.start(60000*self.minutes)
        else:self.idle.stop()

    def set_idle(self):
        minutes,ok=QInputDialog.getInt(self,'Bloqueo','Minutos de inactividad hasta cerrar (0 desactiva)',self.minutes,0,180)
        if ok:
            self.sql("insert or replace into prefs values('idle',?)",str(minutes))
            self.minutes=minutes
            self.reset_idle()

    def lock_session(self):
        if not self.store.vault:return
        self.lab.timer.stop()
        self.lab.interrupt("pausa")
        self.handsfree=False
        self.speech.kill()
        self.timer.stop()
        self.tray.hide()
        if self.worker:self.worker.requestInterruption()
        if self.dictation:self.dictation.requestInterruption()
        for widget in QApplication.topLevelWidgets():widget.hide()
        if self.lab.active or self.worker or self.dictation or self.job:QTimer.singleShot(500,self.lock_session)
        else:QApplication.quit()

    def resources(self):
        import psutil,platform
        ram=psutil.virtual_memory()
        battery=psutil.sensors_battery() if hasattr(psutil,'sensors_battery') else None
        disk=shutil.disk_usage(self.home)
        counts=self.sql("select section,count(*) from notes where section in ('Memoria','Biblioteca','Investigación') group by section").fetchall()
        recent=self.sql("select body from notes where section in ('Memoria','Investigación') and day=? order by id desc limit 6",date.today().isoformat())
        lines=[platform.machine()+f' · {psutil.cpu_count()} hilos de CPU',f'RAM disponible {ram.available/2**30:.1f} GiB de {ram.total/2**30:.1f} GiB',f'Libre en la unidad {disk.free/2**30:.1f} GiB']
        chosen,threads=recursos.choose(self.home)
        lines.append(f'Selección para carga nueva: {chosen.name} · {threads} hilos')
        if battery:lines.append(f'Batería {battery.percent:.0f} %')
        lines.extend(f'{name} · {count}' for name,count in counts)
        lines.append('Incorporaciones de hoy')
        lines.extend(s[:90] for s, in recent)
        QMessageBox.information(self,'Aprendizaje y recursos','\n'.join(lines))

    def learning(self):
        d=QDialog(self)
        d.setWindowTitle('Consolidación local')
        d.resize(710,520)
        panel=QVBoxLayout(d)
        text=QTextBrowser()
        text.setPlainText(conocimiento.report(self.store))
        panel.addWidget(text)
        d.exec()

    def tick(self):
        if self.last_day!=date.today() or datetime.now().timestamp()>=getattr(self,"revisar",0):
            conocimiento.consolidate(self.store)
            self.last_day=date.today()
            self.revisar=datetime.now().timestamp()+900
        for title in gestion.reminders(self.store,datetime.now()):
            if self.tray.isVisible() and self.tray.supportsMessages():
                self.tray.showMessage('Recordatorio',title)
            else:
                self.warn('Recordatorio · '+title)
                QApplication.alert(self)
        if (getattr(self,"lab",None) and self.lab.active) or self.job or self.temp or self.store.core.pref('modo')=='Offline':return
        row=self.sql("select id,tema from cola where estado='pendiente' and fecha<=? order by fecha limit 1",datetime.now().isoformat()).fetchone()
        if not row and self.store.core.pref('guardar_web')=='1':
            allowed=self.store.core.pref('publicos').splitlines()
            for topic,stamp in self.sql('select tema,day from consultas join notes on notes.id=nota'):
                if topic not in allowed or not hibrido.caducada(stamp):continue
                if self.store.core.pref('repaso:'+topic)==date.today().isoformat():continue
                self.store.core.set('repaso:'+topic,date.today().isoformat())
                self.job=Research(None,topic)
                self.job.finished.connect(self.researched)
                self.job.start()
                return
        if row:
            self.sql("update cola set estado='activa' where id=?",row[0])
            self.job=Research(*row)
            self.job.finished.connect(self.researched)
            self.job.start()

    def researched(self):
        job=self.job
        self.job=None
        job.deleteLater()
        if job.key is None:
            if (not job.problem and self.store.core.pref('modo')!='Offline'
                and self.store.core.pref('guardar_web')=='1' and job.topic in self.store.core.pref('publicos').splitlines()
                and self.sql('select 1 from consultas where tema=?',job.topic).fetchone()):
                hibrido.guardar(self.store,job.topic,job.pages)
            return
        row=self.sql('select estado from cola where id=?',job.key).fetchone()
        if row!=('activa',):return
        if job.problem:
            state,stamp=conocimiento.next_run(self.store,job.key,datetime.now())
            self.sql("update cola set estado=?,fecha=?,error=? where id=?",
                     'error' if state=='lista' else state,stamp,job.problem,job.key)
            self.warn(job.problem)
            return
        state,stamp=conocimiento.next_run(self.store,job.key,datetime.now())
        body=job.topic+'\n'+job.body
        with self.store.transaction() as db:
            db.execute("""insert into notes(section,body,day) select 'Investigación',?,?
             where not exists(select 1 from notes where section='Investigación' and body=?)""",(body,date.today().isoformat(),body))
            db.execute("update cola set estado=?,fecha=?,error='' where id=?",(state,stamp,job.key))
        self.warn('Investigación guardada en la biblioteca de fuentes.')

    def queue(self):
        menu=QMenu(self)
        menu.addAction('Programar investigación',self.schedule)
        for key,topic,state,stamp,error in self.sql('select * from cola order by id desc'):
            sub=menu.addMenu(f'{key} · {state} · {topic[:42]} · {stamp[:16]}')
            if error:sub.addAction(error).setEnabled(False)
            for label,status in [('Pausar','pausa'),('Reanudar','pendiente'),('Cancelar y quitar','borrar')]:
                if status=='pendiente' and state not in ('pausa','error'):continue
                if status=='pausa' and state not in ('pendiente','activa'):continue
                sub.addAction(label,lambda checked=False,k=key,s=status:self.set_job(k,s))
        menu.exec(self.cursor().pos())

    def set_job(self,key,status):
        if status=='borrar':self.sql('delete from cola where id=?',key)
        else:self.sql("update cola set estado=?,error='' where id=?",status,key)

    def schedule(self):
        topic,ok=QInputDialog.getText(self,'Investigación','Consulta pública exacta (máximo 300 caracteres)')
        if not ok or not 0<len(topic.strip())<=300:return
        stamp,ok=QInputDialog.getText(self,'Fecha local','AAAA-MM-DD HH:MM',text=datetime.now().strftime('%Y-%m-%d %H:%M'))
        if not ok:return
        try:when=datetime.strptime(stamp,'%Y-%m-%d %H:%M')
        except ValueError:return self.warn('Fecha no válida.')
        days,ok=QInputDialog.getInt(self,'Periodicidad','Repetir cada cuántos días (0 = una sola consulta)',0,0,365)
        if not ok:return
        scope=f'cada {days} días hasta cancelar' if days else 'una sola vez'
        if self.confirm(f'¿Enviar esta consulta a buscadores externos {scope} y guardar los extractos? La autorización persiste al reiniciar.\n'+topic):
            with self.store.transaction() as db:
                key=db.execute("insert into cola(tema,estado,fecha) values(?,'pendiente',?)",(topic,when.isoformat())).lastrowid
                if days:db.execute('insert into agenda_web values(?,?)',(key,days))
            self.tick()

    def command(self,question):
        try:
            cmd=gestion.parse(question)
            if not cmd:
                history=[(r,t) for r,t in self.rows() if r=='user' and not re.match(r'^(recuerda|no olvides|memoriza|guarda|anota)',t,re.I)] if self.chat else []
                memo=self.store.context(self.chat or -1,question)['memory'] if hibrido.es_pregunta_personal(question) else ''
                answer=hibrido.recuerdo(question,history+[('user',question)],memo)
                if not answer:return False
                cmd=('recall',answer)
            detail=' · '.join(str(v) for v in cmd[1:] if v)
            risk=cmd[0] in ('done','move','project') or (cmd[0]=='create' and cmd[-1]) or (
                cmd[0] in ('learn','note','create') and gestion.SENSIBLE.search(question))
            if risk and not self.confirm('¿Aplicar este cambio local?\n'+question+'\n\n'+detail):return True
            response=cmd[1] if cmd[0]=='recall' else gestion.local(self.store,cmd)
            if not self.chat:
                self.chat=self.sql('insert into chats(title) values(?)',question[:60]).lastrowid
                self.heading.setText(question[:42])
            self.add('user',question)
            self.add('assistant',response)
            self.editor.clear()
            self.render()
            self.refresh()
        except ValueError as exc:self.warn(str(exc))
        return True

    def calendar_menu(self):
        menu=QMenu(self)
        for label,days in [('Hoy',1),('Próximos 7 días',7),('Próximos 30 días',30),('Todos',0)]:
            menu.addAction(label,lambda checked=False,d=days:self.plan(d))
        menu.addAction('Importar calendario .ics',lambda:self.calendar_file(True))
        menu.addAction('Exportar calendario .ics',lambda:self.calendar_file(False))
        menu.exec(self.cursor().pos())

    def plan(self,days):
        start=date.today()
        span=[start.isoformat(),(start+timedelta(days=days-1)).isoformat()] if days else []
        dialog=QDialog(self)
        dialog.setWindowTitle('Agenda y tareas')
        dialog.resize(640,450)
        layout=QVBoxLayout(dialog)
        text=QTextBrowser()
        text.setPlainText(gestion.listing(self.store,*span))
        layout.addWidget(text)
        dialog.exec()

    def calendar_file(self,reading):
        picker=QFileDialog.getOpenFileName if reading else QFileDialog.getSaveFileName
        name,_=picker(self,'Calendario','' if reading else 'agenda.ics','Calendario (*.ics)')
        if not name:return
        try:
            if reading:
                if self.confirm('¿Importar fechas y títulos como eventos locales?'):
                    self.warn(f'{gestion.import_calendar(self.store,name)} eventos añadidos.')
            elif self.confirm('¿Exportar títulos y fechas sin cifrar?'):
                gestion.export_calendar(self.store,name)
                self.warn('Calendario guardado.')
        except Exception as exc:self.warn(str(exc))

    def study(self):
        menu=QMenu(self)
        menu.addAction('Crear ficha de estudio',self.card)
        menu.addAction('Examen de repaso',self.exam)
        menu.addAction('Progreso por materia',self.progress)
        menu.addAction('Planificar sesiones',self.sessions)
        menu.exec(self.cursor().pos())

    def sessions(self):
        topic,ok=QInputDialog.getText(self,'Estudios','Asignatura y objetivo')
        if not ok or not topic.strip():return
        count,ok=QInputDialog.getInt(self,'Estudios','Sesiones diarias a las 18:00 desde mañana',5,1,60)
        if ok and self.confirm(f'¿Añadir {count} sesiones a tu agenda?'):
            for i in range(count):
                when=datetime.now().replace(hour=18,minute=0,second=0,microsecond=0)+timedelta(days=i+1)
                gestion.create(self.store,'Agenda',f'{topic} · sesión {i+1}/{count}',when)

    def card(self):
        fields=[]
        for prompt in ('Asignatura','Pregunta','Respuesta esperada'):
            value,ok=QInputDialog.getText(self,'Ficha',prompt)
            if not ok or not value.strip():return
            fields.append(value.strip())
        self.sql('insert into fichas(materia,pregunta,respuesta,vence) values(?,?,?,?)',*fields,date.today().isoformat())

    def exam(self):
        due=list(self.sql('select id,materia,pregunta from fichas where vence<=? order by vence limit 20',date.today().isoformat()))
        if not due:return QMessageBox.information(self,'Repaso','No hay fichas pendientes para hoy.')
        for key,subject,question in due:
            value,ok=QInputDialog.getText(self,subject,question)
            if not ok:break
            hit,answer,day=gestion.grade(self.store,key,value)
            QMessageBox.information(self,'Correcto' if hit else 'Revisar',f'Respuesta esperada: {answer}\nPróximo repaso: {day}')

    def progress(self):
        rows=self.sql('select materia,sum(aciertos),sum(intentos),min(vence) from fichas group by materia')
        QMessageBox.information(self,'Progreso','\n'.join(f'{s} · {a}/{n} aciertos · siguiente {d}' for s,a,n,d in rows) or 'Crea fichas para empezar.')

    def voice_options(self):
        menu=QMenu(self)
        if hasattr(self,'mic'):
            menu.addAction('Finalizar conversación' if self.handsfree else 'Conversar por voz',self.toggle_voice)
        menu.addAction('Volumen de lectura',self.set_volume)
        for label,voice in [('Castellano','es'),('Español latinoamericano','es-419'),('Inglés','en'),('Francés','fr')]:
            action=menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(voice==self.voice_name)
            action.triggered.connect(lambda checked=False,v=voice:setattr(self,'voice_name',v))
        menu.exec(self.cursor().pos())

    def set_volume(self):
        value,ok=QInputDialog.getInt(self,'Volumen','Nivel de lectura',self.volume,0,180)
        if ok:self.volume=value

    def stop_voice(self):
        self.handsfree=False
        self.voice_active=False
        self.online.setEnabled(not self.worker)
        self.status.setText('●  Consulta web' if self.web else '●  Local')
        if self.dictation:self.dictation.requestInterruption()
        if self.speech.state()!=QProcess.NotRunning:self.speech.kill()

    def toggle_voice(self):
        if self.handsfree:return self.stop_voice()
        if self.worker or self.dictation or self.file or self.web or self.editor.toPlainText().strip():
            return self.warn('Para iniciar la conversación, termina el mensaje y desactiva la web.')
        if self.speech.state()!=QProcess.NotRunning:return
        if not self.confirm('¿Autorizar hasta cinco turnos de micrófono en español? Cada frase se enviará al modelo local y la respuesta se leerá en voz alta. Pulsa el micrófono para parar.'):return
        self.handsfree=True
        self.remaining=5
        self.online.setEnabled(False)
        self.capture()

    def listen(self):
        if self.handsfree:return self.stop_voice()
        if self.dictation:
            self.dictation.requestInterruption()
            return
        if self.worker:return
        if self.confirm('¿Usar el micrófono hasta 30 segundos? Pulsa otra vez para terminar. Transcripción local.'):
            self.capture()

    def capture(self):
        self.status.setText('●  Micrófono')
        self.dictation=Dictado(self.home/'modelos')
        self.dictation.single=self.handsfree
        self.dictation.result.connect(self.transcribed)
        self.dictation.error.connect(self.voice_problem)
        self.dictation.finished.connect(self.end_audio)
        self.mic.setIcon(self.send.icon())
        self.dictation.start()

    def transcribed(self,text):
        if self.dictation.single and not self.handsfree:return
        if self.handsfree:
            if text.casefold() in ('parar','terminar','detener','cancelar') or self.file or self.web or self.editor.toPlainText().strip():
                self.stop_voice()
                return
            self.remaining-=1
            self.status.setText('●  Voz local')
            self.editor.setPlainText(text)
            self.submit()
        else:self.editor.insertPlainText(text)

    def voice_problem(self,text):
        self.stop_voice()
        self.warn(text)

    def end_audio(self):
        self.dictation.deleteLater()
        self.dictation=None
        self.mic.setIcon(self.original_mic)
        if not self.handsfree:self.status.setText('●  Consulta web' if self.web else '●  Local')

    def voice_answer(self,worker):
        if not self.handsfree:return
        if worker.isInterruptionRequested() or self.failed or not self.answer:return self.stop_voice()
        self.online.setEnabled(False)
        self.status.setText('●  Voz local')
        self.voice_active=True
        self.read_aloud(self.answer)

    def voice_done(self,code,how):
        if not self.handsfree or not self.voice_active:return
        self.voice_active=False
        if code!=0 or self.remaining<=0:return self.stop_voice()
        QTimer.singleShot(450,self.next_voice)

    def next_voice(self):
        if self.handsfree and not self.dictation and not self.worker:self.capture()

    def read_aloud(self,answer):
        self.speech.start('espeak-ng',['-v',self.voice_name,'-a',str(self.volume),'-s','155','--stdin'])
        self.speech.write(answer.encode())
        self.speech.closeWriteChannel()

    def speak(self):
        if self.handsfree:return self.stop_voice()
        if self.speech.state()!=QProcess.NotRunning:
            self.speech.kill()
            return
        answer=next((x for role,x in reversed(self.rows()) if role=='assistant'),'')
        if answer:self.read_aloud(answer)
