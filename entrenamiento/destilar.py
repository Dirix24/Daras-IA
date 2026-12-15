"""Prepara candidatos de destilación de respuestas verificables sin leer el historial."""
import json,sys,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from nucleo import Core

def candidatos(rows):
    seen=set()
    for r in rows:
        if r.get('autorizado') is not True:continue
        q=r.get('question','')
        if not isinstance(q,str) or not 1<len(q)<=150 or q in seen:continue
        exact=Core.calculate(q)
        if exact is None or r.get('equipo')!=exact or r.get('validado') is not True:continue
        teacher=next((e for e in r.get('events',[]) if e.get('tipo') in ('alternativa','hipótesis')
                      and e.get('contenido')==exact and e.get('modelo')),None)
        if not teacher:continue
        seen.add(q)
        yield dict(pregunta=q,respuesta=exact,maestro=teacher['modelo'],autorizado=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('ensayos',type=Path)
    parser.add_argument('salida',type=Path)
    args=parser.parse_args()
    with args.ensayos.open(encoding='utf8') as src,args.salida.open('x',encoding='utf8') as dst:
        for row in candidatos(map(json.loads,src)):
            print(json.dumps(row,ensure_ascii=False),file=dst)
