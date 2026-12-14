"""Panel personal y controles del historial y permisos."""
from datetime import date,timedelta
from pathlib import Path
import ast,re,html
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QInputDialog,
 QCheckBox,QPushButton,QTextBrowser,QListWidget,QListWidgetItem,QFileDialog,QMenu,QMessageBox,
 QPlainTextEdit,QDialogButtonBox,QFormLayout,QSpinBox)
import documentos,gestion

def as_text(s):
    label=QLabel()
    label.setTextFormat(Qt.PlainText)
    label.setText(str(s))
    label.setWordWrap(True)
    return label

def inspect_python(text):
    try:
        tree=ast.parse(text)
        compile(tree,'<archivo>','exec')
    except (SyntaxError,ValueError) as err:
        return f'Error de sintaxis en línea {getattr(err,"lineno","?")}: {err}'
    imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):imports.extend(n.name for n in node.names)
        if isinstance(node,ast.ImportFrom):imports.append(node.module or 'relativo')
    return 'Sintaxis válida. Importaciones: '+(', '.join(sorted(set(imports))) or 'ninguna')+'. No se ejecutó código.'

class Personal:
    def export_text(self,text):
        if not text.strip():return self.warn('No hay contenido que exportar.')
        filename,fmt=QFileDialog.getSaveFileName(self,'Exportar sin cifrar','',documentos.FORMATS)
        if not filename:return
        suffix=re.search(r'\*(\.\w+)',fmt)[1]
        path=Path(filename)
        if not path.suffix:path=path.with_suffix(suffix)
        if path.suffix.lower()!=suffix:return self.warn('La extensión no coincide con el formato elegido.')
        if not self.confirm('Se escribirá una copia sin cifrar en '+str(path)+'. ¿Continuar?'):return
        try:
            documentos.export(path,text)
            self.warn('Archivo guardado en '+str(path))
        except Exception as exc:self.warn(str(exc))

    def export_chat(self):
        title=self.heading.text()
        rows=self.temp_rows if self.temp else self.sql('select role,body from turns where chat=? order by id',self.chat)
        self.export_text('# '+title+'\n\n'+'\n\n'.join(('## Tú' if r=='user' else '## Respuesta')+'\n'+t for r,t in rows))

    def export_answer(self):
        text=next((x for r,x in reversed(self.rows()) if r=='assistant'),'')
        self.export_text(text)

    def toggle_pref(self,key):
        enabled=self.store.core.pref(key,'1')=='1'
        self.store.core.set(key,'0' if enabled else '1')
        if key=='history':self.new()
        self.warn(('Historial' if key=='history' else 'Uso de la memoria personal')+(' desactivado.' if enabled else ' activado.'))

    def tags(self,action):
        row=self.sql('select proyecto,fijado,compartir from etiquetas where chat=?',self.chat).fetchone() or ('',0,0)
        project,pin,cross=row
        if action=='rename':
            title=self.sql('select title from chats where id=?',self.chat).fetchone()[0]
            text,ok=QInputDialog.getText(self,'Renombrar','Título',text=title)
            if ok and text.strip():
                self.sql('update chats set title=? where id=?',text.strip()[:120],self.chat)
                self.heading.setText(text.strip()[:42])
        elif action=='project':
            names=[x[0].splitlines()[0][:60] for x in self.sql("select body from notes where section='Proyectos'") if x[0]]
            project,ok=QInputDialog.getItem(self,'Clasificar','Proyecto o etiqueta. Deja vacío para quitar.',[project,'']+names,0,True)
            if not ok:return
        elif action=='pin':pin=1-pin
        elif action=='cross':
            if not cross and not self.confirm('¿Permitir que otros chats locales recuperen fragmentos de esta conversación?'):return
            cross=1-cross
        self.sql('insert or replace into etiquetas values(?,?,?,?)',self.chat,project[:60],pin,cross)
        self.refresh()

    def erase_many(self):
        dialog=QDialog(self)
        dialog.setWindowTitle('Seleccionar conversaciones')
        dialog.resize(510,450)
        lay=QVBoxLayout(dialog)
        items=QListWidget()
        lay.addWidget(items)
        for key,title,archived in self.sql('select id,title,archived from chats order by id desc'):
            row=QListWidgetItem(('Archivado · ' if archived else '')+title)
            row.setData(Qt.UserRole,key)
            row.setCheckState(Qt.Unchecked)
            items.addItem(row)
        buttons=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        lay.addWidget(buttons)
        if not dialog.exec():return
        keys=[items.item(i).data(Qt.UserRole) for i in range(items.count()) if items.item(i).checkState()==Qt.Checked]
        if keys and self.confirm(f'¿Eliminar definitivamente {len(keys)} conversaciones, sus mensajes e índices?'):
            with self.store.transaction() as db:db.executemany('delete from chats where id=?',[(k,) for k in keys])
            if self.chat in keys:self.new()
            self.refresh()

    def memory_control(self,key):
        info=self.sql('select origen,fecha,usar,confianza,relevancia from permisos where nota=?',key).fetchone()
        if not info:return self.warn('Primero guarda y selecciona un recuerdo.')
        dialog=QDialog(self)
        dialog.setWindowTitle('Permisos del recuerdo')
        layout=QFormLayout(dialog)
        source=QLineEdit(info[0])
        allow=QCheckBox('Usar como contexto en chats locales')
        allow.setChecked(bool(info[2]))
        confidence=QSpinBox()
        confidence.setRange(0,100)
        confidence.setValue(info[3])
        rank=QSpinBox()
        rank.setRange(1,10)
        rank.setValue(info[4])
        layout.addRow('Procedencia',source)
        layout.addRow('Fecha',as_text(info[1]))
        layout.addRow('Confianza indicada (%)',confidence)
        layout.addRow('Relevancia',rank)
        layout.addRow(allow)
        buttons=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec():
            self.sql('update permisos set origen=?,usar=?,confianza=?,relevancia=? where nota=?',source.text(),int(allow.isChecked()),confidence.value(),rank.value(),key)

    def dashboard(self):
        d=QDialog(self)
        d.setWindowTitle('Mi día')
        d.resize(740,535)
        lay=QVBoxLayout(d)
        lay.setContentsMargins(23,18,23,20)
        today=date.today()
        stamp=today.isoformat()
        week=(today-timedelta(days=6)).isoformat()
        lay.addWidget(QLabel(today.strftime('%d / %m / %Y'),objectName='label'))
        heading=QLabel('Mi día')
        heading.setStyleSheet('font-size:26px;font-weight:700')
        lay.addWidget(heading)
        stats=self.sql('select count(*),sum(correcto) from practica where fecha>=?',week).fetchone()
        sections={
            'Agenda':gestion.listing(self.store,stamp,stamp),
            'Tareas':'\n'.join('□ '+x[:130] for x, in self.sql("select body from notes where section='Tareas' and done=0 order by day limit 12")),
            'Estudio':f'{stats[1] or 0} aciertos en {stats[0]} intentos durante los últimos 7 días.\n'+'\n'.join(f'{name} · {n} fichas para hoy' for name,n in self.sql('select materia,count(*) from fichas where vence<=? group by materia',stamp)),
            'Proyectos':'\n'.join(x[:110] for x, in self.sql("select body from notes where section='Proyectos' and done=0 limit 8")),
            'Objetivos':'\n'.join(x[:110] for x, in self.sql("select body from notes where section in ('Objetivos','Hábitos') and done=0 limit 12")),
            'Investigación':'\n'.join(f'{x[:60]} · {state}' for x,state in self.sql("select tema,estado from cola where estado<>'lista' limit 10")),
            'Aprendizaje':'\n'.join(f'{day} · {n} entradas, {c} posibles conflictos' for day,n,c in self.sql('select dia,incorporaciones,conflictos from diario order by dia desc limit 3'))
        }
        row=QHBoxLayout()
        lay.addLayout(row)
        view=QTextBrowser()
        lay.addWidget(view)
        checks={}
        def rebuild():
            lines=[]
            for name,box in checks.items():
                if not box.isChecked():continue
                value=html.escape(sections[name].strip() or 'Sin entradas.').replace('\n','<br>')
                lines.append(f'<p style="color:#548bd5;font-size:15px;font-weight:600;margin:12px 0 4px">{name}</p><p style="margin:0 0 10px">{value}</p>')
            view.setHtml(''.join(lines))
            view.verticalScrollBar().setValue(0)
        def change(name,on):
            self.store.core.set('view_'+name,int(on))
            rebuild()
        for name in sections:
            check=QCheckBox(name)
            checks[name]=check
            check.setChecked(self.store.core.pref('view_'+name,'1')=='1')
            check.toggled.connect(lambda on,n=name:change(n,on))
            row.addWidget(check)
        actions=QHBoxLayout()
        lay.addLayout(actions)
        for label,callback in [('Objetivos',lambda:self.section('Objetivos')),('Hábitos',lambda:self.section('Hábitos')),('Exportar',lambda:self.export_text(view.toPlainText()))]:
            button=QPushButton(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        rebuild()
        d.exec()

    def code_space(self):
        if self.worker:return
        path,_=QFileDialog.getOpenFileName(self,'Elige un archivo de código autorizado','','Código (*.py *.js *.ts *.css *.cpp *.java *.sql *.json)')
        if not path:return
        file=Path(path)
        if file.stat().st_size>500000:return self.warn('Límite de 500 kB por archivo.')
        try:raw=file.read_text(encoding='utf-8-sig')
        except Exception as exc:return self.warn(str(exc))
        d=QDialog(self)
        d.setWindowTitle('Programación · '+file.name)
        d.resize(830,565)
        lay=QVBoxLayout(d)
        editor=QPlainTextEdit()
        editor.setPlainText(raw)
        editor.setStyleSheet('font:14px monospace')
        lay.addWidget(editor)
        result=QPlainTextEdit()
        result.setReadOnly(True)
        result.setMaximumHeight(150)
        lay.addWidget(result)
        actions=QHBoxLayout()
        lay.addLayout(actions)
        def diff():
            import difflib
            result.setPlainText(''.join(difflib.unified_diff(raw.splitlines(True),editor.toPlainText().splitlines(True),fromfile='Original',tofile='Borrador')) or 'Sin diferencias.')
        def ask():
            if not self.confirm('¿Incorporar el código visible al chat temporal local? Revisa si contiene secretos.'):return
            d.accept()
            self.new(True)
            self.prefill('Explica el siguiente código y propón mejoras sin ejecutarlo:\n'+editor.toPlainText())
        options=[('Ver diferencias',diff),('Consultar al modelo',ask),('Exportar borrador',lambda:self.export_text(editor.toPlainText()))]
        if file.suffix=='.py':options.insert(0,('Comprobar sintaxis',lambda:result.setPlainText(inspect_python(editor.toPlainText()))))
        for label,callback in options:
            button=QPushButton(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        if file.suffix=='.py':result.setPlainText(inspect_python(raw))
        d.exec()
