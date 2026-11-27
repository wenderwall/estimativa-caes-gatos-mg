"""Leitura de parametros.json, compartilhada pelas rotinas.

Procura, nesta ordem: a variável de ambiente PARAMETROS; parametros.json na pasta-mãe destas rotinas;
parametros.json nesta pasta. Caminhos relativos do arquivo partem da pasta em que ele está."""
import json, os, pathlib

AQUI = pathlib.Path(__file__).resolve().parent
_CANDIDATOS = [os.environ.get('PARAMETROS'), AQUI.parent / 'parametros.json', AQUI / 'parametros.json']
ARQUIVO = next((pathlib.Path(c).resolve() for c in _CANDIDATOS if c and pathlib.Path(c).is_file()), None)
if ARQUIVO is None:
    raise SystemExit('parametros.json não encontrado: defina PARAMETROS ou coloque o arquivo na pasta do projeto.')
P = json.loads(ARQUIVO.read_text(encoding='utf-8'))

def pasta_fontes():
    """Pasta das fontes primárias: FONTES_DIR, se definida; senão, fontes.pasta do arquivo de parâmetros."""
    if os.environ.get('FONTES_DIR'):
        return os.environ['FONTES_DIR']
    p = pathlib.Path(P['fontes']['pasta'])
    return str(p if p.is_absolute() else (ARQUIVO.parent / p).resolve())

def anos_campanha():
    return list(range(P['anos']['primeiro'], P['anos']['ultimo'] + 1))

def cobertura(especie):
    """(valor, erro-padrão) da cobertura de referência, com o erro-padrão obtido do intervalo de 95%."""
    c = P['motor']['cobertura_' + especie]
    return c['valor'], (c['ic95'][1] - c['ic95'][0]) / (2 * 1.96)
