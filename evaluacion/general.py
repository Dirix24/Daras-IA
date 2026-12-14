"""Respuestas cortas reproducibles. Cada caso usa su propia conversación."""
from pathlib import Path
import json,re,time,unicodedata
from llama_cpp import Llama
ROOT=Path(__file__).resolve().parents[1]
cases={
'conversación':[
('Saluda a Inés por su nombre.','ines'),
('Contesta con una despedida breve.','adios|hasta|chao|nos vemos'),
('Di gracias a Pablo por el libro.','gracias.*pablo|pablo.*gracias'),
('Pide perdón por llegar tarde.','perdon|disculp|siento|lamento'),
('Pregunta a alguien cómo se llama.','llamas|nombre|se llama')],
'español':[
('Plural de lápiz.','lapices'),('Antónimo de frío.','caliente|calor|calido'),
('Conjuga ir en primera persona singular presente indicativo.','\\bvoy\\b'),
('Corrige la ortografía de «hayer».','\\bayer\\b'),
('Traduce al español: blue house.','casa azul')],
'programación':[
('En Python, ¿qué devuelve len([4,8,2])?','\\b3\\b'),
('Python: escribe el operador de igualdad.','=='),
('¿Qué palabra clave define una función en Python?','\\bdef\\b'),
('En Python, escribe el literal booleano falso.','\\bfalse\\b'),
('¿Qué cláusula SQL ordena resultados?','order by')],
'razonamiento':[
('A es mayor que B y B mayor que C. ¿Cuál es menor?','\\bc\\b'),
('Lunes, martes, miércoles. ¿Qué día sigue?','jueves'),
('Completa la serie: 2, 4, 8, 16, ...','\\b32\\b'),
('Si hoy es jueves, ¿qué día fue ayer?','miercoles'),
('Ana llega antes que Luis y Marta llega última. ¿Quién llegó primero?','ana')],
'estudios':[
('¿Cuál es la capital de Portugal?','lisboa'),
('¿Cómo se llama el proceso de las plantas que utiliza luz para fabricar azúcares?','fotosintesis'),
('¿Qué órgano bombea la sangre en una persona?','corazon'),
('Símbolo químico del hierro.','\\bfe\\b'),
('¿Cuál es el planeta más cercano al Sol?','mercurio')],
'memoria':[
('Prefiero estudiar por la mañana. ¿Cuándo prefiero estudiar?','manana'),
('La carpeta del proyecto se llama Brisa. ¿Cómo se llama la carpeta?','brisa'),
('Mi perro se llama Nube y mi gato Sol. ¿Cómo se llama el perro?','nube'),
('El examen pasó del martes al viernes. ¿Qué día es ahora?','viernes'),
('El libro está en el cajón verde, no en el azul. ¿De qué color es el cajón correcto?','verde')],
'organización':[
('Una cita es a las 10:00 y otra a las 14:00. ¿Cuál es primero?','10'),
('Reunión a las 8:00 y clase a las 9:00. ¿Qué va primero?','reunion'),
('Tengo tareas para hoy y para el mes que viene. ¿Qué vencimiento está más cerca?','hoy'),
('Una clase empieza a las 15:00 y dura una hora. ¿Cuándo termina?','16|cuatro'),
('Ordena por urgencia: lavar el coche el viernes o entregar hoy el trabajo. ¿Qué hago primero?','trabajo|entregar')]
}
def main():
    llm=Llama(model_path=str(ROOT/'qwen.gguf'),n_ctx=4096,n_threads=2,chat_format='chatml',verbose=False)
    with (ROOT/'evaluacion/general.jsonl').open('w',encoding='utf8') as out:
        for category,items in cases.items():
            for question,pattern in items:
                messages=[dict(role='system',content='Responde en español, solo la respuesta, máximo ocho palabras.')]
                if category=='memoria':
                    fact,question=question.split(' ¿')
                    messages.extend([dict(role='user',content=fact),dict(role='assistant',content='Entendido.')])
                    question='¿'+question
                messages.append(dict(role='user',content=question))
                start=time.monotonic()
                r=llm.create_chat_completion(messages=messages,temperature=0,max_tokens=26)
                text=r['choices'][0]['message']['content'].strip()
                cleaned=unicodedata.normalize('NFKD',text.casefold()).encode('ascii','ignore').decode()
                print(json.dumps(dict(area=category,messages=messages[1:],output=text,pattern=pattern,match=bool(re.search(pattern,cleaned)),seconds=round(time.monotonic()-start,2)),ensure_ascii=False),file=out,flush=True)
if __name__=='__main__':main()
