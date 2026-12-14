"""Ensayo de compatibilidad sin entrenar ni activar adaptadores personales."""
from contextlib import closing
import sys,tempfile
from pathlib import Path
import numpy as np
from llama_cpp import Llama
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import recursos
from entrenamiento.gguf_lora import exportar

def ensayo():
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        folder=Path(tmp)
        (folder/'qwen.gguf').hardlink_to(root/'qwen.gguf')
        dest=folder/'modelos/lora/control.gguf'
        dest.parent.mkdir(parents=True)
        weights={}
        for i in range(28):
            for part,size in [('q',1536),('v',256)]:
                prefix=f'model.layers.{i}.self_attn.{part}_proj.lora_'
                weights[prefix+'A.weight']=np.zeros((8,1536))
                weights[prefix+'B.weight']=np.zeros((size,8))
        exportar(weights,dest)
        config=recursos.autorizar(folder,dest)
        salida=[]
        for cfg in ['',config,'']:
            with closing(recursos.cargar(folder,cfg,Llama)) as model:
                assert bool(model.lora_path)==bool(cfg)
                text=model.create_chat_completion(messages=[dict(role='user',content='Cuenta del uno al tres.')],
                    temperature=0,max_tokens=8)['choices'][0]['message']['content']
                salida.append(text)
        print(salida)
        assert salida[0] and len(set(salida))==1
if __name__=='__main__':ensayo()
