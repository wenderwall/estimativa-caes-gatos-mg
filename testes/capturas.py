"""Capturas de tela e minuta de exemplo usadas na documentação (docs/capturas) e no Apêndice C da dissertação.

Requer Playwright com Chromium, como a bateria de testes, e o pdftoppm (Poppler) para a imagem da primeira página da minuta.
Uso: python testes/capturas.py [pasta_de_saida]   (padrão: docs/capturas)
Para usar outro navegador baseado em Chromium, indique o executável na variável NAVEGADOR_EXECUTAVEL.

Gera:
  05_lagoa_santa_tela_inicial.png     consulta de Lagoa Santa, primeira tela em computador (1366 × 900, escala 2)
  06_belo_horizonte_celular.png       consulta de Belo Horizonte em celular (390 × 844, escala 2): duas telas lado a lado,
                                      a da identificação do município, com o aviso do período e o alerta de registro,
                                      e a das populações estimadas
  minuta_exemplo_lagoa_santa.pdf      minuta de Lagoa Santa com as premissas padrão e os campos de identificação em branco
  07_minuta_lagoa_santa_p1.png        primeira página dessa minuta, a 130 pontos por polegada"""
import io, os, pathlib, subprocess, sys
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
URL = (RAIZ / 'interface' / 'index.html').as_uri()
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / 'docs' / 'capturas'
OUT.mkdir(parents=True, exist_ok=True)
EXECUTAVEL = os.environ.get('NAVEGADOR_EXECUTAVEL') or None

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXECUTAVEL) if EXECUTAVEL else p.chromium.launch()
    print(f'{p.chromium.name} {b.version}')
    erros = []

    pg = b.new_page(viewport={'width': 1366, 'height': 900}, device_scale_factor=2)
    pg.on('pageerror', lambda e: erros.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1200)
    pg.evaluate("motor.selecionar('3137601')"); pg.wait_for_timeout(500)
    pg.evaluate('window.scrollTo(0, 0)'); pg.wait_for_timeout(200)
    pg.screenshot(path=str(OUT / '05_lagoa_santa_tela_inicial.png'))
    pg.emulate_media(media='print')
    pdf = OUT / 'minuta_exemplo_lagoa_santa.pdf'
    pg.pdf(path=str(pdf), format='A4', print_background=True, prefer_css_page_size=True)
    pg.close()

    m = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    m.on('pageerror', lambda e: erros.append(str(e)))
    m.goto(URL); m.wait_for_timeout(1200)
    m.evaluate("motor.selecionar('3106200')"); m.wait_for_timeout(500)
    telas = []
    for alvo in ('#nome-mun', '#t-pop'):
        m.evaluate(f"window.scrollTo(0, document.querySelector('{alvo}').getBoundingClientRect().top + window.scrollY - 12)")
        m.wait_for_timeout(300)
        telas.append(Image.open(io.BytesIO(m.screenshot())).convert('RGB'))
    m.close()
    # composição: as duas telas lado a lado, com moldura cinza e intervalo branco
    borda, vao = 4, 48
    w, h = telas[0].size
    comp = Image.new('RGB', (2 * (w + 2 * borda) + vao, h + 2 * borda), 'white')
    d = ImageDraw.Draw(comp)
    for i, t in enumerate(telas):
        x = i * (w + 2 * borda + vao)
        d.rectangle([x, 0, x + w + 2 * borda - 1, h + 2 * borda - 1], fill='#9aa5ab')
        comp.paste(t, (x + borda, borda))
    comp.save(OUT / '06_belo_horizonte_celular.png', optimize=True)
    b.close()

subprocess.run(['pdftoppm', '-png', '-r', '130', '-f', '1', '-l', '1', '-singlefile', str(pdf), str(OUT / '07_minuta_lagoa_santa_p1')], check=True)
if erros:
    raise SystemExit('Erros na página: ' + '; '.join(erros))
print('capturas gravadas em', OUT)
