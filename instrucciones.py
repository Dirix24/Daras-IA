"""Restricciones explícitas de salida para preguntas de elección cerrada."""
import re

def opciones(texto):
    if len(texto)>20000:return ''
    orden = re.search(
        r'(?im)(?:^|(?<=[.?！!]))\s*(?:[¿¡]?\s*)?(?:responde|contesta|devuelve|escribe)\s+'
        r'(?:solo|sólo|únicamente|exclusivamente)\s+(?:con\s+)?(?:la letra\s+)?'
        r'(A(?:\s*,\s*[B-G])*\s+(?:o|u)\s+[B-H])[.!]?\s*$', texto)
    if not orden:
        return ''
    letras = re.findall('[A-H]', orden[1].upper())
    etiquetas = re.findall(r'(?m)^\s*([A-H])[.)]\s+\S', texto)
    if letras != etiquetas or letras != list('ABCDEFGH'[:len(letras)]):
        return ''
    return ''.join(letras)

def parametros(texto):
    letras = opciones(texto)
    if not letras:
        return {}
    from llama_cpp import LlamaGrammar
    grammar = LlamaGrammar.from_string('root ::= [' + letras + ']', verbose=False)
    return dict(grammar=grammar, max_tokens=1, temperature=0)
