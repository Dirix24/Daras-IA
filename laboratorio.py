"""Coordinación Qt. SQLite se utiliza exclusivamente desde el hilo de la ventana."""
from PySide6.QtCore import QThread,QTimer,QObject,Signal,Qt
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QComboBox,
    QPushButton,QListWidget,QListWidgetItem,QPlainTextEdit,QCheckBox)
import time,psutil
from datetime import date
import agentes,hibrido,gestion

class Ensayo(QThread):
    def __init__(self,row,root,generate,web):
        super().__init__()
        self.key,self.q,self.role=row
        self.root,self.generate,self.web=root,generate,web
        self.events=[]
        self.outcome=('','',False,'')
        self.request=''
        self.peak=0
        self.elapsed=0
    def run(self):
        start=time.monotonic()
        try:
            def receive(event):
                self.events.append(event)
                self.peak=max(self.peak,psutil.Process().memory_info().rss)
            answer,valid,why=agentes.experimentar(self.q,self.role,self.root,self.generate,
                        receive,self.isInterruptionRequested,self.web)
            self.outcome=('terminado',answer,valid,why)
        except agentes.Interrumpido:self.outcome=('pausa','',False,'Interrumpido')
        except Exception as exc:self.outcome=('error','',False,str(exc)[:350])
        self.elapsed=round(time.monotonic()-start,2)

class Laboratorio(QObject):
    changed=Signal()
    def __init__(self,window,generate):
        super().__init__(window)
        self.w=window
        self.generate=generate
        self.active=None
        self.delay=0
        self.wait=''
        window.sql("update ensayos set estado='pausa',motivo='Sesión anterior interrumpida' where estado='activo'")
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(4000)
    def queue(self,q,role='Automático'):
        q=q.strip()
        if not q or len(q)>900:raise ValueError('Escribe un objetivo de 1 a 900 caracteres.')
        if role!='Automático' and role not in agentes.ROLES:raise ValueError('Rol no disponible.')
        if self.w.sql('select count(*) from ensayos').fetchone()[0]>=200:
            raise ValueError('Límite de 200 experimentos. Elimina uno antes de continuar.')
        key=self.w.sql('insert into ensayos(objetivo,rol) values(?,?)',q,role).lastrowid
        self.changed.emit()
        self.tick()
        return key
    def interrupt(self,state='pendiente'):
        if self.active and not self.active.request:
            self.active.request=state
            self.active.requestInterruption()
        self.delay=time.monotonic()+8
    def state(self,key,state):
        if self.active and key==self.active.key:
            if state in ('pausa','cancelado'):
                self.active.request=state
                self.active.requestInterruption()
            return
        if state=='borrar':self.w.sql('delete from ensayos where id=?',key)
        elif state in ('pendiente','pausa','cancelado'):
            self.w.sql("update ensayos set estado=? where id=? and estado in ('pendiente','pausa','error')",state,key)
        self.changed.emit()
    def tick(self):
        if self.active:
            if self.active.isRunning():
                self.active.peak=max(self.active.peak,psutil.Process().memory_info().rss)
                m=agentes.recursos_actuales(self.w.home)
                if m['ram']<.7 or (m['temperatura'] or 0)>=90 or (m['bateria'] is not None and m['bateria']<20):
                    self.interrupt('pausa')
            return
        w=self.w
        if w.worker or w.job or w.dictation or w.handsfree or w.temp or time.monotonic()<self.delay:return
        row=w.sql("select id,objetivo,rol from ensayos where estado='pendiente' order by id limit 1").fetchone()
        if not row:return
        self.wait=agentes.limite(agentes.recursos_actuales(w.home))
        if self.wait:return
        web=''
        if w.mode!='Offline' and row[2] in ('Investigador','Automático') and hibrido.intencion(row[1])!='local':
            web=hibrido.autorizada(row[1],w.store.core.pref('publicos'))
        w.sql("update ensayos set estado='activo',motivo='' where id=?",row[0])
        self.active=Ensayo(row,w.home,self.generate,web)
        self.active.finished.connect(self.finished)
        self.active.start(QThread.LowPriority)
        self.changed.emit()
    def finished(self):
        job=self.active
        self.active=None
        state,result,valid,reason=job.outcome
        if job.request:
            state,result,valid,reason=job.request,'',False,'Interrupción solicitada'
        with self.w.store.transaction() as db:
            db.execute('delete from mensajes_lab where ensayo=?',(job.key,))
            if state not in ('pendiente','cancelado'):
                for i,event in enumerate(job.events):
                    db.execute('insert into mensajes_lab values(?,?,?,?,?,?,?)',(job.key,i,event['tipo'],
                        event['agente'],event['contenido'],event['modelo'],event['segundos']))
            db.execute("update ensayos set estado=?,resultado=?,validado=?,segundos=?,pico=?,motivo=?,fecha=datetime('now','localtime') where id=?",
                       (state,result,int(valid),job.elapsed,job.peak,reason,job.key))
        job.deleteLater()
        self.changed.emit()
    def incorporar(self,key):
        with self.w.store.transaction() as db:
            row=db.execute("select objetivo,resultado from ensayos where id=? and validado=1 and estado='terminado' and origen is null",(key,)).fetchone()
            if not row or agentes.Core.calculate(row[0])!=row[1]:return False
            note=db.execute("insert into notes(section,body,day) values('Biblioteca',?,?)",
                (f'Laboratorio · cálculo verificado #{key}\n{row[0]} = {row[1]}',date.today().isoformat())).lastrowid
            db.execute('update ensayos set origen=? where id=?',(note,key))
        self.changed.emit()
        return True

class Panel(QDialog):
    def __init__(self,w):
        super().__init__(w)
        self.lab=w.lab
        self.w=w
        self.setWindowTitle('Laboratorio')
        self.resize(940,595)
        main=QVBoxLayout(self)
        main.setContentsMargins(22,18,22,18)
        main.setSpacing(12)
        top=QHBoxLayout()
        main.addLayout(top)
        top.addWidget(QLabel('Laboratorio',objectName='heading'))
        top.addStretch()
        self.stats=QLabel()
        top.addWidget(self.stats)
        self.report=QLabel()
        self.report.setWordWrap(True)
        self.report.setTextFormat(Qt.PlainText)
        main.addWidget(self.report)
        row=QHBoxLayout()
        main.addLayout(row)
        self.goal=QLineEdit(placeholderText='Pregunta o problema que quieres contrastar')
        self.goal.setMaxLength(900)
        row.addWidget(self.goal,1)
        self.role=QComboBox()
        self.role.addItems(['Automático']+list(agentes.ROLES)[1:])
        row.addWidget(self.role)
        self.start=QPushButton('Añadir a la cola',objectName='new')
        row.addWidget(self.start)
        self.start.clicked.connect(self.add)
        self.goal.returnPressed.connect(self.add)
        self.message=QLabel('Los ensayos se guardan aparte. Solo se buscan temas públicos autorizados. No se ejecuta código generado.')
        self.message.setWordWrap(True)
        main.addWidget(self.message)
        center=QHBoxLayout()
        main.addLayout(center,1)
        self.items=QListWidget()
        self.items.setFixedWidth(290)
        self.detail=QPlainTextEdit()
        self.detail.setReadOnly(True)
        center.addWidget(self.items)
        center.addWidget(self.detail)
        bottom=QHBoxLayout()
        main.addLayout(bottom)
        for label,state in [('Pausar','pausa'),('Reanudar','pendiente'),('Cancelar','cancelado'),('Eliminar','borrar'),('Guardar verificado','guardar')]:
            button=QPushButton(label)
            button.clicked.connect(lambda _,s=state:self.change(s))
            bottom.addWidget(button)
        close=QPushButton('Volver al chat')
        close.clicked.connect(self.accept)
        bottom.addWidget(close)
        self.items.currentRowChanged.connect(self.render)
        self.lab.changed.connect(self.refresh)
        self.refresh()
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.render)
        self.timer.start(1800)
    def current(self):
        item=self.items.currentItem()
        return item.data(Qt.UserRole) if item else None
    def add(self):
        text=self.goal.text()
        if gestion.SENSIBLE.search(text) and not self.w.confirm('Este objetivo podría contener datos sensibles. ¿Guardarlo en el laboratorio local?'):return
        try:key=self.lab.queue(text,self.role.currentText())
        except ValueError as exc:
            self.message.setText(str(exc))
            return
        self.goal.clear()
        self.refresh()
        self.items.setCurrentRow(0)
    def change(self,state):
        key=self.current()
        if key is None:return
        if state=='guardar':
            ok=self.lab.incorporar(key)
            self.message.setText('Guardado en Biblioteca.' if ok else 'Solo se incorporan cálculos verificados que aún no estén guardados.')
        elif state=='borrar':
            if self.lab.active and self.lab.active.key==key:
                self.message.setText('Cancela primero el ensayo activo.')
            elif self.w.confirm('¿Eliminar este ensayo y su registro? Las notas de Biblioteca se conservan.'):self.lab.state(key,state)
        else:self.lab.state(key,state)
    def refresh(self):
        key=self.current()
        self.items.blockSignals(True)
        self.items.clear()
        index=0
        for n,(k,state,q) in enumerate(self.w.sql('select id,estado,objetivo from ensayos order by id desc')):
            item=QListWidgetItem(f'#{k} · {state}\n{q[:38]}')
            item.setData(Qt.UserRole,k)
            self.items.addItem(item)
            if k==key:index=n
        self.items.setCurrentRow(index)
        self.items.blockSignals(False)
        self.render()
    def render(self,*args):
        m=agentes.recursos_actuales(self.w.home)
        temp=f" · {m['temperatura']:.0f} °C" if m['temperatura'] else ''
        self.stats.setText(f"GPU {agentes.grafica()} · CPU {m['cpu']:.0f} % · RAM libre {m['ram']:.1f} GiB · Disco libre {m['disco']:.1f} GiB"+temp)
        counts=self.w.sql("select count(*),coalesce(sum(validado),0),count(origen),sum(estado='error') from ensayos where date(fecha)=date('now','localtime')").fetchone()
        models=[self.w.home/'qwen.gguf',*(self.w.home/'modelos/laboratorio').glob('*.gguf')]
        names=', '.join(p.name for p in models if p.is_file()) or 'Sin pesos locales'
        self.report.setText(f'Modelos locales · {names}    |    Hoy · Ensayos {counts[0]} · Verificados {counts[1]} · Incorporados {counts[2]} · Errores {counts[3] or 0}')
        lines=[]
        key=self.current()
        if key is None:
            lines=['Equipo y objetivos','']
            lines.extend(k+' · '+v+'\n' for k,v in agentes.ROLES.items())
        else:
            row=self.w.sql('select objetivo,estado,fecha,resultado,motivo,segundos,pico,origen from ensayos where id=?',key).fetchone()
            if not row:return
            q,state,stamp,result,why,elapsed,peak,note=row
            lines=[q,'',f'{stamp} · {state} · {elapsed:.1f} s · pico observado {peak/2**20:.0f} MiB']
            if state=='pendiente' and self.lab.wait:lines.append(self.lab.wait)
            if note:lines.append(f'Incorporado a Biblioteca · #{note}')
            if result or why:lines.extend(['',why,result])
            if self.lab.active and key==self.lab.active.key:
                events=[(e['tipo'],e['agente'],e['contenido'],e['modelo'],e['segundos']) for e in self.lab.active.events]
            else:events=self.w.sql('select tipo,agente,contenido,modelo,segundos from mensajes_lab where ensayo=? order by numero',key)
            for kind,name,text,model,secs in events:
                lines+=['',name+' · '+kind+(f' · {model} · {secs:.1f} s' if model else ''),text]
        text='\n'.join(lines)
        if self.detail.toPlainText()!=text:self.detail.setPlainText(text)
