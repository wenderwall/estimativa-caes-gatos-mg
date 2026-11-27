"""Testes funcionais automatizados e conferência numérica da interface (index.html).

Requer Playwright com Chromium (pip install -r requirements-testes.txt; python -m playwright install chromium).
Uso: python testes/teste_completo.py [pasta_de_saida]
Para usar outro navegador baseado em Chromium, indique o executável na variável NAVEGADOR_EXECUTAVEL
(por exemplo, NAVEGADOR_EXECUTAVEL=/usr/bin/google-chrome).
Grava resultado_testes.json, capturas de tela e PDFs da minuta na pasta de saída (padrão: testes/saida).
O resultado, com data, navegador, versões e soma SHA-256 da interface testada, é copiado para testes/resultado_testes.json."""
import functools, hashlib, http.server, json, os, pathlib, platform, re, shutil, subprocess, sys, tempfile, threading, unicodedata
from datetime import datetime, timezone
from importlib.metadata import version as versao_pacote
import pandas as pd
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
INTERFACE, DADOS = RAIZ / 'interface', RAIZ / 'dados'
URL = (INTERFACE / 'index.html').as_uri()
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / 'testes' / 'saida'
OUT.mkdir(parents=True, exist_ok=True)
base = pd.read_csv(INTERFACE / 'base_consulta.csv', dtype={'cod6': str, 'cod7': str})
mestre = pd.read_csv(DADOS / 'base_mestre_corrigida.csv', dtype={'cod6': str})
META = json.loads((INTERFACE / 'metadados.json').read_text(encoding='utf-8'))
R = []
INICIO = datetime.now(timezone.utc)
NAVEGADOR = ''
EXECUTAVEL = os.environ.get('NAVEGADOR_EXECUTAVEL') or None


def reg(nome, ok, det=''):
    R.append((nome, bool(ok), det))
    print(('OK    ' if ok else 'FALHA ') + nome + (' | ' + det if det else ''))


num = lambda s: float(s.replace('.', '').replace(',', '.').replace('−', '-'))
sem_tags = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()


def anos_bh(texto, ambas):
    """Mesma regra da interface: as duas planilhas de Belo Horizonte de 2026 levam letra só quando ambas são citadas."""
    return texto.replace('{BH_CENSO}', '2026a' if ambas else '2026').replace('{BH_CAMP}', '2026b' if ambas else '2026')


def cita_campanhas(cod7):
    return any('{BH_CAMP}' in (a.get('referencia') or '') for a in META['alertas'].get(cod7, []))


def pdf_texto(caminho):
    t = subprocess.run(['pdftotext', '-layout', str(caminho), '-'], capture_output=True, text=True).stdout
    return [x for x in t.split('\f') if x.strip()]


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def servidor(pasta):
    h = functools.partial(Silencioso, directory=str(pasta))
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


META_UTEIS = '264'  # dias de funcionamento por ano no padrão da interface

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXECUTAVEL) if EXECUTAVEL else p.chromium.launch()
    NAVEGADOR = f'{p.chromium.name} {b.version}'
    pg = b.new_page(viewport={'width': 1366, 'height': 900})
    erros = []
    pg.on('pageerror', lambda e: erros.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: erros.append(m.text) if m.type == 'error' else None)
    pg.on('request', lambda r: erros.append('requisição externa: ' + r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
    pg.goto(URL); pg.wait_for_timeout(1200)

    # 1. carga e testes de aceitação
    reg('Carga da base embutida (853 municípios)', '853 municípios' in pg.inner_text('#estado-base'), pg.inner_text('#estado-base'))
    T = pg.evaluate('motor.estado.testes')
    reg('Testes de aceitação sem falha', all(t['sit'] != 'falha' for t in T), '; '.join(f"{t['teste']}: {t['sit']}" for t in T))
    reg('Porte recalculado coincide nos municípios com população', re.search(r'em (\d+) de \1 municípios', pg.text_content('#conf-porte')) is not None, pg.text_content('#conf-porte'))

    # 2. metadados: textos que dependem da base vêm dos parâmetros
    c = META['confrontos']
    ress = pg.inner_text('#lista-ressalvas')
    esperado_ress = f"ficaram de {c['caes']['min_abs']}% a {c['caes']['max_abs']}% abaixo dos levantamentos para cães e de {c['gatos']['min_abs']}% a {c['gatos']['max_abs']}% abaixo para gatos"
    reg('Ressalvas derivadas dos metadados (confrontos e anos de referência)', esperado_ress in ress and f"a média das campanhas {META['anos']['referencia_texto']}" in ress, ress[:220])
    nota = pg.text_content('#nota-cobertura')
    reg('Nota das coberturas derivada dos metadados', f"de {c['caes']['razao_min']}% a {c['caes']['razao_max']}% para cães e de {c['gatos']['razao_min']}% a {c['gatos']['razao_max']}% para gatos" in nota, nota)
    rod = pg.inner_text('footer')
    reg('Rodapé com versão da base, versão da ferramenta e licenças propostas', all(x in rod for x in (META['base']['rotulo'], f"Ferramenta versão {META['ferramenta']['versao']}", f"Licenças {META['ferramenta']['licenca_situacao']}", 'MIT', 'CC BY 4.0')) and 'código aberto' not in rod, rod.replace('\n', ' | ')[:240])

    # 3. nomes próprios contra a grafia das planilhas estaduais (divergências esperadas e só elas)
    est = mestre.dropna(subset=['municipio_est']).drop_duplicates('cod6').set_index('cod6').municipio_est
    nomes = pg.evaluate('Object.fromEntries(motor.estado.linhas.map(o => [o.cod6, o.nome]))')
    norm = lambda s: unicodedata.normalize('NFC', s).strip()
    comuns = [k for k in nomes if k in est.index]
    difs = {(k, nomes[k], est[k]) for k in comuns if norm(nomes[k]) != norm(est[k])}
    # Estrela do Indaiá, lida desde a versão 2.2.0 (código de seis dígitos), traz acento a mais na planilha estadual
    esperadas = {('310890', 'Brazópolis', 'Brasópolis'), ('312470', 'Estrela do Indaiá', 'Estrela do Indaíá'),
                 ('313370', 'Itatiaiuçu', 'Itatiauçu'), ('314545', "Olhos-d'Água", "Olhos d'Água"),
                 ('316250', 'São João del Rei', 'São João Del Rei')}
    reg('Nomes iguais aos das planilhas estaduais, salvo as 5 diferenças de grafia conhecidas', difs == esperadas,
        f'{len(comuns) - len(difs)} de {len(comuns)} iguais; divergências: {sorted(difs)}')

    # 4. busca e seleção
    pg.click('#busca'); pg.fill('#busca', 'tres pontas'); pg.wait_for_timeout(150)
    primeira = pg.inner_text('#lista-mun li >> nth=0')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    reg('Busca sem acentos e seleção por Enter', pg.inner_text('#nome-mun') == 'Três Pontas', f'primeira opção: {primeira!r}')
    # Desde a versão 2.2.0, Três Pontas (código de seis dígitos nas planilhas estaduais) tem população, porte e
    # registro felino próprios
    reg('Três Pontas: população (55.255) e porte (Canil 2) da planilha estadual', '55.255' in pg.inner_text('#id-pop') and 'Canil 2' in pg.inner_text('#indicadores'),
        pg.inner_text('#id-pop'))
    reg('Três Pontas: gatos pelo registro municipal, sem razão de apoio', pg.inner_text('#id-origem').strip() == 'registro municipal de gatos vacinados'
        and 'razão de apoio' not in pg.inner_text('#lista-ressalvas') and 'RAZÃO DE APOIO' not in pg.inner_text('#ficha-pop'), pg.inner_text('#id-origem'))
    pg.fill('#busca', '3137601'); pg.wait_for_timeout(150); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    reg('Busca pelo código do IBGE', pg.inner_text('#nome-mun') == 'Lagoa Santa')
    prem = pg.inner_text('#lista-premissas')
    notaU = pg.inner_text('#nota-capacidade')
    reg('Unidades fixas de castração equivalentes: premissas, rótulo e nota', all(x in prem for x in ('Capacidade da unidade fixa (cirurgias por dia)', 'Dias de funcionamento no ano')) and 'Permanência hipotética' not in prem
        and 'Unidades fixas de castração equivalentes' in pg.inner_text('#ficha-cen') and notaU.startswith('Carga cirúrgica nominal') and '(6.336 cirurgias anuais)' in notaU and 'Não dimensiona estruturas nem vagas' in notaU, notaU[:200])
    av = pg.inner_text('#aviso-periodo')
    reg('Aviso do período de referência na tela', f"campanhas antirrábicas {META['anos']['referencia_texto']}" in av and 'não constituem projeção para o ano corrente' in av, av)
    pg.screenshot(path=str(OUT / '01_lagoa_santa_desktop.png'), full_page=True)

    # 5. valores exibidos x motor x base, em todos os municípios
    falhas, falhas_alerta, falhas_instavel, com_instavel = [], [], [], {'caes': [], 'gatos': []}
    chaves = ['caes', 'gatos', 'total', 'meta', 'unid']
    texto_faixa = 'els => els.map(e => Array.from(e.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join("").trim())'
    for cod7 in base.cod7:
        pg.evaluate(f"motor.selecionar('{cod7}')")
        val = pg.eval_on_selector_all('#ficha-pop .valor-est, #ficha-cen .valor-est', 'els => els.map(e => e.textContent)')
        faixas = pg.eval_on_selector_all('#ficha-pop .faixa-est, #ficha-cen .faixa-est', texto_faixa)
        r = pg.evaluate('motor.estado.res')
        casas = [0, 0, 0, 0, 2 if r['unid']['med'] < 10 else 1]
        ok = all(abs(num(e) - round(r[k]['med'], cc)) < 1e-6 for e, k, cc in zip(val, chaves, casas))
        lim = [tuple(num(x) for x in f.split(' a ')) for f in faixas]
        ok2 = all(abs(l[0] - round(r[k]['p025'], cc)) < 1e-6 and abs(l[1] - round(r[k]['p975'], cc)) < 1e-6 for l, k, cc in zip(lim, chaves, casas))
        m = base[base.cod7 == cod7].iloc[0]
        ok3 = (abs(r['caes']['med'] / m.pop_caes_med - 1) <= 0.015 and abs(r['gatos']['med'] / m.pop_gatos_med - 1) <= 0.015
               and abs(r['unid']['med'] - m.unid_castracao_equiv_med) <= 0.015 * m.unid_castracao_equiv_med + 0.0005)
        if not (ok and ok2 and ok3):
            falhas.append(cod7)
        # alertas de registro: visíveis só nos municípios com alerta, com o texto dos metadados
        al = META['alertas'].get(cod7, [])
        itens = pg.eval_on_selector_all('#lista-alertas li', 'els => els.map(e => e.textContent)')
        esperados = [f"{a['especie'][:1].upper() + a['especie'][1:]}: {anos_bh(a['texto'], cita_campanhas(cod7))}" for a in al]
        if pg.is_visible('#alertas') != bool(al) or (al and itens != esperados):
            falhas_alerta.append(cod7)
        # extremo inferior instável: sinal onde o intervalo de 95% é mais largo que a mediana, e só nas populações
        inst = [k for k in ('caes', 'gatos', 'total') if r[k]['p975'] - r[k]['p025'] > r[k]['med']]
        for k in inst:
            if k in com_instavel:
                com_instavel[k].append(cod7)
        n_pop = pg.eval_on_selector_all('#ficha-pop .instavel', 'els => els.length')
        n_cen = pg.eval_on_selector_all('#ficha-cen .instavel', 'els => els.length')
        if n_pop != len(inst) or n_cen:
            falhas_instavel.append(cod7)
    reg(f'Valores exibidos iguais aos do motor; medianas de cães e gatos a até 1,5% da base, e das unidades fixas, gravadas com três casas, a até 1,5% mais 0,0005 unidade, nos {len(base)} municípios', not falhas, f'falhas: {falhas[:5]}')
    reg(f"Alertas de registro exibidos nos {len(META['alertas'])} municípios com alerta, e só neles", not falhas_alerta, f'falhas: {falhas_alerta[:5]}')
    n_c, n_g = len(com_instavel['caes']), len(com_instavel['gatos'])
    reg(f'Sinal de extremo inferior instável onde o intervalo excede a mediana ({n_c} municípios para cães e {n_g} para gatos), e só neles', not falhas_instavel and n_c > 0 and n_g > 0, f'falhas: {falhas_instavel[:5]}')

    # 6. premissas
    pg.evaluate("motor.selecionar('3137601')"); pg.wait_for_timeout(200)
    antes = pg.evaluate('motor.estado.res.caes.med')
    pg.fill('#n-cobC', '0.67'); pg.dispatch_event('#n-cobC', 'change'); pg.wait_for_timeout(400)
    depois = pg.evaluate('motor.estado.res.caes.med')
    reg('Cobertura canina altera a estimativa na proporção esperada', abs(depois / antes - 0.855 / 0.67) < 0.01, f'razão {depois / antes:.4f} (esperada {0.855 / 0.67:.4f})')
    reg('Aviso de premissas alteradas', 'alteradas' in pg.inner_text('#estado-premissas'))
    reg('Minuta registra a premissa alterada', 'cobertura canina de 0,670 (padrão 0,855)' in pg.inner_text('#doc'))
    pg.fill('#n-cobG', '0.37'); pg.dispatch_event('#n-cobG', 'change'); pg.wait_for_timeout(400)
    g37 = pg.evaluate('motor.estado.res.gatos.med')
    reg('Cobertura felina abaixo de 0,40 tem efeito', abs(g37 / 954.4 - 0.673 / 0.37) < 0.03, f'razão {g37 / 954.4:.3f} (esperada {0.673 / 0.37:.3f})')
    pg.click('#restaurar'); pg.wait_for_timeout(400)
    reg('Restaurar premissas padrão', pg.inner_text('#estado-premissas') == 'Premissas padrão.' and abs(pg.evaluate('motor.estado.res.caes.med') - antes) < 1e-9)
    u0 = pg.evaluate('motor.estado.res.unid.med')
    pg.fill('#n-cap', '12'); pg.dispatch_event('#n-cap', 'change'); pg.wait_for_timeout(400)
    u12 = pg.evaluate('motor.estado.res.unid.med')
    pg.fill('#n-uteis', '220'); pg.dispatch_event('#n-uteis', 'change'); pg.wait_for_timeout(400)
    u220 = pg.evaluate('motor.estado.res.unid.med')
    d_ = re.sub(r'\s+', ' ', pg.inner_text('#doc'))
    reg('Capacidade diária e dias de funcionamento alteram as unidades fixas na razão inversa, registrada na minuta',
        abs(u12 / u0 - 2) < 1e-9 and abs(u220 / u0 - 6336 / 2640) < 1e-9 and 'capacidade da unidade fixa (cirurgias por dia) de 12 (padrão 24)' in d_ and 'dias de funcionamento no ano de 220 (padrão 264)' in d_
        and '12 cirurgias por dia em 220 dias de funcionamento por ano' in d_, f'{u0:.4f} → {u12:.4f} → {u220:.4f}')
    pg.click('#restaurar'); pg.wait_for_timeout(400)

    # 6b. cruzamento com a análise em Stata (versão 6). Valores de referência: sessão 11,
    #     resultados/sensibilidade_municipios.csv (medianas; cenário 1, coberturas de referência; 3, cobertura canina
    #     de 0,67; 5, cobertura felina de 0,37, com piso de 0,10, o da interface). Os três primeiros municípios são os
    #     de código de seis dígitos nas planilhas estaduais, com registro felino próprio desde a versão 2.2.0.
    STATA = {'3119500': ('Coronel Murta', {'s1': 392.821, 's3': 392.821, 's5': 714.444}),
             '3124708': ('Estrela do Indaiá', {'s1': 310.149, 's3': 310.149, 's5': 563.452}),
             '3169406': ('Três Pontas', {'s1': 2091.481, 's3': 2091.481, 's5': 3802.168}),
             '3151800': ('Poços de Caldas', {'s1': 6906.966, 's3': 6906.966, 's5': 12564.294})}
    STATA_CIR_TP = {'s1': 2103.630, 's5': 2360.617}   # Três Pontas, cenário de 15%
    res = pg.evaluate("""cods => { const P = motor.PADRAO, out = {};
        for (const c of cods) { const m = motor.estado.porCod.get(c);
          const r1 = motor.simular(m, P), r3 = motor.simular(m, { ...P, cobC: 0.67 }), r5 = motor.simular(m, { ...P, cobG: 0.37 });
          out[c] = { apoio: r1.apoio, g1: r1.gatos.med, g3: r3.gatos.med, g5: r5.gatos.med, m1: r1.meta.med, m5: r5.meta.med }; }
        return out; }""", list(STATA))
    reg('Nenhum município depende da razão de apoio, e a cobertura canina não altera os gatos com registro próprio',
        not any(res[c]['apoio'] for c in STATA) and pg.evaluate("motor.estado.linhas.filter(o => o.gatos_origem !== 'dado_municipal').length") == 0
        and all(abs(res[c]['g3'] / res[c]['g1'] - 1) < 1e-12 for c in STATA), '; '.join(f"{STATA[c][0]}: {res[c]['g1']:.0f}" for c in STATA))
    desv = {f"{STATA[c][0]} {k}": res[c]['g' + k[1]] / v - 1 for c in STATA for k, v in STATA[c][1].items()}
    desv.update({f'Três Pontas, cirurgias {k}': res['3169406']['m' + k[1]] / v - 1 for k, v in STATA_CIR_TP.items()})
    reg('Cruzamento com a análise em Stata (sessão 11, cenários 1, 3 e 5): medianas felinas de Coronel Murta, Estrela do Indaiá, Três Pontas e Poços de Caldas, e cirurgias de Três Pontas, a até 1,5%',
        all(abs(x) <= 0.015 for x in desv.values()), 'maior afastamento: ' + max(((k, f'{100 * x:+.2f}%') for k, x in desv.items()), key=lambda t: abs(float(t[1][:-1])))[0] + ' ' + max((f'{100 * x:+.2f}%' for x in desv.values()), key=lambda t: abs(float(t[:-1]))))
    # 6c. razão de apoio, recurso de reserva para um ano em que algum município fique sem registro felino:
    #     exercida num registro fictício (Três Pontas marcado como sem registro felino), depois restaurado.
    fic = pg.evaluate("""() => { const P = motor.PADRAO, m0 = motor.estado.porCod.get('3169406'), m = { ...m0, gatos_origem: 'razao_apoio' };
        const r1 = motor.simular(m, P), r3 = motor.simular(m, { ...P, cobC: 0.67 }), r5 = motor.simular(m, { ...P, cobG: 0.37 });
        return { apoio: r1.apoio, fa: r1.razaoApoio, g1: r1.gatos.med, g3: r3.gatos.med, g5: r5.gatos.med }; }""")
    reg('Razão de apoio (reserva, registro fictício): 0,223 gato por cão; a cobertura felina de 0,37 multiplica os gatos por 0,673/0,37, e a canina de 0,67 praticamente não os altera',
        fic['apoio'] and abs(fic['fa'] - META['imputacao']['razao_apoio_padrao']) < 1e-12 and abs(fic['g5'] / fic['g1'] - 0.673 / 0.37) < 1e-9 and abs(fic['g3'] / fic['g1'] - 1) < 0.005,
        f"{fic['g1']:.0f} → {fic['g5']:.0f} (felina 0,37) e {fic['g3']:.0f} (canina 0,67); razão {fic['fa']:.6f}")
    pg.evaluate("""() => { const m0 = motor.estado.porCod.get('3169406'); motor.estado.porCod.set('3169406', { ...m0, gatos_origem: 'razao_apoio' });
        motor.selecionar('3169406'); motor.estado.porCod.set('3169406', m0); }"""); pg.wait_for_timeout(200)
    pg.fill('#n-cobG', '0.37'); pg.dispatch_event('#n-cobG', 'change'); pg.wait_for_timeout(400)
    ress = pg.inner_text('#lista-ressalvas'); d_ = re.sub(r'\s+', ' ', pg.inner_text('#doc'))
    reg('Razão de apoio (reserva, registro fictício) com cobertura felina de 0,37: tela e minuta exibem a razão aplicada (0,406 gato por cão)',
        '0,406 gato por cão nas coberturas adotadas' in ress and 'razão de apoio de 0,406 gato por cão' in d_ and '(0,855 ÷ 0,370)' in d_, ress[-160:])
    pg.click('#restaurar'); pg.wait_for_timeout(400)
    pg.evaluate("motor.selecionar('3137601')"); pg.wait_for_timeout(200)
    reg('Registro fictício descartado: Três Pontas volta ao registro municipal de gatos',
        pg.evaluate("motor.estado.porCod.get('3169406').gatos_origem") == 'dado_municipal' and pg.inner_text('#nome-mun') == 'Lagoa Santa')

    # 7. vocabulário
    texto = pg.inner_text('body')
    proib = []
    for pad, exc in [(r'validad[oa]s?', None), (r'recomendad[oa]s?', None), (r'limite inferior', None), (r'intervalo de confiança', None),
                     (r'credibilidade', None), (r'necessári[oa]s?', r'não equivale ao quantitativo necessário'), (r'\bvagas?\b', r'nem vagas')]:
        for mm in re.finditer(pad, texto, flags=re.I):
            trecho = texto[max(0, mm.start() - 60): mm.end() + 10]
            if exc and re.search(exc, trecho, flags=re.I):
                continue
            proib.append(trecho.replace('\n', ' '))
    reg('Vocabulário vedado ausente (salvo as negações previstas)', not proib, str(proib[:5]))
    reg('Selo felino condicionado à cobertura adotada, sem qualificação de estimativa conservadora', 'ESTIMATIVA CONDICIONADA À COBERTURA ADOTADA' in texto and 'CONSERVADORA' not in texto.upper())
    reg('Nomenclatura "intervalo de 95% (simulação)"', 'intervalo de 95% (simulação)' in texto)
    reg('Versão revisada: rótulo e aviso sobre revisão e assinatura', 'Versão revisada para assinatura' in texto and 'não substitui a revisão técnica' in texto)

    # 8. minuta
    pg.fill('#f-cab1', 'INSTITUIÇÃO DE TESTE'); pg.fill('#f-autos', '0000000-00.2026.8.13.0000'); pg.fill('#f-nome', 'Nome do Analista')
    pg.fill('#f-fund', ''); pg.wait_for_timeout(200)
    doc = pg.inner_text('#doc'); doc1 = re.sub(r'\s+', ' ', doc)
    reg('Minuta reflete os campos digitados', 'INSTITUIÇÃO DE TESTE' in doc and '0000000-00.2026.8.13.0000' in doc and 'Nome do Analista' in doc)
    reg('Fundamentação vazia volta ao marcador', '[FUNDAMENTAÇÃO NORMATIVA A INSERIR PELO ANALISTA]' in doc)
    secoes = ['1 Objeto', '2 Fundamentação normativa', '3 Dados e fontes', '4 Método', '5 Resultados', '6 Cenários e indicadores',
              '7 Comparação com referências normativas', '8 Ressalvas', '9 Referências', '10 Fecho']
    reg('Minuta com as dez seções', all(s_ in doc for s_ in secoes), str([s_ for s_ in secoes if s_ not in doc]))
    refs = [anos_bh(sem_tags(x), False) for x in META['textos']['referencias_minuta']]
    faltam = [x[:40] for x in refs if x not in doc1]
    reg(f'Minuta traz as {len(refs)} referências, cada uma por inteiro', not faltam, f'ausentes: {faltam}')
    reg('Minuta registra a versão da ferramenta, sem afirmar licença', f"versão {META['ferramenta']['versao']}." in doc1 and 'código aberto' not in doc1)
    reg('Minuta descreve as unidades fixas equivalentes como carga nominal, com capacidade e calendário', 'unidades fixas de castração equivalentes' in doc1 and f"24 cirurgias por dia em {META_UTEIS} dias de funcionamento por ano" in doc1
        and 'não dimensionam estruturas nem vagas' in doc1 and 'índice convencional' not in doc1 and 'permanência hipotética' not in doc1)
    reg('Minuta registra o período de referência e a ausência de projeção', f"campanhas {META['anos']['referencia_texto']}: representam a média desse período e não constituem projeção para o ano corrente" in doc1)
    reg('Minuta marca o extremo inferior instável e explica o sinal (gatos de Lagoa Santa)', '3137601' in com_instavel['gatos'] and '† Extremo inferior instável' in doc1 and doc1.count(' †') >= 1)
    reg('Planilha municipal de Belo Horizonte citada sem letra de ano quando é a única de 2026', 'Belo Horizonte, 2026)' in doc1 and '2026a' not in doc1 and '2026b' not in doc1 and '{BH_' not in doc1)
    xss = '<img src=x onerror="window.__xss=1">'
    pg.fill('#f-solicitante', xss); pg.wait_for_timeout(200)
    reg('Campos livres não executam código (escape de HTML)', pg.evaluate('window.__xss === undefined') and xss in pg.inner_text('#doc'))
    pg.fill('#f-solicitante', 'Promotoria de Justiça de teste')
    png = OUT / 'brasao_teste.png'
    pg.screenshot(path=str(png), clip={'x': 0, 'y': 0, 'width': 60, 'height': 60})
    pg.set_input_files('#arquivo-brasao', str(png)); pg.wait_for_timeout(400)
    reg('Brasão carregado só na memória (imagem em data URL)', pg.evaluate("document.querySelector('#doc .cab-inst img')?.src.startsWith('data:image/') === true"))
    pg.emulate_media(media='print'); pdf1 = OUT / 'minuta_lagoa_santa.pdf'
    pg.pdf(path=str(pdf1), format='A4', print_background=True, prefer_css_page_size=True); pg.emulate_media(media='screen')
    pg.check('#f-final'); pg.wait_for_timeout(200)
    pg.emulate_media(media='print'); pdf2 = OUT / 'minuta_lagoa_santa_revisada.pdf'
    pg.pdf(path=str(pdf2), format='A4', prefer_css_page_size=True); pg.emulate_media(media='screen'); pg.uncheck('#f-final')
    p1, p2 = pdf_texto(pdf1), pdf_texto(pdf2)
    reg('Impressão: marca MINUTA em todas as páginas', all('MINUTA' in x.replace(' ', '') for x in p1), f'{len(p1)} páginas')
    reg('Impressão: numeração "Página X de Y" em todas as páginas', all(f'Página {i + 1} de {len(p1)}' in x for i, x in enumerate(p1)))
    reg('Impressão: versão revisada sem a marca', not any('MINUTA' in x.replace(' ', '') for x in p2))
    reg('Impressão: só a minuta (sem controles da tela)', not any(k in ''.join(p1) for k in ('Premissas', 'Conferência da implementação', 'Carregar base de dados')))
    pag_assin = [i for i, x in enumerate(p1) if 'Nome do Analista' in x]
    reg('Impressão: fecho e assinatura na mesma página', len(pag_assin) == 1 and '10 Fecho' in p1[pag_assin[0]], f'página da assinatura: {pag_assin}')

    # 8b. alertas de registro na minuta
    pg.evaluate("motor.selecionar('3106200')"); pg.wait_for_timeout(300)
    dbh = re.sub(r'\s+', ' ', pg.inner_text('#doc'))
    i_censo, i_camp = dbh.find('Censo animal: Belo Horizonte, 2007 a 2025. Belo Horizonte: SMSA, 2026a.'), dbh.find('Campanhas de vacinação raiva animal: Belo Horizonte, 1994 a 2024. Belo Horizonte: SMSA, 2026b.')
    reg('Belo Horizonte: alerta nas ressalvas da minuta, referência acrescentada e letras de ano na ordem da lista', 'Alerta de registro (cães e gatos)' in dbh and '(Belo Horizonte, 2026b; Minas Gerais, 2025)' in dbh
        and 'Belo Horizonte, 2026a)' in dbh and 0 <= i_censo < i_camp and '{BH_' not in dbh, f'posições: {i_censo}, {i_camp}')
    pg.evaluate("motor.selecionar('3148004')"); pg.wait_for_timeout(300)
    dpm = re.sub(r'\s+', ' ', pg.inner_text('#doc'))
    i_rh, i_ro = dpm.find('RHODE, L. E.; WAGNER'), dpm.find('ROCHA, F. Patos de Minas tem mais de 44 mil cães e gatos domiciliados')
    reg('Patos de Minas: alerta felino nas ressalvas da minuta e fonte municipal na lista de referências, em ordem alfabética', 'Alerta de registro (gatos)' in dpm and 0 <= i_rh < i_ro, f'posições: {i_rh}, {i_ro}')
    pg.evaluate("motor.selecionar('3113701')"); pg.wait_for_timeout(300)
    dcc = re.sub(r'\s+', ' ', pg.inner_text('#doc'))
    reg('Divergência entre as fontes sem mecanismo identificado: alerta com a variação da média (Carlos Chagas, 2018)', 'Alerta de registro (cães): Em 2018, o número de cães vacinados da fonte federal (6.688)' in dcc and 'variaria +6,8%' in dcc)
    pg.evaluate("motor.selecionar('3137601')"); pg.wait_for_timeout(300)

    # 9. celular
    m = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    m.goto(URL); m.wait_for_timeout(900); m.evaluate("motor.selecionar('3106200')"); m.wait_for_timeout(400)
    larg = m.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
    reg('Celular (390 px): sem rolagem horizontal da página', larg[0] <= larg[1], str(larg))
    m.screenshot(path=str(OUT / '02_belo_horizonte_celular.png'), full_page=True); m.close()

    # 10. carga por arquivo e base inválida (modelo sem base)
    q = b.new_page(); q.goto((INTERFACE / 'index_modelo.html').as_uri()); q.wait_for_timeout(500)
    reg('Modelo sem base: convite para carregar', 'Carregue a base de dados' in q.inner_text('#vazio') and q.is_disabled('#busca'))
    q.set_input_files('#arquivo-base', str(INTERFACE / 'base_consulta.csv')); q.wait_for_timeout(1200)
    reg('Carga por arquivo escolhido', '853 municípios' in q.inner_text('#estado-base') and 'base_consulta.csv' in q.inner_text('#versao-base'))
    ruim = OUT / 'base_invalida.csv'; ruim.write_text('a,b\n1,2\n', encoding='utf-8')
    q.set_input_files('#arquivo-base', str(ruim)); q.wait_for_timeout(500)
    reg('Base inválida: mensagem de erro e base anterior preservada', 'Não foi possível ler a base' in q.inner_text('#estado-base') and q.evaluate('motor.estado.linhas.length') == 853)
    q.close()

    # 11. servidor HTTP: o modelo lê metadados.json e base_consulta.csv da mesma pasta
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy2(INTERFACE / 'index_modelo.html', tmp / 'index_modelo.html'); shutil.copy2(INTERFACE / 'base_consulta.csv', tmp / 'base_consulta.csv')
        mm = json.loads(json.dumps(META)); mm['base']['rotulo'] = 'Base servida para teste'
        (tmp / 'metadados.json').write_text(json.dumps(mm, ensure_ascii=False), encoding='utf-8')
        srv = servidor(tmp)
        h = b.new_page(); h.goto(f'http://127.0.0.1:{srv.server_address[1]}/index_modelo.html'); h.wait_for_timeout(1500)
        reg('Servidor HTTP: modelo lê metadados.json e base_consulta.csv', 'lida de base_consulta.csv' in h.inner_text('#estado-base') and 'Base servida para teste' in h.inner_text('footer'), h.inner_text('#estado-base'))
        h.close()
        # o arquivo pronto, servido na mesma pasta, usa a base e os metadados embutidos e não consulta os arquivos externos
        shutil.copy2(INTERFACE / 'index.html', tmp / 'index.html')
        pedidos = []
        h = b.new_page(); h.on('request', lambda r: pedidos.append(r.url))
        h.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html'); h.wait_for_timeout(1500)
        externos = [u_ for u_ in pedidos if u_.endswith(('metadados.json', 'base_consulta.csv'))]
        reg('Servidor HTTP: arquivo pronto usa a base embutida e não consulta os arquivos da pasta', not externos and '853 municípios' in h.inner_text('#estado-base') and META['base']['rotulo'] in h.inner_text('footer') and 'Base servida para teste' not in h.inner_text('footer'), f'consultas externas: {externos}')
        h.close(); srv.shutdown()

    # 12. atualização: novos parâmetros mudam os textos sem editar o HTML
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        mm = json.loads(json.dumps(META))
        mm['base']['rotulo'] = 'Base de consulta v8 – teste'; mm['anos']['referencia_texto'] = 'de 2018 e de 2021 a 2026'
        mm['ferramenta']['versao'] = '2.3.0'; mm['confrontos']['caes']['todos_negativos'] = False; mm['confrontos']['caes']['min'] = -12.0; mm['confrontos']['caes']['max'] = 3.5
        (tmp / 'metadados.json').write_text(json.dumps(mm, ensure_ascii=False), encoding='utf-8')
        subprocess.run([sys.executable, str(INTERFACE / 'monta_index.py'), str(INTERFACE / 'base_consulta.csv'), str(tmp / 'metadados.json'), str(tmp / 'index.html')], check=True, capture_output=True)
        u = b.new_page(); u.goto((tmp / 'index.html').as_uri()); u.wait_for_timeout(1000); u.evaluate("motor.selecionar('3137601')"); u.wait_for_timeout(300)
        t_ = u.inner_text('body')
        reg('Atualização: textos acompanham os metadados (versões, anos, aviso do período e frase dos confrontos)',
            all(x in t_ for x in ('Base de consulta v8 – teste', 'campanhas antirrábicas de 2018 e de 2021 a 2026', 'Ferramenta versão 2.3.0', 'diferiram dos levantamentos de −12,0% a 3,5% para cães')))
        u.close()
    reg('Sem erros de console e sem requisições externas', not erros, str(erros[:5]))

    # 13. capturas e conferência completa
    pg.evaluate("motor.selecionar('3137601')"); pg.wait_for_timeout(300)
    pg.locator('#minuta').screenshot(path=str(OUT / '03_minuta_tela.png'))
    pg.evaluate("document.getElementById('conferencia').open = true"); pg.wait_for_timeout(200)
    pg.evaluate("new Promise(res => motor.conferirTodos(res))")
    conf = pg.evaluate("motor.estado.conferencia.map(x => ({g: x.g[3], n: x.n, ok: x.ok, sim: x.sim, falha: x.falha}))")
    reg(f'Conferência dos {len(base)} municípios sem falha', all(x['falha'] == 0 for x in conf), json.dumps(conf, ensure_ascii=False))
    pg.locator('#conferencia').screenshot(path=str(OUT / '04_conferencia.png'))
    b.close()

ok = sum(1 for r in R if r[1])
print(f'\nRESUMO: {ok} de {len(R)} testes aprovados')
execucao = {
    'inicio_utc': INICIO.isoformat(timespec='seconds'),
    'fim_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    'navegador': NAVEGADOR,
    'executavel': EXECUTAVEL or 'Chromium do Playwright',
    'playwright': versao_pacote('playwright'),
    'python': platform.python_version(),
    'sistema': platform.platform(),
    'comando': 'python ' + ' '.join([pathlib.Path(sys.argv[0]).as_posix()] + sys.argv[1:]),
    'ferramenta_versao': (META.get('ferramenta') or {}).get('versao'),
    'base': (META.get('base') or {}).get('rotulo'),
    'sha256_index_html': hashlib.sha256((INTERFACE / 'index.html').read_bytes()).hexdigest(),
}
saida = {'execucao': execucao, 'resumo': {'aprovados': ok, 'total': len(R)},
         'testes': [{'teste': a, 'aprovado': bb, 'detalhe': c_} for a, bb, c_ in R]}
for destino in (OUT / 'resultado_testes.json', RAIZ / 'testes' / 'resultado_testes.json'):
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding='utf-8')
sys.exit(0 if ok == len(R) else 1)
