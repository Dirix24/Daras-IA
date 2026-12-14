from pathlib import Path
import tempfile,sys,json
from PIL import Image,ImageFont,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import documentos
def run():
    phrases=['lunes de repaso','Prueba de Historia','Informe 2026','Cita a las 16:30','Calle Mayor 42','Objetivo mensual','Tema de ciencias','Lista de tareas','Lectura en español','Proyecto Atlas','Nombre y apellido','Curso de verano','Teoría musical','Unidad 304']
    with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
        for i,expected in enumerate(phrases):
            im=Image.new('RGB',(960,160),'white')
            font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',35+i%5*4)
            ImageDraw.Draw(im).text((40,38),expected,font=font,fill='black')
            p=Path(tmp)/('archivo.png' if i%2 else 'archivo.pdf')
            im.save(p)
            output=documentos.read(p,ROOT/'modelos/ocr').split('\n',1)[-1].strip()
            print(json.dumps(dict(id=197+i,kind=p.suffix,expected=expected,output=output,ok=output==expected),ensure_ascii=False),flush=True)
if __name__=='__main__':run()
