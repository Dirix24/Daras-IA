"""Elección local entre archivos ChatML autorizados. No descarga modelos."""
import os
from pathlib import Path
import psutil

def choose(folder,available=None,low_power=None):
    if available is None:available=psutil.virtual_memory().available
    if low_power is None:
        battery=psutil.sensors_battery() if hasattr(psutil,'sensors_battery') else None
        low_power=bool(battery and not battery.power_plugged and battery.percent<=25)
    base=folder/'qwen.gguf'
    candidates=[]
    if base.is_file() and base.stat().st_size*1.6+2*2**30<=available:candidates.append(base)
    extra=folder/'modelos'/'chatml'
    if extra.is_dir() and not extra.is_symlink():
        for path in extra.glob('*.gguf'):
            if path.is_symlink() or not path.is_file():continue
            if path.stat().st_size*1.6+2*2**30>available:continue
            with path.open('rb') as f:
                if f.read(4)==b'GGUF':candidates.append(path)
    physical=psutil.cpu_count(logical=False) or os.cpu_count() or 2
    if not candidates:return base,1
    best=(min if low_power else max)(candidates,key=lambda p:p.stat().st_size)
    return best,1 if low_power else min(4,max(1,physical-1 if physical>2 else physical))

def huella(path):
    import hashlib
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def cargar(folder,config,constructor):
    """Usa el modelo elegido y vuelve al original si falla la carga."""
    import json
    selected,threads=choose(folder)
    base=folder/'qwen.gguf'
    opts=dict(n_ctx=4096,n_threads=threads,verbose=False,chat_format='chatml')
    if config:
        info=json.loads(config)
        adapter=folder/'modelos'/'lora'/info['archivo']
        if (adapter.name!=info['archivo'] or adapter.suffix!='.gguf' or adapter.is_symlink()
                or adapter.parent.is_symlink() or huella(adapter)!=info['sha256']
                or huella(base)!=info['base']):
            raise ValueError('El adaptador o su base han cambiado. Desactiva LoRA en Configuración.')
        return constructor(model_path=str(base),lora_path=str(adapter),**opts)
    if selected!=base:
        try:return constructor(model_path=str(selected),**opts)
        except Exception:pass
    return constructor(model_path=str(base),**opts)

def autorizar(folder,path):
    import json
    if path.parent!=folder/'modelos'/'lora' or path.suffix!='.gguf' or path.is_symlink() or path.parent.is_symlink():
        raise ValueError('Selecciona un GGUF local dentro de modelos/lora.')
    with path.open('rb') as stream:
        if stream.read(4)!=b'GGUF':raise ValueError('Cabecera GGUF no válida.')
    return json.dumps(dict(archivo=path.name,sha256=huella(path),base=huella(folder/'qwen.gguf')))
