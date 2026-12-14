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
    candidates=[base]
    extra=folder/'modelos'/'chatml'
    if not low_power and extra.is_dir() and not extra.is_symlink():
        for path in extra.glob('*.gguf'):
            if path.is_symlink() or not path.is_file():continue
            if path.stat().st_size*1.6+2*2**30>available:continue
            with path.open('rb') as f:
                if f.read(4)==b'GGUF':candidates.append(path)
    physical=psutil.cpu_count(logical=False) or os.cpu_count() or 2
    return max(candidates,key=lambda p:p.stat().st_size if p.exists() else 0),1 if low_power else min(4,max(1,physical-1 if physical>2 else physical))
