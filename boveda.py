"""Base SQLite en memoria con instantáneas Fernet autenticadas."""
import base64, os, sqlite3, tempfile
from pathlib import Path

MAGIC=b'DARAS-V1\0'
def key(password,salt):
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    from cryptography.fernet import Fernet
    k=Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode())
    return Fernet(base64.urlsafe_b64encode(k))

def encrypted(path):
    if not Path(path).exists():return False
    with open(path,'rb') as f:return f.read(len(MAGIC))==MAGIC

def write(path,payload):
    fd,tmp=tempfile.mkstemp(dir=Path(path).parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        Path(tmp).unlink(missing_ok=True)

class Vault:
    def __init__(self,path,password):
        self.path=Path(path)
        self.salt=os.urandom(16)
        raw=None
        if encrypted(path):
            data=self.path.read_bytes()[len(MAGIC):]
            self.salt,raw=data[:16],data[16:]
        self.cipher=key(password,self.salt)
        clear=self.cipher.decrypt(raw) if raw is not None else None
        self.db=sqlite3.connect(':memory:')
        if clear is not None:
            self.db.deserialize(clear)
            if self.db.execute('pragma integrity_check').fetchone()!=('ok',):
                raise ValueError('Archivo dañado')
        self.db.execute('pragma temp_store=memory')
    def rollback(self):
        data=self.path.read_bytes()
        if not data.startswith(MAGIC+self.salt):raise ValueError('La base ha cambiado en otra sesión.')
        self.db.deserialize(self.cipher.decrypt(data[len(MAGIC)+16:]))
        self.db.executescript('pragma foreign_keys=on; pragma secure_delete=on; pragma temp_store=memory;')
    def save(self,target=None):
        payload=MAGIC+self.salt+self.cipher.encrypt(self.db.serialize())
        if target:
            if Path(target).resolve()==self.path.resolve():raise ValueError('Elige otro archivo para el respaldo.')
            self.cipher.decrypt(payload[len(MAGIC)+16:])
        write(target or self.path,payload)
        if target and Path(target).read_bytes()!=payload:raise OSError('La copia no superó la verificación.')
    @classmethod
    def migrate(cls,path,db,password):
        if len(password)<10:raise ValueError('Usa al menos diez caracteres.')
        vault=cls.__new__(cls)
        vault.path=Path(path)
        vault.salt=os.urandom(16)
        vault.cipher=key(password,vault.salt)
        vault.db=sqlite3.connect(':memory:')
        db.backup(vault.db)
        vault.db.execute('pragma foreign_keys=on')
        vault.db.execute('pragma secure_delete=on')
        vault.db.execute('pragma temp_store=memory')
        if os.name=='nt':db.close()
        vault.save()
        return vault
