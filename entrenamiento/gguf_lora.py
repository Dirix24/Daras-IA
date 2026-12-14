"""Exportación GGUF v3 del perfil Qwen2.5 1.5B Q/V entrenado por adaptar.py."""
import re
from struct import pack
import numpy as np

def string(value):
    raw=value.encode('utf8')
    return pack('<Q',len(raw))+raw

def exportar(weights,output,alpha=16):
    tensors={}
    for key,matrix in weights.items():
        match=re.fullmatch(r'(?:base_model\.model\.)?model\.layers\.(\d+)\.self_attn\.([qv])_proj\.lora_([AB])(?:\.default)?\.weight',key)
        if not match:raise ValueError('Tensor incompatible: '+key)
        layer,part,side=match.groups()
        shape=(8,1536) if side=='A' else (1536 if part=='q' else 256,8)
        name=f'blk.{int(layer)}.attn_{part}.weight.lora_{side.lower()}'
        array=np.ascontiguousarray(matrix,dtype='<f4')
        if int(layer)>=28 or name in tensors or array.shape!=shape or not np.isfinite(array).all():
            raise ValueError('Pesos incompatibles con Qwen2.5 1.5B: '+key)
        tensors[name]=array
    if len(tensors)!=112:raise ValueError('Faltan matrices de las 28 capas.')
    header=bytearray(pack('<4sIQQ',b'GGUF',3,len(tensors),4))
    for key,value in [('general.architecture','qwen2'),('general.type','adapter'),('adapter.type','lora')]:
        header+=string(key)+pack('<I',8)+string(value)
    header+=string('adapter.lora.alpha')+pack('<If',6,alpha)
    offset=0
    for name,array in tensors.items():
        header+=string(name)+pack('<IQQIQ',2,*array.shape[::-1],0,offset)
        offset+=array.nbytes
    with output.open('xb') as f:
        f.write(header)
        f.write(bytes(-len(header)%32))
        for array in tensors.values():f.write(array.tobytes())
