"""Entrada y salida de documentos locales. Nunca ejecutar macros ni fórmulas."""
from pathlib import Path
from html.parser import HTMLParser
from zipfile import ZipFile
from io import BytesIO
import re,csv,textwrap,os
from boveda import write

FILTER='Documentos (*.txt *.md *.csv *.json *.py *.js *.ts *.cpp *.java *.html *.css *.sql *.pdf *.docx *.epub *.png *.jpg *.jpeg *.webp *.tif *.bmp)'
FORMATS='Markdown (*.md);;Word (*.docx);;PDF (*.pdf);;Hoja de cálculo (*.xlsx);;Presentación (*.pptx);;Texto (*.txt)'

def ocr(image,folder):
    from tesserocr import PyTessBaseAPI,PSM
    if not (folder/'spa.traineddata').exists():raise ValueError('Faltan los datos OCR de español.')
    if image.width*image.height>20000000:raise ValueError('Imagen de más de 20 megapíxeles.')
    with PyTessBaseAPI(path=str(folder),lang='spa',psm=PSM.AUTO) as engine:
        engine.SetImage(image.convert('RGB'))
        return engine.GetUTF8Text().strip()

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
        self.hidden=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.hidden+=1
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.hidden=max(0,self.hidden-1)
        if tag in ('p','h1','h2','div','li'):self.parts.append('\n')
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)

def read(path,folder):
    suffix=path.suffix.lower()
    if path.stat().st_size>24_000_000:raise ValueError('Tamaño máximo de 24 MB.')
    if suffix in ('.docx','.epub'):
        with ZipFile(path) as z:
            if len(z.infolist())>3000 or sum(i.file_size for i in z.infolist())>50000000:
                raise ValueError('Documento comprimido demasiado grande.')
            if suffix=='.epub':
                reader=Page()
                for n in z.namelist():
                    if n.lower().endswith(('.xhtml','.htm','.html')):
                        reader.feed(z.read(n).decode('utf8',errors='replace'))
                text=' '.join(reader.parts)
            else:
                from docx import Document
                doc=Document(str(path))
                text='\n'.join([p.text for p in doc.paragraphs]+[' | '.join(c.text for c in r.cells) for t in doc.tables for r in t.rows])
    elif suffix=='.pdf':
        import pypdfium2 as pdf
        from pypdf import PdfReader
        pdfreader=PdfReader(path)
        results=[]
        for i,page in enumerate(pdfreader.pages[:100],1):
            value=(page.extract_text() or '').strip()
            marker=''
            if not value and i<=20:
                with pdf.PdfDocument(str(path)) as doc:
                    pg=doc[i-1]
                    txt=pg.get_textpage()
                    try:value=txt.get_text_range().strip()
                    finally:txt.close()
                    if value:
                        results.append(f'[Página {i}]\n'+value)
                        continue
                    scale=min(2.5,3000/max(pg.get_size()))
                    value=ocr(pg.render(scale=scale).to_pil(),folder)
                    marker=' · OCR'
            if value:results.append(f'[Página {i}{marker}]\n'+value)
        text='\n\n'.join(results)
        if text and (len(pdfreader.pages)>100 or len(results)<len(pdfreader.pages)):
            text+='\n[Lectura parcial. Solo texto recuperable en las primeras 100 páginas y OCR hasta la 20.]'
    elif suffix in ('.png','.jpg','.jpeg','.webp','.tif','.bmp'):
        from PIL import Image
        with Image.open(path) as image:text=ocr(image,folder)
        if text:text='[Texto OCR de la imagen. Sin análisis visual neuronal.]\n'+text
    else:text=path.read_text(encoding='utf-8-sig')
    if not text.strip():raise ValueError('No hay texto legible. No puedo interpretar esta imagen.')
    if len(text)>2000000:raise ValueError('Divide el documento en secciones de hasta dos millones de caracteres.')
    return text

def export(path,text):
    if not text.strip():raise ValueError('No hay contenido que exportar.')
    ext=path.suffix.lower()
    data=BytesIO()
    if ext in ('.md','.txt'):data.write(text.encode())
    elif ext=='.docx':
        from docx import Document
        doc=Document()
        for line in text.splitlines():
            if line.startswith('# '):doc.add_heading(line[2:],level=1)
            elif line.startswith('## '):doc.add_heading(line[3:],level=2)
            else:doc.add_paragraph(line)
        doc.save(data)
    elif ext=='.xlsx':
        from openpyxl import Workbook
        from openpyxl.utils import get_column_letter
        book=Workbook()
        sheet=book.active
        sheet.title='Contenido'
        rows=text.splitlines()
        delimiter=max(['\t','|',';',','],key=lambda t:sum(t in s for s in rows[:20]))
        for i,row in enumerate(csv.reader(rows,delimiter=delimiter),1):
            if len(row)>512:raise ValueError('Demasiadas columnas.')
            for j,value in enumerate(row,1):
                if len(value)>32767:raise ValueError('Texto demasiado largo para una celda.')
                cell=sheet.cell(i,j)
                cell.value=value
                cell.data_type='s'
                col=sheet.column_dimensions[get_column_letter(j)]
                col.width=min(70,max(col.width,len(value)+2))
        book.save(data)
    elif ext=='.pptx':
        from pptx import Presentation
        from pptx.util import Pt
        slides=Presentation()
        lines=text.splitlines()
        title=lines[0].lstrip('# ')[:60] or 'Resumen'
        rows=[s for line in lines for s in textwrap.wrap(line,width=58)]
        for n in range(0,len(rows),9):
            slide=slides.slides.add_slide(slides.slide_layouts[1])
            slide.shapes.title.text=title
            for para in slide.shapes.title.text_frame.paragraphs:para.font.size=Pt(28)
            body=slide.placeholders[1].text_frame
            body.text='\n'.join(rows[n:n+9])
            for para in body.paragraphs:
                para.font.size=Pt(16)
                para.space_after=Pt(4)
        slides.save(data)
    elif ext=='.pdf':
        from PySide6.QtGui import QTextDocument,QPdfWriter,QPageSize
        from PySide6.QtCore import QBuffer,QIODevice
        buffer=QBuffer()
        buffer.open(QIODevice.WriteOnly)
        pdf=QPdfWriter(buffer)
        pdf.setPageSize(QPageSize(QPageSize.A4))
        pdf.setResolution(96)
        doc=QTextDocument()
        if os.name=='nt':
            from PySide6.QtGui import QFont
            doc.setDefaultFont(QFont('Arial',11))
        doc.setDocumentMargin(30)
        doc.setPlainText(text)
        doc.print_(pdf)
        del pdf
        buffer.close()
        data.write(bytes(buffer.data()))
    else:raise ValueError('Formato no admitido.')
    write(path,data.getvalue())
