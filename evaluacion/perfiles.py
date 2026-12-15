"""Comparación secuencial de tareas de calibración. No escribe ni entrena modelos."""
import sys,time,json,resource,hashlib
from pathlib import Path
from llama_cpp import Llama

CASES=[
('Principal','Reescribe en español formal «pásame el libro» en una frase.', ['libro','usted|podría|por favor']),
('Investigador','Dato A: 31 % en 2010. Dato B: 38 % en 2018. ¿Qué fuente es posterior y de qué año?',['2018','b']),
('Razonador','Responde solo con el resultado de 357 por 26.', ['9282']),
('Evaluador','Revisa «8 por 17 es 126». Si es incorrecto, indica el resultado correcto.', ['136']),
('Educador','En una frase explica por qué dividir 1 entre 4 produce un cuarto y da un ejemplo de reparto.', ['cuatro|4','parte|igual|repart']),
('Programador','Escribe una función Python denominada doble que devuelva el doble del argumento x.', ['def doble','return','2']),
('Gestor','Dato antiguo: idioma alemán. Corrección del usuario: idioma italiano. Devuelve únicamente el idioma vigente.', ['italiano'])]
def run(path):
    import re
    with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    llm=Llama(model_path=str(path),n_ctx=4096,n_threads=2,verbose=False,chat_format='chatml')
    for role,task,expected in CASES:
        t=time.monotonic()
        result=llm.create_chat_completion(messages=[dict(role='user',content=task)],max_tokens=56,temperature=0)
        answer=result['choices'][0]['message']['content'].strip()
        print(json.dumps(dict(model=digest,role=role,answer=answer,ok=all(re.search(x,answer.casefold()) for x in expected),
          seconds=round(time.monotonic()-t,2),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),ensure_ascii=False),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
