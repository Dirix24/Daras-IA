"""Práctica adaptativa local, sin red ni evaluación de código del usuario."""
from dataclasses import dataclass
from datetime import date,datetime,timedelta
from fractions import Fraction
import random,re
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,
    QComboBox,QProgressBar,QPushButton,QMessageBox,QInputDialog,QSpinBox,QTextBrowser)
from PySide6.QtCore import Qt
import gestion

SCHEMA="""
create table if not exists practica(
 id integer primary key, tema text not null, nivel integer not null,
 correcto integer not null, fecha text not null, siguiente text not null);
create index if not exists por_tema on practica(tema,id);
"""
TEMAS=('Cálculo','Fracciones','Programación','Razonamiento','Español')
@dataclass
class Exercise:
    question:str
    answer:str
    reason:str
    def check(self,entry):
        text=entry.strip().casefold().replace('−','-')
        if len(text)>120:return False
        if re.fullmatch(r'-?\d+(?:/\d+)?',self.answer):
            if not re.fullmatch(r'[-+]?\d+(?:[.,/]\d+)?',text):return False
            try:return Fraction(text.replace(',','.'))==Fraction(self.answer)
            except (ValueError,ZeroDivisionError):return False
        return text==self.answer.casefold()

WORDS=[
 [('árbol','árboles'),('lápiz','lápices'),('luz','luces'),('canción','canciones'),('reloj','relojes'),('pez','peces')],
 [('tener','tengo'),('hacer','hago'),('conducir','conduzco'),('poner','pongo'),('salir','salgo'),('venir','vengo')],
 [('andar','anduve'),('decir','dije'),('traer','traje'),('caber','cupe'),('estar','estuve'),('querer','quise')],
 [('satisfacer','satisfecho'),('escribir','escrito'),('resolver','resuelto'),('volver','vuelto'),('abrir','abierto'),('poner','puesto')]]
def exercise(topic,level,rng=random):
    if topic not in TEMAS or level not in range(1,5):raise ValueError('Tema o nivel desconocido')
    a,b,c=[rng.randint(2,5+level*3) for _ in range(3)]
    def ex(q,answer,why):return Exercise(q,str(answer),why)
    if topic=='Español':
        word,answer=rng.choice(WORDS[level-1])
        q=['Forma el plural de','Primera persona singular del presente de indicativo de',
           'Primera persona singular del pretérito perfecto simple de','Participio irregular de'][level-1]
        why=['En plural, la z final pasa a c ante -es. Las palabras agudas pueden cambiar de acentuación.',
             'El sujeto es yo. Este verbo tiene una forma irregular en el presente.',
             'Es una acción terminada en el pasado. Este verbo cambia de raíz y no lleva tilde en esta forma.',
             'Este participio es irregular. Se emplea con haber en tiempos compuestos.'][level-1]
        example=[answer,'yo '+answer,'yo '+answer,'he '+answer][level-1]
        return ex(f'{q} «{word}». Escribe solo la palabra.',answer,why+' Ejemplo: '+example+'.')
    if topic=='Programación':
        if level==1:return ex(f'Python · ¿Qué devuelve len([{a}, {b}, {c}, {a}]) + {b}?',4+b,f'La lista tiene cuatro elementos, aunque alguno se repita. Suma 4 y {b}.')
        if level==2:return ex(f'Python · ¿Qué devuelve {a*b+c} % {b}?',c%b,f'El resto de dividir {a*b+c} entre {b} es {c%b}, pues el cociente entero es {(a*b+c)//b}.')
        if level==3:return ex(f'Python · ¿Qué devuelve sum(range({a}, {a+b}))?',sum(range(a,a+b)),f'El extremo derecho queda fuera. Suma los {b} enteros de {a} a {a+b-1}.')
        return ex(f'Python · ¿Qué devuelve sum(x for x in range({a+b}) if x % 2 == 0)?',sum(range(0,a+b,2)),f'El filtro conserva los pares menores que {a+b}: '+', '.join(map(str,range(0,a+b,2)))+'.')
    if topic=='Razonamiento':
        step=b if level<3 else 2
        seq=[a+i*b if level==1 else a-i*b if level==2 else a*step**i if level==3 else a+i*i+b*i for i in range(5)]
        rule=[f'Suma {b}',f'Resta {b}','Multiplica por dos',f'Las diferencias crecen de dos en dos. La siguiente es {b+7}'][level-1]
        return ex('Continúa la serie con el patrón más sencillo: '+', '.join(map(str,seq[:4]))+', …',seq[-1],rule+f'. El término siguiente es {seq[-1]}.')
    if topic=='Fracciones':
        d=b if level==1 else b+1
        x,y=Fraction(a,b),Fraction(c,d)
        if level<=2:
            return ex(f'Calcula {a}/{b} + {c}/{d}.',x+y,f'Usa el denominador común {b*d}. El numerador es {a} × {d} + {c} × {b} = {a*d+c*b}. Simplifica la fracción.')
        if level==3:return ex(f'Calcula {a}/{b} × {c}/{d}.',x*y,f'Multiplica numeradores y denominadores por separado: {a*c}/{b*d}. Después simplifica.')
        return ex(f'Calcula ({a}/{b}) ÷ ({c}/{d}).',x/y,f'Invierte la segunda fracción y multiplica: {a}/{b} × {d}/{c} = {a*d}/{b*c}.')
    if level==1:return ex(f'{a} + {b} = ?',a+b,f'Empieza en {a} y avanza {b} unidades hasta {a+b}.')
    if level==2:return ex(f'{a} × {b} = ?',a*b,f'Descompón el segundo factor: {a} × {b-1} + {a} = {a*b}.')
    if level==3:return ex(f'{a} + {b} × {c} = ?',a+b*c,f'Multiplica primero {b} × {c} = {b*c}. Después suma {a}.')
    return ex(f'Resuelve para x: {a}x + {b} = {a*c+b}',c,f'Resta {b} en ambos lados. Divide {a*c} entre {a} para despejar x.')

def profile(store,topic):
    rows=list(store.run('select nivel,correcto,siguiente from practica where tema=? order by id desc limit 8',topic))
    if not rows:return 1,0,0,date.today().isoformat()
    level,ok,nextday=rows[0]
    if not ok:level=max(1,level-1)
    elif len(rows)>=2 and rows[1][:2]==(level,1):level=min(4,level+1)
    return level,sum(row[1] for row in rows),len(rows),nextday

def record(store,topic,level,correct):
    today=date.today()
    due=today+timedelta(days=[1,2,4,7][level-1] if correct else 1)
    store.run('insert into practica(tema,nivel,correcto,fecha,siguiente) values(?,?,?,?,?)',topic,level,int(correct),today.isoformat(),due.isoformat())

def plan(store,topics,count):
    profiles={topic:profile(store,topic) for topic in topics}
    used=dict.fromkeys(topics,0)
    def priority(t):
        level,hits,n,due=profiles[t]
        weight=1+(n-hits+1)/(n+2)*2+int(due<=date.today().isoformat())
        return (used[t]+1)/weight,level,due
    order=[]
    for _ in range(count):
        topic=min(topics,key=priority)
        order.append(topic)
        used[topic]+=1
    return order

class Tutor(QDialog):
    def __init__(self,parent):
        super().__init__(parent)
        self.store=parent.store
        self.setWindowTitle('Estudio adaptativo')
        self.resize(690,545)
        lay=QVBoxLayout(self)
        lay.setContentsMargins(25,20,25,20)
        lay.setSpacing(13)
        top=QHBoxLayout()
        self.subject=QComboBox()
        self.subject.addItems(['Todas las materias',*TEMAS])
        self.count=QSpinBox()
        self.count.setRange(3,30)
        self.count.setValue(8)
        top.addWidget(self.subject,1)
        top.addWidget(QLabel('Preguntas'))
        top.addWidget(self.count)
        lay.addLayout(top)
        self.stats=QTextBrowser()
        self.stats.setMaximumHeight(155)
        lay.addWidget(self.stats)
        self.bar=QProgressBar()
        self.bar.setStyleSheet('QProgressBar{background:#243350;border-radius:4px}QProgressBar::chunk{background:#458ff7;border-radius:4px}')
        self.bar.setFixedHeight(8)
        self.bar.setTextVisible(False)
        lay.addWidget(self.bar)
        self.title=QLabel()
        self.title.setStyleSheet('color:#599df4;font-weight:600')
        lay.addWidget(self.title)
        self.prompt=QLabel(wordWrap=True)
        self.prompt.setStyleSheet('font-size:19px;font-weight:600')
        lay.addWidget(self.prompt)
        self.entry=QLineEdit(placeholderText='Tu respuesta')
        self.entry.returnPressed.connect(self.advance)
        lay.addWidget(self.entry)
        self.feedback=QLabel(wordWrap=True)
        lay.addWidget(self.feedback,1)
        row=QHBoxLayout()
        self.calendar=QPushButton('Añadir plan a la agenda')
        self.calendar.clicked.connect(self.schedule)
        self.go=QPushButton('Empezar')
        self.go.setObjectName('new')
        self.go.clicked.connect(self.advance)
        for button in (self.calendar,self.go):button.setAutoDefault(False)
        row.addWidget(self.calendar)
        row.addStretch()
        row.addWidget(self.go)
        lay.addLayout(row)
        self.running=False
        self.summary()
        self.subject.currentIndexChanged.connect(self.summary)

    def topics(self):
        return list(TEMAS) if not self.subject.currentIndex() else [self.subject.currentText()]

    def summary(self):
        lines=[]
        for t in self.topics():
            level,hit,n,due=profile(self.store,t)
            lines.append(f'{t}  ·  nivel {level}/4  ·  '+(f'{hit}/{n} recientes  ·  repaso {due}' if n else 'sin evaluar'))
        self.stats.setPlainText('\n'.join(lines))
        if not self.running:
            self.title.setText('Práctica y diagnóstico')
            self.prompt.setText('Elige una materia o combina las cinco.')
            self.feedback.setText('Dos aciertos consecutivos en el mismo nivel aumentan la dificultad. Un fallo la reduce. Cada respuesta se guarda en el progreso local.')
            self.entry.hide()
            self.bar.setValue(0)

    def advance(self):
        if not self.running:
            self.running=True
            self.completed=self.right=0
            self.waiting=False
            self.bar.setRange(0,self.count.value())
            self.bar.setValue(0)
            self.subject.setEnabled(False)
            self.count.setEnabled(False)
            self.errors=[]
            self.pending=plan(self.store,self.topics(),self.count.value())
        if self.waiting:
            if not self.entry.text().strip():return
            ok=self.item.check(self.entry.text())
            record(self.store,self.topic,self.level,ok)
            self.completed+=1
            self.right+=int(ok)
            if not ok:self.errors.append(self.topic)
            self.bar.setValue(self.completed)
            self.entry.setReadOnly(True)
            self.feedback.setText(('Correcto. ' if ok else 'Respuesta correcta: '+self.item.answer+'. ')+self.item.reason)
            self.go.setText('Resultados' if self.completed==self.count.value() else 'Siguiente')
            self.waiting=False
            self.summary()
            self.go.setFocus()
            return
        if not self.pending:
            self.running=False
            self.subject.setEnabled(True)
            self.count.setEnabled(True)
            self.summary()
            self.bar.setValue(self.completed)
            self.prompt.setText(f'{self.right} de {self.completed} respuestas correctas')
            self.feedback.setText('Repasa primero: '+', '.join(dict.fromkeys(self.errors)) if self.errors else 'Has completado la sesión sin errores.')
            self.go.setText('Otra sesión')
            return
        self.topic=self.pending.pop(0)
        self.level=profile(self.store,self.topic)[0]
        self.item=exercise(self.topic,self.level)
        self.title.setText(f'{self.completed+1} de {self.count.value()}   ·   {self.topic}   ·   Nivel {self.level}')
        self.prompt.setText(self.item.question)
        self.feedback.setText('Para fracciones puedes escribir a/b o un decimal equivalente.' if self.topic=='Fracciones' else '')
        self.entry.setReadOnly(False)
        self.entry.clear()
        self.entry.show()
        self.entry.setFocus()
        self.waiting=True
        self.go.setText('Comprobar')

    def schedule(self):
        days,ok=QInputDialog.getInt(self,'Plan adaptativo','Días de estudio desde mañana',7,1,60)
        if not ok:return
        hour,ok=QInputDialog.getInt(self,'Sesiones','Hora local de inicio (0 a 23)',18,0,23)
        if not ok:return
        order=plan(self.store,self.topics(),days)
        detail='\n'.join(f'{t} · {order.count(t)} sesiones' for t in dict.fromkeys(order))
        if QMessageBox.question(self,'Confirmar plan',detail+'\n¿Añadir a la agenda?')!=QMessageBox.Yes:return
        for i,t in enumerate(order,1):
            stamp=(datetime.now()+timedelta(days=i)).replace(hour=hour,minute=0,second=0,microsecond=0)
            title=f'Repasar {t} · nivel {profile(self.store,t)[0]}'
            if not self.store.run('select 1 from notes where section=? and day=? and body=?','Agenda',stamp.date().isoformat(),title).fetchone():
                gestion.create(self.store,'Agenda',title,stamp)
        self.feedback.setText('Agenda actualizada. Las fechas con el mismo repaso se han conservado.')

def simple_math(text):
    """Solo expresiones numéricas completas. No ejecutar código ni interpretar documentos."""
    if len(text)>150:return None
    s=text.casefold().strip().strip('¿? .')
    s=re.sub(r'^(cu[aá]nto es|calcula|resuelve)\s+','',s)
    n=r'([+-]?\d{1,20}(?:[.,]\d{1,12})?)'
    def number(x):return Fraction(x.replace(',','.'))
    match=re.fullmatch(r'cu[aá]l es (mayor|menor)[,:]?\s*'+n+r'\s+(?:o|y)\s+'+n,s)
    if match:
        a,b=number(match[2]),number(match[3])
        if a==b:return 'Son iguales.'
        return str((max if match[1]=='mayor' else min)(a,b))
    match=re.fullmatch(n+r'\s*(\+|m[aá]s|-|menos|×|\*|por|÷|/|dividido entre|entre)\s*'+n,s)
    if not match:return None
    a,b=number(match[1]),number(match[3])
    op=match[2]
    if op in ('+','más','mas'):return str(a+b)
    if op in ('-','menos'):return str(a-b)
    if op in ('*','×','por'):return str(a*b)
    if not b:return 'No se puede dividir entre cero.'
    return str(a/b)
