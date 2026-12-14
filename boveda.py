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

def importar(origen,destino,password=None):
    """Importa solo en una instalación vacía. Conserva intacto el original."""
    from contextlib import closing
    origen,destino=Path(origen),Path(destino)
    if destino.exists() or destino.is_symlink():
        raise FileExistsError('Ya existe una base local. Usa una carpeta nueva.')
    if not origen.is_file() or origen.is_symlink():
        raise ValueError('Selecciona el archivo original.')
    cifrada=encrypted(origen)
    if cifrada:
        if not password:raise ValueError('Se necesita contraseña.')
        vault=Vault(origen,password)
        db=vault.db
    else:
        db=sqlite3.connect(origen.resolve().as_uri()+'?mode=ro',uri=True)
    with closing(db):
        db.execute('pragma trusted_schema=off')
        if db.execute('pragma quick_check').fetchone()!=('ok',):
            raise ValueError('Base dañada.')
        tables=dict(db.execute("select name,type from sqlite_master where type='table'"))
        if not {'chats','turns','notes','prefs'}<=tables.keys():
            raise ValueError('No se reconoce la base de escritorio.')
        if cifrada:
            payload=MAGIC+vault.salt+vault.cipher.encrypt(db.serialize())
        else:
            with closing(sqlite3.connect(':memory:')) as copia:
                db.backup(copia)
                payload=copia.serialize()
    # La reserva exclusiva evita reemplazar una base que apareció durante la lectura.
    with destino.open('xb'):pass
    try:write(destino,payload)
    except Exception:
        if destino.stat().st_size==0:destino.unlink()
        raise
