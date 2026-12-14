"""200 preguntas independientes, sin historial, sin herramientas ni ejemplos."""
import json, time, resource, sys
from pathlib import Path
from llama_cpp import Llama
root=Path(__file__).resolve().parents[1]
llm=Llama(model_path=str(root/'qwen.gguf'),n_ctx=4096,n_threads=2,chat_format='chatml',verbose=False)
tests=[]
for i in range(1,41):
    tests.extend([(f'{i}+{2*i+1}',3*i+1),(f'{100-i}-{i}',100-2*i),(f'{i} × {i%9+2}',i*(i%9+2)),(f'{i*7} dividido entre 7',i),(f'¿Cuál es mayor, {101-i} o {i+20}?',101-i)])
with open(sys.argv[1],'w') as f:
    for q,expected in tests:
        start=time.monotonic()
        result=llm.create_chat_completion(messages=[dict(role='system',content='Responde solo con el número entero.'),dict(role='user',content=q)],temperature=0,max_tokens=8)
        out=result['choices'][0]['message']['content'].strip()
        print(json.dumps(dict(question=q,expected=expected,output=out,correct=out==str(expected),seconds=round(time.monotonic()-start,3),tokens=result['usage']['completion_tokens'],rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),ensure_ascii=False),file=f,flush=True)
