"""Recuperación local sin persistir copias de los mensajes borrados."""
import re
import heapq
from pathlib import Path
from functools import lru_cache

def terms(text):
    return set(re.findall(r'\w{3,}',text.casefold()))-set('que del con los las para por una como cuál cómo'.split())

def chunks(text,size=900):
    for i in range(0,len(text),size):
        yield text[i:i+size]

def digest(text,limit=260):
    parts=[s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+',text) if s.strip()]
    goals=[s for s in parts if re.search(r'decid|objetivo|acord|meta |prefier|recordar|corrección',s,re.I)]
    return ' '.join(dict.fromkeys(goals[:2]+parts[:1]+parts[-1:]))[:limit]

def context(store,chat,question):
    recent=list(store.run('select id,role,body from turns where chat=? order by id desc limit 10',chat))[::-1]
    words=terms(question)
    memories=[]
    seen=set()
    from conocimiento import preference,normalize
    for v, in store.run("select n.body from notes n join permisos p on p.nota=n.id where n.section='Memoria' and p.usar=1 and ?='1' order by p.relevancia desc,n.id desc",store.core.pref('memory','1')):
        key=preference(v)[0] or normalize(v)
        if key not in seen:
            memories.append(v)
            seen.add(key)
    def sources():
        for body, in store.run("select n.body from notes n left join indice i on i.nota=n.id where n.section in ('Biblioteca','Investigación') and (i.nota is null or i.nota in (select max(nota) from indice group by huella)) order by n.id desc"):
            yield from chunks(body)
        for body in store.core.older(chat,recent[0][0] if recent else 0,question):
            yield from chunks(body)
    def score(s):
        return len(words & terms(s))
    pool=heapq.nlargest(24,sources(),key=score)
    ranked=sorted(memories,key=score,reverse=True)
    return dict(messages=[(r,b) for _,r,b in recent],memory='\n'.join(ranked)[:480],
                candidates=list(dict.fromkeys(pool)),question=question[:600])

@lru_cache(maxsize=1)
def encoder(folder):
    import onnxruntime as ort
    from tokenizers import Tokenizer
    ort.disable_telemetry_events()
    tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
    tok.enable_truncation(max_length=192)
    tok.enable_padding(pad_id=1,pad_token='<pad>')
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    opts.inter_op_num_threads=1
    return tok,ort.InferenceSession(str(folder/'model_quantized.onnx'),opts,providers=['CPUExecutionProvider'])

def vectors(folder,items):
    import numpy as np
    tok,session=encoder(folder)
    out=[]
    for n in range(0,len(items),4):
        batch=tok.encode_batch(items[n:n+4])
        ids=np.asarray([b.ids for b in batch],dtype=np.int64)
        mask=np.asarray([b.attention_mask for b in batch],dtype=np.int64)
        data={'input_ids':ids,'attention_mask':mask,'token_type_ids':np.zeros_like(ids)}
        hidden=session.run(None,{k.name:data[k.name] for k in session.get_inputs()})[0]
        pooled=(hidden*mask[:,:,None]).sum(1)/mask.sum(1)[:,None]
        out.extend(pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-8))
    return np.array(out)

def recall(req,folder):
    pool=req.get('candidates',[])
    if not pool:return ''
    q=req['question']
    chosen=[s for s in pool[:2] if terms(q)&terms(s)]
    if (folder/'model_quantized.onnx').exists():
        matrix=vectors(folder,['query: '+q]+['passage: '+p for p in pool])
        scores=matrix[1:]@matrix[0]
        chosen=[pool[i] for i in scores.argsort()[::-1][:2] if scores[i]>.74]+chosen
    return '\n'.join(digest(s,380) for s in dict.fromkeys(chosen))[:950]

def fit(model,content,budget):
    tokens=model.tokenize(content.encode(),add_bos=False)
    if len(tokens)<=budget:return content
    # Extraer principio, pasajes coincidentes y final. El original se conserva.
    words=terms(content[:350]+' '+content[-350:])
    best=heapq.nlargest(3,chunks(content),key=lambda s:len(words & terms(s)))
    summary=digest('\n'.join(digest(s) for s in chunks(content,3000)),500)
    middle=model.tokenize((summary+'\n'+'\n'.join(best)).encode(),add_bos=False)
    n=(budget-64)//3
    return '\n[… extracto …]\n'.join(model.detokenize(t).decode(errors='ignore') for t in (tokens[:n],middle[:n],tokens[-n:]))
