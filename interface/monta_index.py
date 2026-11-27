"""Embute a base de consulta e os metadados no modelo e grava index.html (arquivo único, abre sem servidor).

Uso: python monta_index.py [base.csv] [metadados.json] [saida.html]
Sem argumentos, usa base_consulta.csv e metadados.json desta pasta e grava index.html.
O modelo (index_modelo.html) traz no bloco "metadados-embutidos" os metadados da última versão publicada;
este script substitui esse bloco e o da base."""
import json, pathlib, re, sys
aqui = pathlib.Path(__file__).resolve().parent
base = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else aqui / 'base_consulta.csv')
meta = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else aqui / 'metadados.json')
saida = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else aqui / 'index.html')
csv = base.read_text(encoding='utf-8').lstrip('﻿')
assert '</script' not in csv.lower(), 'a base contém a sequência </script>'
m = json.loads(meta.read_text(encoding='utf-8'))
js = json.dumps(m, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
modelo = (aqui / 'index_modelo.html').read_text(encoding='utf-8')
RE_META = re.compile(r'(<script type="application/json" id="metadados-embutidos">)(.*?)(</script>)', re.S)
RE_BASE = re.compile(r'(<script type="text/csv" id="base-embutida">)(.*?)(</script>)', re.S)
assert len(RE_META.findall(modelo)) == 1 and len(RE_BASE.findall(modelo)) == 1, 'blocos de metadados ou de base ausentes no modelo'
html = RE_META.sub(lambda g: g.group(1) + js + g.group(3), modelo)
html = RE_BASE.sub(lambda g: g.group(1) + csv + g.group(3), html)
saida.write_text(html, encoding='utf-8')
print(f'gravado {saida.name}: {saida.stat().st_size / 1024:.0f} kB; {csv.count(chr(10))} linhas da base; {m["base"]["rotulo"]}; ferramenta {m["ferramenta"]["versao"]}')
