from entrenamiento.adaptar import load,split
import unittest,tempfile,json
from pathlib import Path
class Data(unittest.TestCase):
    def test_consent(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'datos.jsonl'
            def line(q,yes=True):
                return json.dumps(dict(pregunta=q,respuesta='respuesta',autorizado=yes))+'\n'
            f.write_text(line('no autorizado',False)+line('alguien@example.com')+line('duplicada')*2)
            self.assertEqual(load(f),[('duplicada','respuesta')])
            f.write_text(''.join(line('ejemplo '+str(n)) for n in range(10)))
            self.assertRaises(ValueError,split,f,f)
