import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from noche import Store,generate,BASE
import continuidad
db=Store(':memory:')
db.run("insert into chats(title) values('prueba')")
for i in range(160):
    message='El código del proyecto AZAFRÁN es ZETA-719.' if i==0 else f'Nota {i} sobre métodos de estudio. '+('Historia de Europa y geografía de Asia. '*15)
    db.run("insert into turns(chat,role,body) values(1,?,?)",'assistant' if i%2 else 'user',message)
q='¿Qué código tiene el proyecto AZAFRÁN? Responde solo el código.'
db.run("insert into turns(chat,role,body) values(1,'user',?)",q)
req=db.context(1,q)
req['candidates']=list(dict.fromkeys(req['candidates']))
print('chars',db.run('select sum(length(body)) from turns').fetchone(),flush=True)
print('extra',continuidad.recall(req,BASE/'modelos'),flush=True)
print('answer',''.join(generate(req)),flush=True)
import noche
print('tokens',sum(len(noche.model.tokenize(s.encode())) for s, in db.run('select body from turns')),flush=True)
long='El código es TURQUESA. '+('un texto sobre flores. '*2000)+' ¿Cuál es el código? Responde solo una palabra.'
print('long',''.join(generate(dict(messages=[('user',long)]))),flush=True)
