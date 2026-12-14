"""Adjunta únicamente los modelos inventariados, licencias y documentación."""
from pathlib import Path
from importlib.metadata import distributions
import hashlib,shutil,sys,os
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]).resolve()
assert (folder/'Daras').is_file()
for line in (root/'distribucion/pesos.sha256').read_text().splitlines():
    expected,name=line.split('  ',1)
    src=root/name
    with src.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=expected:raise ValueError(name)
    dst=folder/name
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():
        try:os.link(src,dst)
        except OSError:shutil.copyfile(src,dst)
for name in ['LICENSE','distribucion/LICENSE-QWEN','docs/USO.md','THIRD_PARTY_LICENSES.md','distribucion/pesos.sha256']:
    shutil.copyfile(root/name,folder/Path(name).name)
lic=folder/'Licencias'
lic.mkdir(exist_ok=True)
for dist in distributions():
    if dist.name.lower() in ('playwright','pip','greenlet','pyee'):continue
    for part in dist.files or []:
        if not any(n in str(part).lower() for n in ('license','copying','notices.txt')):continue
        src=Path(dist.locate_file(part))
        if not src.is_file() or '..' in part.parts:continue
        dst=lic/dist.name/part
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dst)
for filename in ('LGPL-3','GPL-3','Apache-2.0'):
    shutil.copyfile('/usr/share/common-licenses/'+filename,lic/filename)
for p in folder.rglob('*'):
    if p.suffix in ('.sqlite3','.vault','.lock','.part','.jsonl') or p.name=='.env':raise RuntimeError('No distribuir: '+p.name)
