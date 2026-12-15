"""Entrenamiento LoRA opcional en una estación CUDA, solo con recursos locales."""
import argparse, json, os, re, signal, shutil
from pathlib import Path
from statistics import mean

SENSITIVE=re.compile(r'@|(?:\d[ -]?){9,}|(?:contrase[ñn]a|password|token|clave privada|secret|api[_ -]?key)\s*[:=]|(?:sk-|ghp_)[\w-]{12,}',re.I)

def load(path):
    dataset=[]
    seen=set()
    with Path(path).open(encoding='utf-8') as f:
        for line in f:
            if not line.strip():continue
            row=json.loads(line)
            if row.get('autorizado') is not True:continue
            q,a=row.get('pregunta'),row.get('respuesta')
            if not all(isinstance(s,str) and 2<=len(s.strip())<=2000 for s in (q,a)):continue
            if SENSITIVE.search(q+' '+a):continue
            norm=' '.join(q.casefold().split())
            if norm in seen:continue
            dataset.append((q.strip(),a.strip()))
            seen.add(norm)
    return dataset

def split(train,test):
    a,b=load(train),load(test)
    if len(a)<8 or len(b)<3:raise ValueError('Se requieren al menos 8 ejemplos de entrenamiento y 3 de evaluación válidos.')
    keys=lambda rows:{' '.join(q.casefold().split()) for q,_ in rows}
    if keys(a)&keys(b):raise ValueError('Se repiten preguntas entre conjuntos.')
    return a,b

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('base',type=Path)
    parser.add_argument('datos',type=Path)
    parser.add_argument('evaluacion',type=Path)
    parser.add_argument('salida',type=Path)
    parser.add_argument('--entrenar',action='store_true')
    parser.add_argument('--qlora',action='store_true')
    parser.add_argument('--fusion-experimental',action='store_true')
    args=parser.parse_args()
    if args.qlora and args.fusion_experimental:parser.error('La fusión exige el modelo base sin cuantizar.')
    train,test=split(args.datos,args.evaluacion)
    print(f'Ejemplos válidos: {len(train)}. Evaluación: {len(test)}.')
    if not args.entrenar:return
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
    os.environ['HF_HOME']=str(args.salida.parent.resolve()/'cache')
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    from peft import get_peft_model,LoraConfig,TaskType
    if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0]<8*2**30:
        raise SystemExit('Se requiere una GPU CUDA con 8 GiB libres para este perfil.')
    if not torch.cuda.is_bf16_supported():raise SystemExit('Este perfil requiere BF16.')
    if not (args.base/'config.json').is_file():raise SystemExit('Se necesitan pesos locales originales en formato Transformers.')
    if args.base.resolve() in args.salida.resolve().parents:raise SystemExit('Separa el adaptador del modelo base.')
    if shutil.disk_usage(args.salida.parent).free<2**30:raise SystemExit('Falta espacio para los checkpoints.')
    args.salida.mkdir(exist_ok=False)
    torch.manual_seed(42)
    tok=AutoTokenizer.from_pretrained(args.base,local_files_only=True,trust_remote_code=False)
    options=dict(local_files_only=True,trust_remote_code=False,use_safetensors=True,torch_dtype=torch.bfloat16)
    if args.qlora:
        from transformers import BitsAndBytesConfig
        from peft import prepare_model_for_kbit_training
        options.update(quantization_config=BitsAndBytesConfig(load_in_4bit=True,
            bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=torch.bfloat16),device_map={'':0})
    base=AutoModelForCausalLM.from_pretrained(args.base,**options)
    if args.qlora:base=prepare_model_for_kbit_training(base,use_gradient_checkpointing=False)
    else:base=base.to('cuda')
    if (base.config.model_type,base.config.num_hidden_layers,base.config.hidden_size,
        base.config.num_key_value_heads)!=( 'qwen2',28,1536,2):
        raise ValueError('Este exportador requiere Qwen2.5 1.5B.')
    if not args.qlora:from gguf_lora import exportar
    def batch(pair):
        q,a=pair
        template=tok.apply_chat_template([{'role':'user','content':q}],tokenize=False,add_generation_prompt=True)
        prefix=tok.encode(template,add_special_tokens=False)
        answer=tok.encode(a,add_special_tokens=False)+[tok.eos_token_id]
        if len(prefix)+len(answer)>768:raise ValueError('Ejemplo demasiado largo para el perfil.')
        return dict(input_ids=torch.tensor([prefix+answer],device='cuda'),
                    labels=torch.tensor([[-100]*len(prefix)+answer],device='cuda'),use_cache=False)
    def score(net):
        net.eval()
        with torch.no_grad():return mean(net(**batch(pair)).loss.item() for pair in test)
    initial=score(base)
    net=get_peft_model(base,LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,target_modules=['q_proj','v_proj']))
    optim=torch.optim.AdamW((p for p in net.parameters() if p.requires_grad),lr=1e-4)
    stopped=False
    def interrupt(*_):
        nonlocal stopped
        stopped=True
    signal.signal(signal.SIGINT,interrupt)
    results={'qlora':args.qlora,'base_loss':initial,'versions':[]}
    for epoch in range(1,4):
        net.train()
        for pair in train:
            optim.zero_grad(set_to_none=True)
            loss=net(**batch(pair)).loss
            if not torch.isfinite(loss):raise ValueError('Pérdida no finita')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.0)
            optim.step()
            if stopped or (args.salida/'DETENER').exists():
                net.save_pretrained(args.salida/'parcial',safe_serialization=True)
                return
        dest=args.salida/f'epoca-{epoch}'
        net.save_pretrained(dest,safe_serialization=True)
        from safetensors.torch import load_file
        matrices=load_file(dest/'adapter_model.safetensors',device='cpu')
        if not args.qlora:exportar({k:v.float().numpy() for k,v in matrices.items()},dest/'adaptador.gguf')
        results['versions'].append({'path':dest.name,'loss':score(net)})
        (args.salida/'metricas.json').write_text(json.dumps(results,indent=2))
    if args.fusion_experimental:
        if not results['versions'][-1]['loss']<initial:raise ValueError('Sin mejora en el conjunto reservado.')
        dest=args.salida/'fusion-experimental'
        dest.mkdir(exist_ok=False)
        merged=net.merge_and_unload(safe_merge=True)
        merged.save_pretrained(dest,safe_serialization=True)
        tok.save_pretrained(dest)
if __name__=='__main__':main()
