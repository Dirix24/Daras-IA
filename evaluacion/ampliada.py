"""14 áreas de elección binaria y 14 pruebas independientes de OCR. Sin entrenamiento."""
from pathlib import Path
import json,time,random,resource,sys
ROOT=Path(__file__).resolve().parents[1]
def cases():
    from random import Random
    rng=Random(708)
    for line in (ROOT/'evaluacion/casos.tsv').read_text(encoding='utf8').splitlines():
        if line.startswith('#'):
            area=line[1:]
        elif line:
            question,correct,other=line.split('|')
            order=rng.randrange(2)
            options=[correct,other][::1-2*order]
            yield area,question,options,'AB'[order]

def run(path, restringida=False):
    sys.path.insert(0,str(ROOT))
    from instrucciones import parametros
    from llama_cpp import Llama
    pairs=list(cases())
    assert len(pairs)==len(set(q for _,q,_,_ in pairs))==196
    llm=Llama(model_path=str(ROOT/'qwen.gguf'),n_ctx=4096,n_threads=2,chat_format='chatml',verbose=False)
    with path.open('w',encoding='utf8') as f:
        for i,(area,q,choices,expected) in enumerate(pairs):
            messages=[dict(role='system',content='Elige la respuesta correcta. Contesta únicamente A o B.')]
            if area=='Memoria':
                fact,q=q.split(' // ')
                messages.extend([dict(role='user',content=fact),dict(role='assistant',content='Entendido.')])
            messages.append(dict(role='user',content=q+'\nA) '+choices[0]+'\nB) '+choices[1]))
            start=time.monotonic()
            settings=dict(max_tokens=5,temperature=0)
            if restringida:
                settings=parametros('Contesta únicamente A o B.\n'+messages[-1]['content'])
                assert settings
            response=llm.create_chat_completion(messages=messages,**settings)
            out=response['choices'][0]['message']['content'].strip()
            result=dict(id=i+1,area=area,choices=choices,expected=expected,output=out,ok=out==expected,
                        seconds=round(time.monotonic()-start,3),tokens=response['usage']['completion_tokens'],
                        rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            print(json.dumps(result,ensure_ascii=False),file=f,flush=True)
if __name__=='__main__':run(Path(sys.argv[1]), '--restringida' in sys.argv)
