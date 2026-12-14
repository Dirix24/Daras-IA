"""Entrada de imagen local para modelos GGUF con proyector MTMD."""
from io import BytesIO
import base64
import psutil

def modelos(root):
    folder=root/'modelos'/'vision'
    paths=folder/'modelo.gguf',folder/'mmproj.gguf'
    if folder.is_symlink() or any(p.is_symlink() or not p.is_file() for p in paths):return None
    return paths

def preparar(path):
    from PIL import Image,ImageOps
    if path.stat().st_size>24_000_000:raise ValueError('Tamaño máximo de 24 MB.')
    with Image.open(path) as image:
        if image.width*image.height>20000000:raise ValueError('Imagen de más de 20 megapíxeles.')
        image.thumbnail((1280,1280))
        data=BytesIO()
        ImageOps.exif_transpose(image).convert('RGB').save(data,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(data.getvalue()).decode('ascii')

def responder(root,pregunta,imagen):
    from llama_cpp import Llama
    from llama_cpp.llama_chat_format import MTMDChatHandler
    import recursos
    paths=modelos(root)
    if not paths or not imagen.startswith('data:image/png;base64,'):
        raise ValueError('Faltan los recursos visuales locales.')
    if sum(p.stat().st_size for p in paths)*1.5+2**31>psutil.virtual_memory().available:
        raise MemoryError('Memoria insuficiente para visión. Usa la lectura OCR.')
    handler=MTMDChatHandler(clip_model_path=str(paths[1]),verbose=False,use_gpu=False)
    llm=Llama(model_path=str(paths[0]),chat_handler=handler,n_ctx=4096,
              n_threads=recursos.choose(root)[1],verbose=False)
    try:
        parts=[dict(type='image_url',image_url=dict(url=imagen)),dict(type='text',text=pregunta)]
        for chunk in llm.create_chat_completion(messages=[dict(role='user',content=parts)],stream=True,max_tokens=650,temperature=.2):
            yield chunk['choices'][0]['delta'].get('content','')
    finally:llm.close()
