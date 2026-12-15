"""Prueba separada de la calibración. Los casos no se pasan al entrenamiento."""
import json,sys,time,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import noche,agentes
for q,expected in [('248 × 37','9176'),('media de 14 23 35','24'),('2,75 km en m','2750 m'),('153 + 96','249')]:
    rows=[]
    t=time.monotonic()
    answer,valid,why=agentes.experimentar(q,'Razonador',noche.BASE,noche.generate,rows.append,lambda:False)
    first=next(r for r in rows if r['tipo']=='hipótesis')
    print(json.dumps(dict(question=q,expected=expected,individual=first['contenido'],individual_s=first['segundos'],
        equipo=answer,validado=valid,seconds=round(time.monotonic()-t,2),
        rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,events=rows),ensure_ascii=False),flush=True)
