# Código executado na coleta e na análise, na ordem de execução (29/12/2026).
# Registro das células como foram executadas: inclui tentativas, conferências e passos intermediários.
# Única alteração: o e-mail de contato enviado às APIs foi trocado por um endereço genérico.
# As células partilham um único ambiente Python; variáveis definidas em uma célula são usadas nas seguintes.

# %% célula 1
import os, json, time, urllib.request, urllib.parse, urllib.error
CACHE = os.path.join(os.environ.get('CS_WORKDIR', os.getcwd()), '.cache', 'liinc'); os.makedirs(CACHE, exist_ok=True)
UA = {'User-Agent': 'liinc-sovereignty-pilot/0.1 (mailto:contato@exemplo.org)'}
def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300]
    except Exception as e:
        return None, repr(e)[:200].encode()
tests = {
 'openalex': 'https://api.openalex.org/works?filter=type:dataset,authorships.countries:BR&group_by=publication_year&mailto=contato@exemplo.org',
 'datacite': 'https://api.datacite.org/dois?query=creators.affiliation.name:Brazil&resource-type-id=dataset&page[size]=0',
 're3data': 'https://www.re3data.org/api/v1/repositories',
 'europepmc': 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=AFF%3ABrazil%20AND%20HAS_DATA%3Ay&format=json&pageSize=1',
 'ror': 'https://api.ror.org/v2/organizations?query=Universidade%20Federal%20do%20Esp%C3%ADrito%20Santo',
}
print(os.getcwd())
for k, u in tests.items():
    t = time.time(); s, b = get(u)
    print(k, s, len(b), round(time.time()-t, 1), b[:160].decode('utf-8', 'replace').replace('\n', ' '))

# %% célula 2
import socket
def geth(url, timeout=12):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()[:300]
    except Exception as e:
        return None, {}, repr(e)[:160].encode()
s, h, b = geth('https://api.openalex.org/works?filter=type:dataset,authorships.countries:BR&group_by=publication_year')
j = json.loads(b); print(s, json.dumps(j['meta'])[:900])
print({k: v for k, v in h.items() if 'limit' in k.lower() or 'credit' in k.lower() or 'cost' in k.lower()})
print('BR datasets por ano (volume):', sorted([(g['key'], g['count']) for g in j['group_by'] if g['key'] and int(g['key']) >= 2010]))
try:
    print('dns', socket.getaddrinfo('zenodo.org', 443)[0][4])
except Exception as e:
    print('dns falhou', repr(e)[:120])
for k, u in {'doh_google': 'https://dns.google/resolve?name=zenodo.org&type=A',
             'doh_cf': 'https://cloudflare-dns.com/dns-query?name=zenodo.org&type=A',
             'ripestat': 'https://stat.ripe.net/data/network-info/data.json?resource=188.185.48.194'}.items():
    s, h, b = geth(u); print(k, s, b[:200])

# %% célula 3
import pandas as pd
OA = 'https://api.openalex.org/works?'
def oa(filter_, group):
    s, h, b = geth(OA + urllib.parse.urlencode({'filter': filter_, 'group_by': group, 'per_page': 200}))
    j = json.loads(b); return j['meta'].get('count'), j.get('group_by', []), h.get('X-RateLimit-Remaining')
pilot = {}
# 1 volumes por pais (todos os anos) - denominador, nao e desfecho
n, g, rem = oa('type:dataset', 'authorships.countries')
vol = pd.DataFrame([(x['key'].split('/')[-1], x['key_display_name'], x['count']) for x in g], columns=['cc', 'pais', 'n_datasets'])
print('datasets com tipo dataset na OpenAlex:', n, '| restam', rem)
print(vol.head(25).to_string(index=False))
vol.to_csv(os.path.join(CACHE, 'oa_datasets_por_pais.csv'), index=False)
# 2 volume por ano CN
n_cn, g, rem = oa('type:dataset,authorships.countries:CN', 'publication_year')
cn_year = sorted([(x['key'], x['count']) for x in g if x['key'] and 2010 <= int(x['key']) <= 2026])
print('CN total', n_cn, cn_year)
# 3 repositorios (fonte) apenas 2025, BR e CN
for cc in ['BR', 'CN']:
    n1, g, rem = oa(f'type:dataset,authorships.countries:{cc},publication_year:2025', 'primary_location.source.id')
    top = [(x['key_display_name'], x['count']) for x in g[:15]]
    pilot[f'top_{cc}_2025'] = (n1, top)
    print(cc, 2025, n1, top)
# 4 cobertura de indexacao: datacite?
for cc in ['BR', 'CN']:
    n2, g, rem = oa(f'type:dataset,authorships.countries:{cc}', 'indexed_in')
    print(cc, 'indexed_in', [(x['key'], x['count']) for x in g])
print('restam', rem)

# %% célula 4
import re, xml.etree.ElementTree as ET
EP = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'
def epmc(q):
    s, h, b = geth(EP + urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': 1, 'resultType': 'idlist'}), timeout=20)
    try: return json.loads(b)['hitCount']
    except Exception: return f'ERR {s} {b[:80]}'
Y = 'PUB_YEAR:2024'
base = {'CN': 'AFF:"China"', 'BR': '(AFF:"Brazil" OR AFF:"Brasil")'}
terms = {
 'denominador_texto_completo': 'HAS_FT:y',
 'GSA_NGDC': '("ngdc.cncb.ac.cn" OR "Genome Sequence Archive" OR "bigd.big.ac.cn" OR "National Genomics Data Center")',
 'INSDC': '("Sequence Read Archive" OR "ncbi.nlm.nih.gov/sra" OR "European Nucleotide Archive" OR "Gene Expression Omnibus" OR "GenBank")',
 'ScienceDB': '("scidb.cn" OR "Science Data Bank" OR "ScienceDB")',
 'Zenodo': '("zenodo")',
 'Figshare': '("figshare")',
 'Dryad': '("datadryad" OR "Dryad Digital Repository")',
 'SciELO_Data': '("data.scielo.org" OR "SciELO Data")',
 'iProX': '("iProX" OR "iprox.cn")',
 'PRIDE': '("PRIDE" AND "ProteomeXchange")',
 'acc_bioproject': 'ACCESSION_TYPE:bioproject',
 'acc_PRJCA': 'ACCESSION_ID:PRJCA*',
 'das_secao_zenodo': 'DATA_AVAILABILITY:"zenodo"',
}
rows = []
for name, t in terms.items():
    r = {'consulta': name}
    for cc, a in base.items():
        r[cc] = epmc(f'{a} AND {Y} AND {t}') if name != 'denominador_texto_completo' else epmc(f'{a} AND {Y} AND HAS_FT:y')
    rows.append(r)
ep = pd.DataFrame(rows); print(ep.to_string(index=False))
ep.to_csv(os.path.join(CACHE, 'epmc_piloto_2024.csv'), index=False)
# re3data: lista e um registro
s, h, b = geth('https://www.re3data.org/api/v1/repositories', timeout=30)
root = ET.fromstring(b); print('re3data repositorios na lista:', len(root.findall('repository')))
s, h, b = geth('https://www.re3data.org/api/v1/repository/r3d100010468', timeout=20)
txt = b.decode('utf-8', 'replace')
print(s, len(txt)); print(sorted(set(re.findall(r'<r3d:(\w+)', txt)))[:60])
for tag in ['repositoryName', 'repositoryURL', 'institutionCountry', 'institutionType', 'dataAccessType', 'dataLicenseName', 'providerType']:
    print(tag, re.findall(rf'<r3d:{tag}[^>]*>([^<]+)<', txt)[:6])
for c in ['CHN', 'BRA']:
    s, h, b = geth(f'https://www.re3data.org/api/beta/repositories?countries%5B%5D={c}', timeout=30)
    try: print(c, 're3data por pais:', len(ET.fromstring(b).findall('repository')))
    except Exception as e: print(c, s, b[:120])

# %% célula 5
from concurrent.futures import ThreadPoolExecutor
DAS_ANY = '(DATA_AVAILABILITY:data OR DATA_AVAILABILITY:available OR DATA_AVAILABILITY:request)'
jobs = {}
for cc, a in base.items():
    for y in [2010, 2013, 2016, 2019, 2022, 2025]:
        jobs[(cc, y, 'texto_completo')] = f'{a} AND PUB_YEAR:{y} AND HAS_FT:y'
        jobs[(cc, y, 'com_secao_dados')] = f'{a} AND PUB_YEAR:{y} AND {DAS_ANY}'
# sintaxe, apenas 2024
jobs[('CN', 2024, 'secao: GSA/NGDC')] = base['CN'] + ' AND PUB_YEAR:2024 AND (DATA_AVAILABILITY:"Genome Sequence Archive" OR DATA_AVAILABILITY:"ngdc.cncb.ac.cn" OR DATA_AVAILABILITY:"National Genomics Data Center")'
jobs[('CN', 2024, 'secao: SRA/ENA/GEO')] = base['CN'] + ' AND PUB_YEAR:2024 AND (DATA_AVAILABILITY:"Sequence Read Archive" OR DATA_AVAILABILITY:"European Nucleotide Archive" OR DATA_AVAILABILITY:"Gene Expression Omnibus" OR DATA_AVAILABILITY:"NCBI")'
jobs[('CN', 2024, 'financ. NSFC (GRANT_AGENCY)')] = base['CN'] + ' AND PUB_YEAR:2024 AND HAS_FT:y AND GRANT_AGENCY:"National Natural Science Foundation of China"'
jobs[('CN', 2024, 'financ. NSFC (ACK_FUND)')] = base['CN'] + ' AND PUB_YEAR:2024 AND ACK_FUND:"National Natural Science Foundation of China"'
jobs[('CN', 2024, 'com_secao_dados')] = base['CN'] + f' AND PUB_YEAR:2024 AND {DAS_ANY}'
jobs[('BR', 2024, 'com_secao_dados')] = base['BR'] + f' AND PUB_YEAR:2024 AND {DAS_ANY}'
with ThreadPoolExecutor(4) as ex:
    res = dict(zip(jobs.keys(), ex.map(epmc, jobs.values())))
den = pd.DataFrame([(k[0], k[1], k[2], v) for k, v in res.items()], columns=['pais', 'ano', 'medida', 'n'])
print(den.pivot_table(index=['pais', 'medida'], columns='ano', values='n', aggfunc='first').to_string())
den.to_csv(os.path.join(CACHE, 'epmc_piloto_denominadores.csv'), index=False)

# %% célula 6
import os, textwrap, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
setores = [  # (nome, cor base, conceito, indicador, valor observado), a partir do alto, sentido horário
 ('JURISDIÇÃO', '#C98B2B', 'Soberania de dados e marcos regulatórios (Silva, 2025, seção 7.1)',
  'País da instituição responsável pelo repositório (re3data)', '% de depósitos em repositório sob jurisdição doméstica'),
 ('INFRAESTRUTURA', '#2E8B82', 'Localização e controle das infraestruturas de dados (seção 8.5)',
  'País e operador da rede que hospeda o repositório (DNS, ASN)', '% de depósitos hospedados em rede doméstica'),
 ('CONTROLE INSTITUCIONAL', '#B5533C', 'Dependência de plataformas e concentração (seção 2.4)',
  'Tipo de mantenedor: público nacional, consórcio internacional ou comercial (re3data)', '% de depósitos em repositório público nacional'),
 ('ABERTURA', '#6E7F2E', 'Paradoxo da abertura (seção 3.4)',
  'Tipo de acesso e licença do repositório (re3data, DataCite)', '% de depósitos com acesso e licença abertos'),
]
aneis = [(1.15, 2.45, 0.42, 19), (2.45, 3.85, 0.24, 26), (3.85, 5.25, 0.10, 30)]  # r0, r1, alfa do preenchimento, largura do texto
fig, ax = plt.subplots(figsize=(7.2, 8.0)); ax.set_aspect('equal'); ax.axis('off')
for i, (nome, cor, conc, ind, val) in enumerate(setores):
    t1 = 90 - 90 * (i + 1); t2 = 90 - 90 * i; mid = np.deg2rad((t1 + t2) / 2)
    for (r0, r1, alfa, larg), txt in zip(aneis, [conc, ind, val]):
        ax.add_patch(Wedge((0, 0), r1, t1, t2, width=r1 - r0, facecolor=cor, alpha=alfa, edgecolor='none'))
        ax.add_patch(Wedge((0, 0), r1, t1, t2, width=r1 - r0, facecolor='none', edgecolor='white', linewidth=2.2))
        rm = (r0 + r1) / 2
        ax.text(rm * np.cos(mid), rm * np.sin(mid), textwrap.fill(txt, larg), ha='center', va='center', fontsize=7.5 if r0 < 2 else 8, color='black', linespacing=1.15)
    ax.text(6.05 * np.cos(mid), 6.05 * np.sin(mid), nome, ha='center', va='center', fontsize=9, fontweight='bold', color='black',
            rotation=np.rad2deg(mid) - 90 if np.sin(mid) > 0 else np.rad2deg(mid) + 90)
ax.add_patch(Circle((0, 0), 1.15, facecolor='#2B2B2B', edgecolor='white', linewidth=2.2))
ax.text(0, 0, 'Quem controla\nos dados\ncientíficos?', ha='center', va='center', color='white', fontsize=9, fontweight='bold', linespacing=1.2)
# borda externa: tipologia (Silva, 2025, seção 8.4), três arcos
tip = ['SOBERANIA FECHADA', 'SOBERANIA COOPERATIVA', 'ABERTURA COLONIZADA']
for k, nome in enumerate(tip):
    a1 = 90 - 120 * (k + 1) + 60; a2 = 90 - 120 * k + 60
    ax.add_patch(Wedge((0, 0), 7.35, a1, a2, width=0.62, facecolor='#E9E6E1', edgecolor='white', linewidth=2.2))
    m = np.deg2rad((a1 + a2) / 2)
    ax.text(7.04 * np.cos(m), 7.04 * np.sin(m), nome, ha='center', va='center', fontsize=8, color='black',
            rotation=np.rad2deg(m) - 90 if np.sin(m) > 0.01 else np.rad2deg(m) + 90)
ax.set_xlim(-7.6, 7.6); ax.set_ylim(-8.9, 7.6)
ax.text(-7.4, -8.0, 'Anéis, do centro para fora: conceito de origem, indicador que o mede, valor observado por país e período.\n'
        'Borda externa: tipologia em que cada país é classificado a partir dos quatro valores (Silva, 2025, seção 8.4).',
        ha='left', va='top', fontsize=8, color='black', linespacing=1.3)
# Shows: Mandala da soberania dos dados científicos (versão conceitual): esquema circular com quatro setores (jurisdição, infraestrutura, controle institucional, abertura), três anéis (conceito, indicador, valor observado) e borda com três tipos de regime. Sem dados.
# Methods:
# 1. Quatro dimensões de controle definidas a partir do livro de Silva (2025), cada uma em um setor de 90 graus.
# 2. Em cada setor, três anéis: o conceito de origem, o indicador que o mede e o valor a observar por país e período.
# 3. Borda externa com a tipologia da seção 8.4 do livro, em três arcos.
# 4. Versão conceitual: nenhum valor medido entra na figura.
out = 'mandala_conceitual_v0.1.png'
fig.savefig(out)
res = check_figure(fig, out, final_width_in=7.2, min_pt=7)
plt.close(fig)

# %% célula 7
import os, textwrap, numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
setores = [  # (nome, cor, conceito, indicador, valor observado), a partir do alto à direita, sentido horário
 ('JURISDIÇÃO', '#C98B2B', 'Soberania de dados e marcos regulatórios (seção 7.1)',
  'País da instituição responsável pelo repositório (re3data)', '% de depósitos em repositório sob jurisdição doméstica'),
 ('INFRAESTRUTURA', '#2E8B82', 'Localização e controle das infraestruturas (seção 8.5)',
  'País e operador da rede que hospeda o repositório (DNS, ASN)', '% de depósitos hospedados em rede doméstica'),
 ('CONTROLE INSTITUCIONAL', '#B5533C', 'Dependência de plataformas (seção 2.4)',
  'Mantenedor: público nacional, consórcio internacional ou comercial (re3data)', '% de depósitos em repositório público nacional'),
 ('ABERTURA', '#6E7F2E', 'Paradoxo da abertura (seção 3.4)',
  'Tipo de acesso e licença do repositório (re3data, DataCite)', '% de depósitos com acesso e licença abertos'),
]
aneis = [(1.35, 3.05, 0.42, 15, 0.60, 7.5), (3.05, 4.95, 0.24, 24, 0.52, 8), (4.95, 6.80, 0.10, 30, 0.50, 8)]  # r0, r1, alfa, largura do texto, posição radial, corpo
fig, ax = plt.subplots(figsize=(7.2, 7.9)); ax.set_aspect('equal'); ax.axis('off')
fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
for i, (nome, cor, conc, ind, val) in enumerate(setores):
    t1 = 90 - 90 * (i + 1); t2 = 90 - 90 * i; mid = np.deg2rad((t1 + t2) / 2)
    for (r0, r1, alfa, larg, pos, corpo), txt in zip(aneis, [conc, ind, val]):
        ax.add_patch(Wedge((0, 0), r1, t1, t2, width=r1 - r0, facecolor=cor, alpha=alfa, edgecolor='none'))
        ax.add_patch(Wedge((0, 0), r1, t1, t2, width=r1 - r0, facecolor='none', edgecolor='white', linewidth=2.2))
        rm = r0 + pos * (r1 - r0)
        ax.text(rm * np.cos(mid), rm * np.sin(mid), textwrap.fill(txt, larg), ha='center', va='center', fontsize=corpo, color='black', linespacing=1.12)
    ax.text(7.17 * np.cos(mid), 7.17 * np.sin(mid), nome, ha='center', va='center', fontsize=9, fontweight='bold', color='black',
            rotation=np.rad2deg(mid) - 90 if np.sin(mid) > 0 else np.rad2deg(mid) + 90)
ax.add_patch(Circle((0, 0), 1.35, facecolor='#2B2B2B', edgecolor='white', linewidth=2.2))
ax.text(0, 0, 'Quem controla\nos dados\ncientíficos?', ha='center', va='center', color='white', fontsize=8, fontweight='bold', linespacing=1.2)
tip = ['SOBERANIA FECHADA', 'SOBERANIA COOPERATIVA', 'ABERTURA COLONIZADA']  # borda externa: tipologia da seção 8.4
for k, nome in enumerate(tip):
    a1 = 90 - 120 * (k + 1) + 60; a2 = 90 - 120 * k + 60
    ax.add_patch(Wedge((0, 0), 8.2, a1, a2, width=0.62, facecolor='#E9E6E1', edgecolor='white', linewidth=2.2))
    m = np.deg2rad((a1 + a2) / 2)
    ax.text(7.89 * np.cos(m), 7.89 * np.sin(m), nome, ha='center', va='center', fontsize=8, color='black',
            rotation=np.rad2deg(m) - 90 if np.sin(m) > 0.01 else np.rad2deg(m) + 90)
ax.set_xlim(-8.35, 8.35); ax.set_ylim(-9.85, 8.35)
ax.text(-8.2, -8.6, 'Anéis, do centro para fora: conceito de origem, indicador que o mede e valor observado por país e período.\n'
        'Borda externa: tipologia em que cada país é classificado a partir dos quatro valores (Silva, 2025, seção 8.4).',
        ha='left', va='top', fontsize=8, color='black', linespacing=1.3)
# Shows: Mandala da soberania dos dados científicos (versão conceitual): esquema circular com quatro setores (jurisdição, infraestrutura, controle institucional, abertura), três anéis (conceito, indicador, valor observado) e borda com três tipos de regime. Sem dados.
# Changed: anéis ampliados, textos internos encurtados e nomes dos setores levados para fora dos anéis, para eliminar as sobreposições.
# Methods:
# 1. Quatro dimensões de controle definidas a partir do livro de Silva (2025), cada uma em um setor de 90 graus.
# 2. Em cada setor, três anéis: o conceito de origem, o indicador que o mede e o valor a observar por país e período.
# 3. Borda externa com a tipologia da seção 8.4 do livro, em três arcos.
# 4. Versão conceitual: nenhum valor medido entra na figura.
out = 'mandala_conceitual_v0.1.png'
fig.savefig(out)
res = check_figure(fig, out, final_width_in=7.2, min_pt=7)
plt.close(fig)

# %% célula 8
import os, textwrap, numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
aneis = [(1.35, 3.05, 0.42, 15, 0.60, 7.5), (3.05, 4.95, 0.24, 24, 0.52, 8), (4.95, 6.80, 0.10, 20, 0.40, 8)]  # r0, r1, alfa, largura do texto, posição radial, corpo
fig, ax = plt.subplots(figsize=(7.0, 7.7)); ax.set_aspect('equal'); ax.axis('off')
fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
for i, (nome, cor, conc, ind, val) in enumerate(setores):
    t1 = 90 - 90 * (i + 1); t2 = 90 - 90 * i; mid = np.deg2rad((t1 + t2) / 2)
    for (r0, r1, alfa, larg, pos, corpo), txt in zip(aneis, [conc, ind, val]):
        ax.add_patch(Wedge((0, 0), r1, t1, t2, width=r1 - r0, facecolor=cor, alpha=alfa, edgecolor='none'))
        ax.add_patch(Wedge((0, 0), r1, t1, t2, width=r1 - r0, facecolor='none', edgecolor='white', linewidth=2.2))
        rm = r0 + pos * (r1 - r0)
        ax.text(rm * np.cos(mid), rm * np.sin(mid), textwrap.fill(txt, larg), ha='center', va='center', fontsize=corpo, color='black', linespacing=1.12)
    ax.text(7.2 * np.cos(mid), 7.2 * np.sin(mid), nome, ha='center', va='center', fontsize=9, fontweight='bold', color='black',
            rotation=np.rad2deg(mid) - 90 if np.sin(mid) > 0 else np.rad2deg(mid) + 90)
ax.add_patch(Circle((0, 0), 1.35, facecolor='#2B2B2B', edgecolor='white', linewidth=2.2))
ax.text(0, 0, 'Quem controla\nos dados\ncientíficos?', ha='center', va='center', color='white', fontsize=8, fontweight='bold', linespacing=1.2)
for k, nome in enumerate(tip):  # borda externa: tipologia da seção 8.4
    a1 = 90 - 120 * (k + 1) + 60; a2 = 90 - 120 * k + 60
    ax.add_patch(Wedge((0, 0), 8.25, a1, a2, width=0.62, facecolor='#E9E6E1', edgecolor='white', linewidth=2.2))
    m = np.deg2rad((a1 + a2) / 2)
    ax.text(7.94 * np.cos(m), 7.94 * np.sin(m), nome, ha='center', va='center', fontsize=8, color='black',
            rotation=np.rad2deg(m) - 90 if np.sin(m) > 0.01 else np.rad2deg(m) + 90)
ax.set_xlim(-8.4, 8.4); ax.set_ylim(-9.9, 8.4)
ax.text(-8.25, -8.65, 'Anéis, do centro para fora: conceito de origem, indicador que o mede e valor observado por país e período.\n'
        'Borda externa: tipologia em que cada país é classificado a partir dos quatro valores (Silva, 2025, seção 8.4).',
        ha='left', va='top', fontsize=8, color='black', linespacing=1.3)
# Shows: Mandala da soberania dos dados científicos (versão conceitual): esquema circular com quatro setores (jurisdição, infraestrutura, controle institucional, abertura), três anéis (conceito, indicador, valor observado) e borda com três tipos de regime. Sem dados.
# Changed: textos do anel externo em três linhas mais estreitas e mais perto do centro, para não tocar os nomes dos setores.
# Methods:
# 1. Quatro dimensões de controle definidas a partir do livro de Silva (2025), cada uma em um setor de 90 graus.
# 2. Em cada setor, três anéis: o conceito de origem, o indicador que o mede e o valor a observar por país e período.
# 3. Borda externa com a tipologia da seção 8.4 do livro, em três arcos.
# 4. Versão conceitual: nenhum valor medido entra na figura.
out = 'mandala_conceitual_v0.1.png'
fig.savefig(out)
res = check_figure(fig, out, final_width_in=7.2, min_pt=7)
plt.close(fig)
# teste de sintaxe pendente (só 2024): curinga para números de acesso do GSA
print('PRJCA* no texto, CN 2024:', epmc(base['CN'] + ' AND PUB_YEAR:2024 AND (PRJCA* OR CRA0*)'))

# %% célula 9
import os
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
fig, ax = plt.subplots(figsize=(4.6, 4.3), layout='constrained')
quad = [  # x0, y0, cor, rótulo, x do texto, y do texto
 (0, 50, '#C98B2B', 'Abertura\ncolonizada', 25, 75),
 (50, 50, '#2E8B82', 'Soberania\ncooperativa', 75, 75),
 (50, 0, '#B5533C', 'Soberania\nfechada', 75, 25),
 (0, 0, '#9A9A9A', 'Combinação não\nprevista no livro', 25, 25),
]
for x0, y0, cor, rot, tx, ty in quad:
    ax.add_patch(Rectangle((x0, y0), 50, 50, facecolor=cor, alpha=0.16, edgecolor='none', zorder=0))
    ax.text(tx, ty, rot, ha='center', va='center', fontsize=9, color='black', fontweight='bold' if 'não' not in rot else 'normal')
ax.axvline(50, color='#444444', lw=0.9, ls=(0, (4, 3)), zorder=1); ax.axhline(50, color='#444444', lw=0.9, ls=(0, (4, 3)), zorder=1)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.set_aspect('equal')
ax.set_xticks([0, 25, 50, 75, 100]); ax.set_yticks([0, 25, 50, 75, 100])
ax.set_xlabel('Soberania: média das parcelas domésticas de\njurisdição, infraestrutura e controle institucional (%)')
ax.set_ylabel('Abertura: parcela dos depósitos com\nacesso e licença abertos (%)')
# Shows: Plano soberania x abertura (versão conceitual): eixo horizontal de soberania e vertical de abertura, de 0 a 100%, cortados em 50% em quatro quadrantes: abertura colonizada, soberania cooperativa, soberania fechada e uma combinação não prevista no livro. Sem dados.
# Methods:
# 1. Eixo horizontal: soberania, definida no protocolo como a média das parcelas domésticas de jurisdição, infraestrutura e controle institucional.
# 2. Eixo vertical: abertura, a parcela dos depósitos com acesso e licença abertos.
# 3. Limiar de 50% em cada eixo, como fixado no protocolo, formando quatro quadrantes.
# 4. Três quadrantes recebem os tipos da seção 8.4 de Silva (2025); o quarto é marcado como não previsto.
# 5. Versão conceitual: nenhum país ou valor medido entra na figura.
out = 'plano_soberania_abertura_v0.1.png'
fig.savefig(out)
res = check_figure(fig, out, final_width_in=4.6, min_pt=7)
plt.close(fig)

# %% célula 10
import os, json, time, urllib.request, urllib.parse, urllib.error, datetime
import pandas as pd
if 'geth' not in globals():
    CACHE = os.path.join(os.environ.get('CS_WORKDIR', os.getcwd()), '.cache', 'liinc'); os.makedirs(CACHE, exist_ok=True)
    UA = {'User-Agent': 'liinc-sovereignty-pilot/0.1 (mailto:contato@exemplo.org)'}
    def geth(url, timeout=12):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()[:300]
        except Exception as e:
            return None, {}, repr(e)[:160].encode()
def resolve(host):
    out = []
    for t in ('A', 'AAAA'):
        s, h, b = geth('https://dns.google/resolve?' + urllib.parse.urlencode({'name': host, 'type': t}))
        if s == 200:
            for a in json.loads(b).get('Answer', []) or []:
                if a.get('type') in (1, 28): out.append(a['data'])
        else:
            return None, f'{s} {b[:60]}'
    return out, None
def asn(ip):
    s, h, b = geth('https://stat.ripe.net/data/network-info/data.json?' + urllib.parse.urlencode({'resource': ip}))
    if s != 200: return None, None, None, f'{s} {b[:60]}'
    d = json.loads(b)['data']; a = (d.get('asns') or [None])[0]
    if not a: return None, d.get('prefix'), None, 'sem ASN'
    s2, h2, b2 = geth('https://stat.ripe.net/data/as-overview/data.json?' + urllib.parse.urlencode({'resource': 'AS' + str(a)}))
    holder = json.loads(b2)['data'].get('holder') if s2 == 200 else None
    return a, d.get('prefix'), holder, None
hosts = {'Zenodo': 'zenodo.org', 'Figshare': 'figshare.com', 'Dryad': 'datadryad.org', 'NCBI (SRA, GEO, GenBank)': 'www.ncbi.nlm.nih.gov', 'ENA (EBI)': 'www.ebi.ac.uk',
         'GSA/NGDC': 'ngdc.cncb.ac.cn', 'ScienceDB': 'www.scidb.cn', 'CNGBdb': 'db.cngb.org', 'iProX': 'www.iprox.cn', 'TPDC (Planalto Tibetano)': 'data.tpdc.ac.cn',
         'SciELO Data': 'data.scielo.org', 'Redape (Embrapa)': 'www.redape.dados.embrapa.br', 'REDU (Unicamp)': 'redu.unicamp.br', 'Mendeley Data': 'data.mendeley.com'}
rows = []
for nome, hst in hosts.items():
    ips, err = resolve(hst)
    if err or not ips:
        rows.append({'repositorio': nome, 'dominio': hst, 'ip': None, 'asn': None, 'operador': None, 'erro': err or 'sem registro A/AAAA'}); continue
    v4 = [i for i in ips if ':' not in i]; ip = (v4 or ips)[0]
    a, pref, holder, e2 = asn(ip)
    rows.append({'repositorio': nome, 'dominio': hst, 'ip': ip, 'n_ips': len(ips), 'asn': a, 'prefixo': pref, 'operador': holder, 'erro': e2})
infra = pd.DataFrame(rows); infra['coletado_em_utc'] = datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M')
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 60)
print(infra[['repositorio', 'dominio', 'ip', 'asn', 'operador', 'erro']].to_string(index=False))
infra.to_csv(os.path.join(CACHE, 'infra_piloto_14.csv'), index=False)

# %% célula 11
import os, re, json, time, csv, urllib.request, urllib.error, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
WD = os.environ.get('CS_WORKDIR', os.getcwd())
RAW = os.path.join(WD, '.cache', 'liinc', 're3data'); os.makedirs(RAW, exist_ok=True)
UA = {'User-Agent': 'liinc-sovereignty/1.0 (mailto:contato@exemplo.org)'}
def get(url, timeout=40, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception as e:
            err = repr(e)[:120]; time.sleep(2 * (k + 1))
    return None
lst = get('https://www.re3data.org/api/v1/repositories')
open(os.path.join(RAW, '_lista.xml'), 'wb').write(lst)
ids = [r.findtext('id') for r in ET.fromstring(lst).findall('repository')]
print('repositorios na lista:', len(ids), flush=True)
def fetch(rid):
    p = os.path.join(RAW, rid + '.xml')
    if os.path.exists(p) and os.path.getsize(p) > 500: return rid, True
    b = get('https://www.re3data.org/api/v1/repository/' + rid)
    if b and b.strip().startswith(b'<'):
        open(p, 'wb').write(b); return rid, True
    return rid, False
ok = 0; falhas = []
with ThreadPoolExecutor(6) as ex:
    for i, (rid, good) in enumerate(ex.map(fetch, ids)):
        ok += good
        if not good: falhas.append(rid)
        if i % 500 == 0: print(i, 'baixados', ok, flush=True)
print('baixados:', ok, 'falhas:', len(falhas), falhas[:10], flush=True)
def all_(txt, tag): return re.findall(rf'<r3d:{tag}[^>]*>([^<]*)<', txt)
rows = []
for rid in ids:
    p = os.path.join(RAW, rid + '.xml')
    if not os.path.exists(p): continue
    t = open(p, encoding='utf-8', errors='replace').read()
    rows.append({'re3data_id': rid, 'nome': (all_(t, 'repositoryName') or [''])[0], 'outros_nomes': ' | '.join(all_(t, 'additionalName')),
                 'url': (all_(t, 'repositoryURL') or [''])[0], 'paises_instituicao': ' | '.join(all_(t, 'institutionCountry')),
                 'tipos_instituicao': ' | '.join(all_(t, 'institutionType')), 'responsabilidade': ' | '.join(all_(t, 'responsibilityType')),
                 'nomes_instituicao': ' | '.join(all_(t, 'institutionName')), 'tipo_repositorio': ' | '.join(all_(t, 'type')),
                 'acesso_dados': ' | '.join(all_(t, 'dataAccessType')), 'licencas': ' | '.join(sorted(set(all_(t, 'dataLicenseName')))),
                 'acesso_base': ' | '.join(all_(t, 'databaseAccessType')), 'pid': ' | '.join(all_(t, 'pidSystem')),
                 'inicio': (all_(t, 'startDate') or [''])[0], 'fim': (all_(t, 'endDate') or [''])[0]})
out = 're3data_registros.csv'
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
import collections
c = collections.Counter(p for r in rows for p in set(r['paises_instituicao'].split(' | ')) if p)
print('registros na tabela:', len(rows), '| CHN', c['CHN'], '| BRA', c['BRA'], '| USA', c['USA'], '| DEU', c['DEU'])

# %% célula 12
import os, re, csv, json, time, urllib.request, urllib.parse, collections
from concurrent.futures import ThreadPoolExecutor
WD = os.environ.get('CS_WORKDIR', os.getcwd())
SRC = os.path.join(WD, 're3data_registros.csv')
TRI = os.path.join(WD, '.cache', 'liinc', 'triagem'); os.makedirs(TRI, exist_ok=True)
UA = {'User-Agent': 'liinc-sovereignty/1.0 (mailto:contato@exemplo.org)'}
# espera a etapa 0 terminar: arquivo presente e com tamanho estável
t0 = time.time(); last = -1
while True:
    if os.path.exists(SRC):
        s = os.path.getsize(SRC)
        if s == last and s > 100000: break
        last = s
    if time.time() - t0 > 2700: raise SystemExit('etapa 0 não terminou em 45 min')
    time.sleep(12)
rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
print('registros re3data:', len(rows), flush=True)
def host_path(u):
    p = urllib.parse.urlsplit(u.strip() if '://' in u else 'http://' + u.strip())
    h = (p.hostname or '').lower(); h = h[4:] if h.startswith('www.') else h
    seg = [x for x in p.path.split('/') if x]
    return h, (seg[0].lower() if seg else '')
hp = [host_path(r['url']) for r in rows]
nhost = collections.Counter(h for h, _ in hp)
def clean(n): return re.sub(r'["\\()\[\]{}:*?~^]', ' ', n).strip()
jobs = []
for r, (h, s) in zip(rows, hp):
    chave = h if (nhost[h] == 1 or not s) else h + '/' + s
    nome = clean(r['nome'])
    partes = []
    if h: partes.append('"' + chave + '"')
    if len(nome) >= 5: partes.append('DATA_AVAILABILITY:"' + nome + '"')
    r['chave_dominio'] = chave; r['host'] = h; r['n_repos_no_host'] = nhost[h]
    r['consulta'] = 'PUB_YEAR:2024 AND (' + ' OR '.join(partes) + ')' if partes else ''
    jobs.append(r)
EP = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'
def run(r):
    if not r['consulta']: return r['re3data_id'], None
    p = os.path.join(TRI, r['re3data_id'] + '.json')
    if os.path.exists(p):
        try: return r['re3data_id'], json.load(open(p))['hitCount']
        except Exception: pass
    url = EP + urllib.parse.urlencode({'query': r['consulta'], 'format': 'json', 'pageSize': 1, 'resultType': 'idlist'})
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as resp:
                j = json.loads(resp.read()); n = j['hitCount']
                json.dump({'hitCount': n, 'consulta': r['consulta'], 'quando': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}, open(p, 'w'))
                return r['re3data_id'], n
        except Exception as e:
            time.sleep(3 * (k + 1))
    return r['re3data_id'], None
res = {}
with ThreadPoolExecutor(6) as ex:
    for i, (rid, n) in enumerate(ex.map(run, jobs)):
        res[rid] = n
        if i % 400 == 0: print(i, 'consultas feitas', flush=True)
for r in jobs: r['mencoes_2024_todos_os_paises'] = res.get(r['re3data_id'])
jobs.sort(key=lambda r: -(r['mencoes_2024_todos_os_paises'] or -1))
out = 're3data_triagem_2024.csv'
cols = ['re3data_id', 'nome', 'url', 'host', 'chave_dominio', 'n_repos_no_host', 'paises_instituicao', 'tipos_instituicao', 'tipo_repositorio', 'acesso_dados', 'licencas', 'consulta', 'mencoes_2024_todos_os_paises']
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(jobs)
falhas = sum(1 for r in jobs if r['mencoes_2024_todos_os_paises'] is None)
print('triagem concluida:', len(jobs), 'repositorios; sem resultado:', falhas)
for r in jobs[:40]: print(r['mencoes_2024_todos_os_paises'], '|', r['nome'][:50], '|', r['chave_dominio'], '|', r['paises_instituicao'][:20])

# %% célula 13
import os, re, csv, json, time, urllib.request, urllib.parse, collections
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
WD = os.environ.get('CS_WORKDIR', os.getcwd())
RAW = os.path.join(WD, '.cache', 'liinc', 're3data'); TR2 = os.path.join(WD, '.cache', 'liinc', 'triagem_secao'); os.makedirs(TR2, exist_ok=True)
tri = pd.read_csv(os.path.join(WD, 're3data_triagem_2024.csv'), dtype=str).fillna('')
tri['solto'] = pd.to_numeric(tri['mencoes_2024_todos_os_paises'], errors='coerce')
def campos(rid):
    try: t = open(os.path.join(RAW, rid + '.xml'), encoding='utf-8', errors='replace').read()
    except Exception: return '', '', ''
    f = lambda tag: ' | '.join(sorted(set(re.findall(rf'<r3d:{tag}[^>]*>([^<]*)<', t))))
    return f('dataUploadType'), f('providerType'), f('contentType')
ext = [campos(r) for r in tri['re3data_id']]
tri['envio_dados'], tri['tipo_provedor'], tri['tipo_conteudo'] = zip(*ext)
def chave2(u):
    p = urllib.parse.urlsplit(u.strip() if '://' in u else 'http://' + u.strip())
    h = (p.hostname or '').lower(); h = h[4:] if h.startswith('www.') else h
    seg = [x for x in p.path.split('/') if x and not re.search(r'\.(html?|php|jsp|aspx?)$', x)]
    return h + ('/' + seg[0].lower() if seg else '')
tri['chave_especifica'] = tri['url'].map(chave2)
def clean(n): return re.sub(r'["\\()\[\]{}:*?~^]', ' ', n).strip()
cand = tri[tri['solto'] >= 40].copy()
print('candidatos com 40 ou mais menções na triagem ampla:', len(cand), flush=True)
UA = {'User-Agent': 'liinc-sovereignty/1.0 (mailto:contato@exemplo.org)'}
EP = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'
def conta(q, p):
    if os.path.exists(p):
        try: return json.load(open(p))['hitCount']
        except Exception: pass
    url = EP + urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': 1, 'resultType': 'idlist'})
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                n = json.loads(r.read())['hitCount']; json.dump({'hitCount': n, 'consulta': q}, open(p, 'w')); return n
        except Exception: time.sleep(3 * (k + 1))
    return None
def um(row):
    rid, nome, ch = row
    nome = clean(nome)
    qd = f'PUB_YEAR:2024 AND DATA_AVAILABILITY:"{ch}"' if ch else None
    qn = f'PUB_YEAR:2024 AND DATA_AVAILABILITY:"{nome}"' if len(nome) >= 4 else None
    return rid, (conta(qd, os.path.join(TR2, rid + '_dom.json')) if qd else None), (conta(qn, os.path.join(TR2, rid + '_nome.json')) if qn else None)
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(um, cand[['re3data_id', 'nome', 'chave_especifica']].itertuples(index=False, name=None)))
r = pd.DataFrame(res, columns=['re3data_id', 'secao_dominio', 'secao_nome'])
cand = cand.merge(r, on='re3data_id')
cand['secao_max'] = cand[['secao_dominio', 'secao_nome']].max(axis=1)
cand = cand.sort_values('secao_max', ascending=False)
cols = ['re3data_id', 'nome', 'url', 'chave_especifica', 'paises_instituicao', 'tipos_instituicao', 'tipo_repositorio', 'envio_dados', 'tipo_provedor', 'acesso_dados', 'licencas', 'solto', 'secao_dominio', 'secao_nome', 'secao_max']
cand[cols].to_csv('dicionario_candidatos_2024.csv', index=False)
tri.to_pickle(os.path.join(WD, '.cache', 'liinc', 'tri.pkl'))
pd.set_option('display.width', 260); pd.set_option('display.max_colwidth', 44); pd.set_option('display.max_rows', 400)
v = cand.head(170).copy(); v['pais'] = v['paises_instituicao'].str.slice(0, 14); v['envio'] = v['envio_dados'].str.slice(0, 18)
print(v[['secao_nome', 'secao_dominio', 'nome', 'chave_especifica', 'pais', 'envio']].to_string(index=False))

# %% célula 14
c = cand.reset_index(drop=True)
def linha(i, r):
    p = ','.join(sorted(set(r['paises_instituicao'].split(' | '))))[:11]
    sn = '' if pd.isna(r['secao_nome']) else int(r['secao_nome']); sd = '' if pd.isna(r['secao_dominio']) else int(r['secao_dominio'])
    return f"{i}|{sn}|{sd}|{r['nome'][:36]}|{r['chave_especifica'][:34]}|{p}|{r['envio_dados'][:10]}|{r['tipo_repositorio'][:12]}"
print('\n'.join(linha(i, r) for i, r in c.iloc[12:150].iterrows()))

# %% célula 15
def pais_tem(s, cc): return cc in set(s.split(' | '))
for cc in ['CHN', 'BRA']:
    sub = tri[tri['paises_instituicao'].map(lambda s: pais_tem(s, cc))].sort_values('solto', ascending=False)
    print(f'== {cc}: {len(sub)}')
    print('\n'.join(f"{'' if pd.isna(r.solto) else int(r.solto)}|{r.nome[:44]}|{r.chave_especifica[:40]}|{r.envio_dados[:10]}" for r in sub.itertuples()))
print('== busca por nome')
for pat in ['PRIDE', 'iProX', 'Science Data Bank|ScienceDB', 'SciELO', 'ArrayExpress|Array Express', 'MassIVE', 'Protein Data Bank', 'Qualitative Data|QDR', 'DANS|4TU|B2SHARE|Borealis', 'TreeBASE|Dryad', 'Cambridge Structural|CCDC', 'NOAA National Centers|NCEI', 'GitLab|Gitee', 'CNGB', 'Tibetan|TPDC', 'Figshare', 'Fiocruz|Arca', 'Embrapa|Redape', 'Unicamp|REDU', 'Aleia|Ibict|IBICT', 'USP |Universidade de S']:
    sub = tri[tri['nome'].str.contains(pat, case=False, regex=True)].sort_values('solto', ascending=False).head(4)
    for r in sub.itertuples(): print(f"{pat[:18]} -> {'' if pd.isna(r.solto) else int(r.solto)}|{r.nome[:44]}|{r.chave_especifica[:38]}|{','.join(sorted(set(r.paises_instituicao.split(' | '))))[:11]}")

# %% célula 16
import json, os, time, urllib.request, urllib.parse, hashlib
WD = os.environ.get('CS_WORKDIR', os.getcwd())
D = lambda i, rot, jur, cls, frases, curingas=(): {'id': i, 'rotulo': rot, 'jurisdicao': jur, 'classe': cls, 'frases': list(frases), 'curingas': list(curingas)}
# jurisdicao: pais ISO2 da instituicao responsavel; INT = organizacao intergovernamental ou consorcio internacional
# classe: deposito (repositorio que recebe dados de terceiros) ou codigo (plataforma de codigo)
DIC = [
 # China
 D('cn_gsa', 'Genome Sequence Archive (NGDC)', 'CN', 'deposito', ['Genome Sequence Archive', 'ngdc.cncb.ac.cn/gsa', 'bigd.big.ac.cn/gsa'], ['PRJCA*', 'CRA0*', 'HRA0*']),
 D('cn_ngdc', 'National Genomics Data Center, outros acervos', 'CN', 'deposito', ['National Genomics Data Center', 'ngdc.cncb.ac.cn', 'bigd.big.ac.cn', 'China National Center for Bioinformation', 'Genome Warehouse', 'GenBase']),
 D('cn_cngb', 'CNGBdb, China National GeneBank', 'CN', 'deposito', ['CNGBdb', 'China National GeneBank', 'db.cngb.org'], ['CNP0*']),
 D('cn_node', 'National Omics Data Encyclopedia', 'CN', 'deposito', ['National Omics Data Encyclopedia', 'biosino.org/node'], ['OEP0*']),
 D('cn_scidb', 'Science Data Bank', 'CN', 'deposito', ['Science Data Bank', 'ScienceDB', 'scidb.cn']),
 D('cn_iprox', 'iProX', 'CN', 'deposito', ['iProX', 'iprox.cn', 'iprox.org']),
 D('cn_tpdc', 'National Tibetan Plateau Data Center', 'CN', 'deposito', ['National Tibetan Plateau Data Center', 'Tibetan Plateau Data Center', 'data.tpdc.ac.cn']),
 D('cn_nmdc', 'National Microbiology Data Center', 'CN', 'deposito', ['National Microbiology Data Center', 'nmdc.cn']),
 D('cn_pku', 'Peking University Open Research Data', 'CN', 'deposito', ['Peking University Open Research Data', 'opendata.pku.edu.cn']),
 D('cn_terra', 'Centros nacionais de ciências da Terra', 'CN', 'deposito', ['National Earth System Science Data Center', 'geodata.cn', 'National Cryosphere Desert Data Center', 'ncdc.ac.cn', 'Global Change Research Data Publishing', 'geodoi.ac.cn', 'National Arctic and Antarctic Data Center', 'National Ecosystem Science Data Center', 'nesdc.org.cn', 'National Space Science Data Center', 'nssdc.ac.cn', 'National Marine Data Center', 'National Astronomical Data Center', 'nadc.china-vo.org']),
 D('cn_outros', 'Outros repositórios chineses', 'CN', 'deposito', ['instdb.casdc.cn', 'National Basic Science Data Center', 'nbsdc.cn', 'National Population Health Data Center', 'ncmi.cn', 'Fudan University Social Science Data', 'National High Energy Physics Science Data Center', 'nhepsdc.cn', 'repository.deep-time.org', 'National Forestry and Grassland Science Data Center', 'forestdata.cn']),
 D('cn_gigadb', 'GigaDB', 'CN', 'deposito', ['GigaDB', 'gigadb.org']),
 D('cn_gitee', 'Gitee', 'CN', 'codigo', ['gitee.com', 'Gitee']),
 # Brasil
 D('br_scielo', 'SciELO Data', 'BR', 'deposito', ['SciELO Data', 'data.scielo.org']),
 D('br_inst', 'Repositórios institucionais brasileiros', 'BR', 'deposito', ['redu.unicamp.br', 'Repositório de Dados de Pesquisa da Unicamp', 'arcadados.fiocruz.br', 'Arca Dados', 'redape.dados.embrapa.br', 'Redape', 'bdc.c3sl.ufpr.br', 'aleia.ibict.br', 'depositadados.ibict.br', 'Deposita Dados', 'repositoriopesquisas.ibict.br', 'repositorio.uspdigital.usp.br', 'Repositório de Dados Científicos da USP', 'repositoriodatasharingfapesp', 'FAPESP COVID-19 Data Sharing', 'repositorio.unesp.br', 'repositorio.ufscar.br', 'domusdados.unifesp.br', 'dataverse.fgv.br', 'dadosdepesquisa.ufg.br', 'rdados.udesc.br', 'cedap.ufrgs.br', 'ppbio.inpa.gov.br', 'dataverse.ideal.ufpb.br', 'sibbr.gov.br', 'attodata.org']),
 # Estados Unidos
 D('us_sra', 'Sequence Read Archive', 'US', 'deposito', ['Sequence Read Archive', 'ncbi.nlm.nih.gov/sra'], ['PRJNA*']),
 D('us_geo', 'Gene Expression Omnibus', 'US', 'deposito', ['Gene Expression Omnibus', 'ncbi.nlm.nih.gov/geo']),
 D('us_genbank', 'GenBank', 'US', 'deposito', ['GenBank']),
 D('us_ncbi', 'NCBI, menção genérica', 'US', 'deposito', ['NCBI', 'ncbi.nlm.nih.gov', 'dbGaP']),
 D('us_dryad', 'Dryad', 'US', 'deposito', ['Dryad', 'datadryad']),
 D('us_osf', 'Open Science Framework', 'US', 'deposito', ['Open Science Framework', 'osf.io']),
 D('us_harvard', 'Harvard Dataverse', 'US', 'deposito', ['Harvard Dataverse', 'dataverse.harvard.edu']),
 D('us_kaggle', 'Kaggle', 'US', 'deposito', ['Kaggle']),
 D('us_synapse', 'Synapse', 'US', 'deposito', ['synapse.org']),
 D('us_physionet', 'PhysioNet', 'US', 'deposito', ['PhysioNet']),
 D('us_openneuro', 'OpenNeuro', 'US', 'deposito', ['OpenNeuro']),
 D('us_vivli', 'Vivli', 'US', 'deposito', ['Vivli']),
 D('us_icpsr', 'ICPSR', 'US', 'deposito', ['ICPSR']),
 D('us_massive', 'MassIVE', 'US', 'deposito', ['MassIVE', 'massive.ucsd.edu']),
 D('us_metabo', 'Metabolomics Workbench', 'US', 'deposito', ['Metabolomics Workbench']),
 D('us_tcia', 'The Cancer Imaging Archive', 'US', 'deposito', ['Cancer Imaging Archive']),
 D('us_outros', 'Outros repositórios dos EUA', 'US', 'deposito', ['FlowRepository', 'MorphoSource', 'IEEE DataPort', 'ieee-dataport', 'NIMH Data Archive', 'nda.nih.gov', 'DANDI', 'ImmPort', 'Qualitative Data Repository', 'Mountain Scholar', 'Texas Data Repository', 'Deep Blue Data']),
 D('us_github', 'GitHub', 'US', 'codigo', ['GitHub']),
 D('us_codigo', 'GitLab, Bitbucket, Code Ocean, Hugging Face', 'US', 'codigo', ['GitLab', 'Bitbucket', 'Code Ocean', 'codeocean', 'Hugging Face', 'huggingface']),
 # Organizações internacionais e consórcios
 D('int_zenodo', 'Zenodo (CERN)', 'INT', 'deposito', ['Zenodo']),
 D('int_ena', 'European Nucleotide Archive (EMBL-EBI)', 'INT', 'deposito', ['European Nucleotide Archive', 'ebi.ac.uk/ena'], ['PRJEB*']),
 D('int_ega', 'European Genome-phenome Archive', 'INT', 'deposito', ['European Genome-phenome Archive', 'ega-archive.org']),
 D('int_biostudies', 'ArrayExpress e BioStudies (EMBL-EBI)', 'INT', 'deposito', ['ArrayExpress', 'BioStudies']),
 D('int_pride', 'PRIDE (EMBL-EBI)', 'INT', 'deposito', ['PRIDE Archive', 'PRIDE database', 'PRIDE partner repository', 'PRIDE repository', 'ebi.ac.uk/pride']),
 D('int_px', 'ProteomeXchange, menção ao consórcio', 'INT', 'deposito', ['ProteomeXchange']),
 D('int_ebi', 'MetaboLights, EMDB, EMPIAR, BioImage Archive (EMBL-EBI)', 'INT', 'deposito', ['MetaboLights', 'Electron Microscopy Data Bank', 'EMPIAR', 'BioImage Archive']),
 D('int_pdb', 'Protein Data Bank (wwPDB)', 'INT', 'deposito', ['Protein Data Bank']),
 # Reino Unido, Países Baixos, Alemanha
 D('gb_figshare', 'figshare (Digital Science)', 'GB', 'deposito', ['figshare']),
 D('gb_ukds', 'UK Data Service e repositórios britânicos', 'GB', 'deposito', ['UK Data Service', 'ukdataservice', 'UK Data Archive', 'NERC Environmental Information Data Centre', 'Apollo - University of Cambridge', 'Oxford University Research Archive']),
 D('nl_mendeley', 'Mendeley Data (Elsevier)', 'NL', 'deposito', ['Mendeley Data', 'data.mendeley.com']),
 D('nl_outros', 'DataverseNL, 4TU, DANS', 'NL', 'deposito', ['DataverseNL', 'dataverse.nl', '4TU.ResearchData', 'data.4tu.nl', 'DANS EASY', 'DANS Data Station', 'dans.knaw.nl']),
 D('de_pangaea', 'PANGAEA', 'DE', 'deposito', ['PANGAEA', 'pangaea.de']),
 D('de_gisaid', 'GISAID', 'DE', 'deposito', ['GISAID']),
 D('de_outros', 'Outros repositórios alemães', 'DE', 'deposito', ['edmond.mpg.de', 'heiDATA', 'GFBio', 'radar-service.eu', 'gin.g-node.org', 'Open Research Data ZALF', 'DaRUS', 'Leibniz-ZMT']),
 # Demais países de comparação
 D('jp_ddbj', 'DNA Data Bank of Japan', 'JP', 'deposito', ['DNA Data Bank of Japan', 'DDBJ', 'Japanese Genotype-phenotype Archive'], ['PRJDB*']),
 D('jp_jpost', 'jPOST', 'JP', 'deposito', ['jPOST', 'jpostdb.org']),
 D('kr_kbds', 'K-BDS, KoNA, KOBIC', 'KR', 'deposito', ['Korea BioData Station', 'K-BDS', 'kbds.re.kr', 'Korean Nucleotide Archive', 'KoNA', 'KOBIC', 'Clinical and Omics Data Archive']),
 D('in_ibdc', 'Indian Biological Data Centre', 'IN', 'deposito', ['Indian Biological Data Centre', 'Indian Biological Data Center', 'IBDC', 'Indian Nucleotide Data Archive']),
 D('za_rep', 'Repositórios sul-africanos', 'ZA', 'deposito', ['DataFirst', 'datafirst.uct.ac.za', 'SAEON', 'ZivaHub', 'South African Data Archive']),
 D('mx_rep', 'Repositórios mexicanos', 'MX', 'deposito', ['Repositorio Nacional CONACYT', 'repositorionacionalcti.mx', 'Repositorio Institucional de la UNAM', 'datos.unam.mx']),
 D('ar_rep', 'Repositórios argentinos', 'AR', 'deposito', ['CONICET Digital', 'ri.conicet.gov.ar', 'Repositorio de Datos Académicos', 'rdu.unc.edu.ar', 'datos.conicet.gov.ar']),
 D('au_rep', 'Repositórios australianos', 'AU', 'deposito', ['Australian Data Archive', 'Research Data Australia', 'data.csiro.au', 'CSIRO Data Access Portal', 'Monash University Research Repository', 'bridges.monash.edu']),
 D('ca_rep', 'Borealis e FRDR', 'CA', 'deposito', ['borealisdata.ca', 'Scholars Portal Dataverse', 'Federated Research Data Repository', 'frdr-dfdr.ca']),
 D('fr_rep', 'Recherche Data Gouv, INRAE, SEANOE', 'FR', 'deposito', ['Recherche Data Gouv', 'recherche.data.gouv.fr', 'data.inrae.fr', 'SEANOE', 'entrepot.recherche.data.gouv.fr']),
 D('it_rep', 'Repositórios italianos', 'IT', 'deposito', ['UNIMI Dataverse', 'dataverse.unimi.it', 'researchdata.cab.unipd.it', 'AMSActa', 'amsacta.unibo.it']),
 D('es_rep', 'DIGITAL.CSIC, e-cienciaDatos, CORA', 'ES', 'deposito', ['DIGITAL.CSIC', 'digital.csic.es', 'e-cienciaDatos', 'edatos.consorciomadrono.es', 'CORA.RDR', 'dataverse.csuc.cat']),
]
ids = [d['id'] for d in DIC]; assert len(ids) == len(set(ids))
json.dump({'versao': '1.0', 'entradas': DIC}, open('dicionario_repositorios_v1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('entradas:', len(DIC), '| frases:', sum(len(d['frases']) for d in DIC), '| curingas:', sum(len(d['curingas']) for d in DIC))
print('sha256:', hashlib.sha256(open('dicionario_repositorios_v1.json', 'rb').read()).hexdigest())
def clausula(d, escopo):
    pre = 'DATA_AVAILABILITY:' if escopo == 'secao' else ''
    return [f'{pre}"{f}"' for f in d['frases']] + [f'{pre}{c}' for c in d['curingas']]
def ou(entradas, escopo): return '(' + ' OR '.join(t for d in entradas for t in clausula(d, escopo)) + ')'
UA = {'User-Agent': 'liinc-sovereignty/1.0 (mailto:contato@exemplo.org)'}
def post(q):
    data = urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': 1, 'resultType': 'idlist'}).encode()
    req = urllib.request.Request('https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST', data=data, headers={**UA, 'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())['hitCount']
dep = [d for d in DIC if d['classe'] == 'deposito']
CN = '(AFF:"China" NOT AFF:"Taiwan")'
t = time.time()
qa = f'{CN} AND PUB_YEAR:2024 AND {ou(dep, "secao")}'
print('tamanho da consulta agregada:', len(qa))
print('CN 2024, seção de dados, qualquer repositório do núcleo:', post(qa), round(time.time() - t, 1), 's')
print('CN 2024, seção de dados, repositório chinês:', post(f'{CN} AND PUB_YEAR:2024 AND {ou([d for d in dep if d["jurisdicao"] == "CN"], "secao")}'))
print('teste de curinga com campo (CN 2024):', post(f'{CN} AND PUB_YEAR:2024 AND (DATA_AVAILABILITY:PRJCA*)'), '| sem campo:', post(f'{CN} AND PUB_YEAR:2024 AND (PRJCA*)'))

# %% célula 17
import os, json, csv, time, hashlib, urllib.request, urllib.parse, threading
from concurrent.futures import ThreadPoolExecutor
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CAC = os.path.join(WD, '.cache', 'liinc', 'coleta'); os.makedirs(CAC, exist_ok=True)
raw = open(os.path.join(WD, 'dicionario_repositorios_v1.json'), 'rb').read()
assert hashlib.sha256(raw).hexdigest() == '314769649fe0e04dbcc1b564ae484f4a228961b82c43d5cffe653bb0330cb06b', 'dicionário diferente do registrado'
DIC = json.loads(raw)['entradas']
AFF = {
 'CN': '(AFF:"China" NOT AFF:"Taiwan")', 'BR': '(AFF:"Brazil" OR AFF:"Brasil")', 'IN': '(AFF:"India")', 'ZA': '(AFF:"South Africa")',
 'MX': '((AFF:"Mexico" OR AFF:"México") NOT AFF:"New Mexico")', 'AR': '(AFF:"Argentina")', 'KR': '(AFF:"Korea" NOT AFF:"North Korea")', 'JP': '(AFF:"Japan")',
 'DE': '(AFF:"Germany" OR AFF:"Deutschland")', 'GB': '(AFF:"United Kingdom" OR AFF:"UK" OR AFF:"Scotland" OR AFF:"Wales" OR (AFF:"England" NOT AFF:"New England"))',
 'FR': '(AFF:"France")', 'IT': '(AFF:"Italy" OR AFF:"Italia")', 'ES': '(AFF:"Spain" OR AFF:"España")', 'US': '(AFF:"USA" OR AFF:"U.S.A." OR AFF:"United States")',
 'CA': '(AFF:"Canada")', 'AU': '(AFF:"Australia")'}
ANOS = {'qualquer_secao': range(2010, 2027), 'secao_dados': range(2016, 2027)}
FIN = '(GRANT_AGENCY:"National Natural Science Foundation of China" OR ACK_FUND:"National Natural Science Foundation" OR ACK_FUND:"National Key Research and Development Program" OR ACK_FUND:"National Key R&D Program")'
SECAO = '(DATA_AVAILABILITY:data OR DATA_AVAILABILITY:available OR DATA_AVAILABILITY:request)'
def termos(d, escopo):
    pre = 'DATA_AVAILABILITY:' if escopo == 'secao_dados' else ''
    return [f'{pre}"{f}"' for f in d['frases']] + [f'{pre}{c}' for c in d['curingas']]
def ou(ents, escopo): return '(' + ' OR '.join(t for d in ents for t in termos(d, escopo)) + ')'
dep = [d for d in DIC if d['classe'] == 'deposito']; cod = [d for d in DIC if d['classe'] == 'codigo']
EBI = {'int_ena', 'int_ega', 'int_biostudies', 'int_pride', 'int_ebi'}
jobs = []  # (pais, ano, escopo, medida, estrato, consulta)
def add(p, a, e, m, s, base, extra):
    ft = ' AND HAS_FT:y' if e != 'secao_dados' else ''
    jobs.append((p, a, e, m, s, f'{base} AND PUB_YEAR:{a}{ft}' + (f' AND {extra}' if extra else '')))
for p, aff in AFF.items():
    dom = [d for d in dep if d['jurisdicao'] == p]; ndom = [d for d in dep if d['jurisdicao'] != p]
    for a in ANOS['qualquer_secao']:
        add(p, a, 'qualquer_secao', 'texto_completo', 'todos', aff, '')
        add(p, a, 'qualquer_secao', 'com_secao_dados', 'todos', aff, SECAO)
    for e, anos in ANOS.items():
        for a in anos:
            add(p, a, e, 'qualquer_repositorio', 'todos', aff, ou(dep, e))
            add(p, a, e, 'repositorio_domestico', 'todos', aff, ou(dom, e))
            add(p, a, e, 'repositorio_nao_domestico', 'todos', aff, ou(ndom, e))
            add(p, a, e, 'plataforma_codigo', 'todos', aff, ou(cod, e))
            if p == 'GB': add(p, a, e, 'repositorio_domestico_com_ebi', 'todos', aff, ou(dom + [d for d in dep if d['id'] in EBI], e))
            for d in DIC: add(p, a, e, 'entrada:' + d['id'], 'todos', aff, ou([d], e))
# estratos: financiamento público nacional (China) e artigos sem coautoria dos outros 15 países (China e Brasil)
for est, base in [('com_financiamento_nacional', f'{AFF["CN"]} AND {FIN}'), ('sem_financiamento_nacional', f'({AFF["CN"]} NOT {FIN})')]:
    dom = [d for d in dep if d['jurisdicao'] == 'CN']; ndom = [d for d in dep if d['jurisdicao'] != 'CN']
    for a in ANOS['qualquer_secao']:
        add('CN', a, 'qualquer_secao', 'texto_completo', est, base, ''); add('CN', a, 'qualquer_secao', 'com_secao_dados', est, base, SECAO)
    for e, anos in ANOS.items():
        for a in anos:
            add('CN', a, e, 'qualquer_repositorio', est, base, ou(dep, e)); add('CN', a, e, 'repositorio_domestico', est, base, ou(dom, e)); add('CN', a, e, 'repositorio_nao_domestico', est, base, ou(ndom, e))
for p in ['CN', 'BR']:
    outros = '(' + ' OR '.join(v for k, v in AFF.items() if k != p) + ')'
    base = f'({AFF[p]} NOT {outros})'
    dom = [d for d in dep if d['jurisdicao'] == p]; ndom = [d for d in dep if d['jurisdicao'] != p]
    for a in ANOS['qualquer_secao']: add(p, a, 'qualquer_secao', 'texto_completo', 'sem_coautoria_dos_15', base, '')
    for e, anos in ANOS.items():
        for a in anos:
            add(p, a, e, 'qualquer_repositorio', 'sem_coautoria_dos_15', base, ou(dep, e)); add(p, a, e, 'repositorio_domestico', 'sem_coautoria_dos_15', base, ou(dom, e)); add(p, a, e, 'repositorio_nao_domestico', 'sem_coautoria_dos_15', base, ou(ndom, e))
print('consultas planejadas:', len(jobs), flush=True)
UA = {'User-Agent': 'liinc-sovereignty/1.0 (mailto:contato@exemplo.org)', 'Content-Type': 'application/x-www-form-urlencoded'}
URL = 'https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST'
def conta(q):
    h = hashlib.sha1(q.encode()).hexdigest(); p = os.path.join(CAC, h + '.json')
    if os.path.exists(p):
        try: return h, json.load(open(p))['hitCount']
        except Exception: pass
    data = urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': 1, 'resultType': 'idlist'}).encode()
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, data=data, headers=UA), timeout=90) as r:
                n = json.loads(r.read())['hitCount']
            json.dump({'hitCount': n, 'consulta': q, 'quando': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}, open(p, 'w'))
            return h, n
        except Exception:
            time.sleep(4 * (k + 1))
    return h, None
def grava(res, nome='coleta_contagens.csv'):
    with open(nome, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['pais', 'ano', 'escopo', 'medida', 'estrato', 'n', 'consulta_sha1'])
        for (p, a, e, m, s, q), (h, n) in zip(jobs, res): w.writerow([p, a, e, m, s, '' if n is None else n, h])
t0 = time.time(); res = [None] * len(jobs); feitas = 0
with ThreadPoolExecutor(8) as ex:
    for i, r in enumerate(ex.map(conta, [j[5] for j in jobs])):
        res[i] = r; feitas += 1
        if feitas % 1000 == 0:
            print(feitas, 'de', len(jobs), '|', round((time.time() - t0) / 60, 1), 'min', flush=True)
            try: host.progress(feitas, len(jobs), 'consultas')
            except Exception: pass
        if feitas % 4000 == 0: grava([x if x else ('', None) for x in res])
falt = [i for i, r in enumerate(res) if r[1] is None]
print('primeira passada concluída; sem resposta:', len(falt), flush=True)
for i in falt: res[i] = conta(jobs[i][5])
grava(res)
falt = sum(1 for r in res if r[1] is None)
print('coleta concluída:', len(jobs), 'consultas; sem resposta:', falt, '| tempo total:', round((time.time() - t0) / 60, 1), 'min')

# %% célula 18
import numpy as np, pandas as pd, os, json
WD = os.environ.get('CS_WORKDIR', os.getcwd())
c = pd.read_csv(os.path.join(WD, 'coleta_contagens.csv'))
assert c['n'].notna().all() and len(c) == 30130
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200); pd.set_option('display.float_format', lambda v: f'{v:.3f}')
ag = c[~c['medida'].str.startswith('entrada:')]
P = ag.pivot_table(index=['pais', 'ano', 'escopo', 'estrato'], columns='medida', values='n', aggfunc='first').reset_index()
tod = P[P.estrato == 'todos'].copy()
tod['prop_dom'] = tod['repositorio_domestico'] / tod['qualquer_repositorio']
# volumes
ft = tod[tod.escopo == 'qualquer_secao']
print('artigos com texto completo, soma país-ano (contagem inteira, 16 países, 2010-2026):', int(ft['texto_completo'].sum()))
print('  China:', int(ft[ft.pais == 'CN']['texto_completo'].sum()), '| Brasil:', int(ft[ft.pais == 'BR']['texto_completo'].sum()))
print('artigos com seção de dados, soma país-ano:', int(ft['com_secao_dados'].sum()), '| China:', int(ft[ft.pais == 'CN']['com_secao_dados'].sum()), '| Brasil:', int(ft[ft.pais == 'BR']['com_secao_dados'].sum()))
sd = tod[tod.escopo == 'secao_dados']
print('artigos com menção a repositório do núcleo na seção de dados, 2016-2026, soma:', int(sd['qualquer_repositorio'].sum()), '| China:', int(sd[sd.pais == 'CN']['qualquer_repositorio'].sum()), '| Brasil:', int(sd[sd.pais == 'BR']['qualquer_repositorio'].sum()))
def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; den = 1 + z * z / n; cen = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return cen - h, cen + h
# H1 Brasil e, ao lado, China
for cc in ['BR', 'CN']:
    t = sd[sd.pais == cc][['ano', 'qualquer_repositorio', 'repositorio_domestico', 'repositorio_nao_domestico', 'prop_dom']].copy()
    ci = [wilson(k, n) for k, n in zip(t['repositorio_domestico'], t['qualquer_repositorio'])]
    t['ic_inf'] = [x[0] for x in ci]; t['ic_sup'] = [x[1] for x in ci]
    print(f'\n== {cc}: seção de dados, artigos com menção a repositório doméstico / qualquer repositório'); print(t.to_string(index=False))
qs = tod[tod.escopo == 'qualquer_secao']
print('\n== qualquer seção, proporção doméstica por ano'); print(qs.pivot(index='ano', columns='pais', values='prop_dom')[['CN', 'BR', 'US', 'GB', 'DE', 'FR', 'JP', 'KR', 'IN']].to_string())
print('\n== seção de dados, proporção doméstica por ano'); print(sd.pivot(index='ano', columns='pais', values='prop_dom').to_string())
tod.to_csv('painel_pais_ano.csv', index=False)

# %% célula 19
def elogit(d, a): return np.log((d + 0.5) / (a - d + 0.5))
COMP = ['IN', 'ZA', 'MX', 'AR', 'KR', 'JP', 'DE', 'GB', 'FR', 'IT', 'ES', 'US', 'CA', 'AU']
res = {}
for esc, ano0 in [('secao_dados', 2016), ('qualquer_secao', 2010)]:
    t = tod[tod.escopo == esc]
    Y = t.assign(y=elogit(t['repositorio_domestico'], t['qualquer_repositorio'])).pivot(index='ano', columns='pais', values='y')
    S = t.pivot(index='ano', columns='pais', values='prop_dom')
    anos = list(Y.index)
    def did(trat, grupo, pre, pos, M=Y):
        return (M.loc[pos, trat].mean() - M.loc[pre, trat].mean()) - (M.loc[pos, grupo].mean(axis=1).mean() - M.loc[pre, grupo].mean(axis=1).mean())
    pre = [a for a in anos if a <= 2017]; pos = [a for a in anos if a >= 2018]
    # estudo de evento: (y_CN,k - y_CN,2017) - média dos comparadores (y_k - y_2017)
    ev = (Y['CN'] - Y.loc[2017, 'CN']) - (Y[COMP].sub(Y.loc[2017, COMP], axis=1)).mean(axis=1)
    d_cn = did('CN', COMP, pre, pos)
    plac = {p: did(p, [q for q in COMP if q != p], pre, pos) for p in COMP}
    rank = 1 + sum(abs(v) >= abs(d_cn) for v in plac.values())
    d_cn_pp = did('CN', COMP, pre, pos, S)
    d_br = did('BR', COMP, pre, pos); d_br_pp = did('BR', COMP, pre, pos, S)
    print(f'\n===== escopo: {esc} | pré {pre[0]}-{pre[-1]} | pós {pos[0]}-{pos[-1]}')
    print('estudo de evento (logit, ref. 2017):', {int(k): round(float(v), 2) for k, v in ev.items()})
    print(f'DiD China (logit): {d_cn:.3f} | em pontos percentuais da proporção: {100 * d_cn_pp:.1f} | posição na permutação: {rank} de {len(COMP) + 1} (p = {rank / (len(COMP) + 1):.3f})')
    print('placebos (logit):', {k: round(float(v), 2) for k, v in sorted(plac.items(), key=lambda kv: -abs(kv[1]))})
    print(f'DiD Brasil (logit): {d_br:.3f} | em p.p.: {100 * d_br_pp:.2f}')
    if esc == 'qualquer_secao':
        # placebo temporal: tratamento fictício em 2015, só com anos até 2017
        d_pl = did('CN', COMP, [a for a in anos if a <= 2014], [2015, 2016, 2017])
        plac_t = {p: did(p, [q for q in COMP if q != p], [a for a in anos if a <= 2014], [2015, 2016, 2017]) for p in COMP}
        rk = 1 + sum(abs(v) >= abs(d_pl) for v in plac_t.values())
        print(f'placebo temporal (tratamento fictício em 2015, dados até 2017): DiD logit {d_pl:.3f}, posição {rk} de {len(COMP) + 1}')
        # ajuste por tendência anterior: tendência linear do contraste China - comparadores em 2012-2017, extrapolada
        contr = Y['CN'] - Y[COMP].mean(axis=1)
        xp = np.array([a for a in anos if 2012 <= a <= 2017]); b1, b0 = np.polyfit(xp, contr.loc[xp].values, 1)
        desv = {int(a): round(float(contr.loc[a] - (b0 + b1 * a)), 2) for a in pos}
        print(f'tendência anterior do contraste (logit por ano, 2012-2017): {b1:.3f}; desvio do observado em relação à tendência extrapolada:', desv)
        sl_pos = np.polyfit(np.array(pos), contr.loc[pos].values, 1)[0]
        print(f'inclinação do contraste no pós-período (logit por ano): {sl_pos:.3f}')
        # controle sintético na proporção (níveis), pesos no simplex, pré 2010-2017
        X0 = S.loc[pre, COMP].values; x1 = S.loc[pre, 'CN'].values
        w = np.ones(len(COMP)) / len(COMP)
        def proj(v):
            u = np.sort(v)[::-1]; css = np.cumsum(u); rho = np.nonzero(u * np.arange(1, len(v) + 1) > (css - 1))[0][-1]; th = (css[rho] - 1) / (rho + 1); return np.maximum(v - th, 0)
        L = np.linalg.norm(X0, 2) ** 2
        for _ in range(20000): w = proj(w - (X0.T @ (X0 @ w - x1)) / L)
        sint = S[COMP].values @ w; gap = S['CN'].values - sint
        rm_pre = np.sqrt(np.mean(gap[:len(pre)] ** 2)); rm_pos = np.sqrt(np.mean(gap[len(pre):] ** 2))
        print('controle sintético: pesos', {p: round(float(x), 3) for p, x in zip(COMP, w) if x > 0.001}, f'| REQM pré {rm_pre:.4f} | REQM pós {rm_pos:.4f} | razão {rm_pos / rm_pre:.1f}')
        print('  diferença China - sintético (p.p.):', {int(a): round(100 * float(g), 1) for a, g in zip(anos, gap)})
    res[esc] = {'evento': ev, 'did': d_cn, 'did_pp': d_cn_pp, 'rank': rank}
# H3: estratos de financiamento (China) e sem coautoria
print('\n===== H3 e robustez por estrato (seção de dados)')
est = P[(P.escopo == 'secao_dados') & (P.pais.isin(['CN', 'BR']))].copy(); est['prop'] = est['repositorio_domestico'] / est['qualquer_repositorio']
print(est.pivot_table(index='ano', columns=['pais', 'estrato'], values='prop').to_string())
print(est.pivot_table(index='ano', columns=['pais', 'estrato'], values='qualquer_repositorio').to_string())
e2 = est[est.pais == 'CN'].assign(y=lambda d: elogit(d['repositorio_domestico'], d['qualquer_repositorio'])).pivot(index='ano', columns='estrato', values='y')
tri = (e2.loc[2018:, 'com_financiamento_nacional'].mean() - e2.loc[:2017, 'com_financiamento_nacional'].mean()) - (e2.loc[2018:, 'sem_financiamento_nacional'].mean() - e2.loc[:2017, 'sem_financiamento_nacional'].mean())
print(f'H3, diferença das variações (logit), com financiamento menos sem financiamento: {tri:.3f}')
e3 = P[(P.escopo == 'qualquer_secao') & (P.pais == 'CN') & P.estrato.isin(['com_financiamento_nacional', 'sem_financiamento_nacional'])].assign(y=lambda d: elogit(d['repositorio_domestico'], d['qualquer_repositorio'])).pivot(index='ano', columns='estrato', values='y')
tri2 = (e3.loc[2018:, 'com_financiamento_nacional'].mean() - e3.loc[:2017, 'com_financiamento_nacional'].mean()) - (e3.loc[2018:, 'sem_financiamento_nacional'].mean() - e3.loc[:2017, 'sem_financiamento_nacional'].mean())
print(f'H3 em qualquer seção (2010-2026): {tri2:.3f}')

# %% célula 20
import re, pickle
if 'tri' not in globals(): tri = pd.read_pickle(os.path.join(WD, '.cache', 'liinc', 'tri.pkl'))
DICJ = json.load(open(os.path.join(WD, 'dicionario_repositorios_v1.json'), encoding='utf-8'))['entradas']
PRINC = {'cn_gsa': r'^Genome Sequence Archive$', 'cn_ngdc': r'^National Genomics Data Center$', 'cn_cngb': r'^CNGBdb$', 'cn_node': r'^National Omics Data Encyclopedia$', 'cn_scidb': r'^ScienceDB$', 'cn_iprox': r'iProX',
 'cn_tpdc': r'^National Tibetan Plateau', 'cn_nmdc': r'^National Microbiology Data Center$', 'cn_pku': r'^Peking University Open Research Data$', 'cn_terra': r'^Data Sharing Infrastructure of Earth System', 'cn_outros': r'^Scientific Data Center of CAS', 'cn_gigadb': r'^GigaDB$', 'cn_gitee': r'^Gitee',
 'br_scielo': r'^SciELO Data$', 'br_inst': r'^REDU - Unicamp', 'us_sra': r'^Sequence Read Archive$', 'us_geo': r'^Gene Expression Omnibus$', 'us_genbank': r'^GenBank$', 'us_ncbi': r'^NCBI$', 'us_dryad': r'^DRYAD$', 'us_osf': r'^Open Science Framework$',
 'us_harvard': r'^Harvard Dataverse$', 'us_kaggle': r'^Kaggle$', 'us_synapse': r'^Synapse$', 'us_physionet': r'^PhysioNet$', 'us_openneuro': r'^OpenNeuro$', 'us_vivli': r'^Vivli$', 'us_icpsr': r'^Inter-university Consortium', 'us_massive': r'^Mass Spectrometry Interactive',
 'us_metabo': r'^Metabolomics Workbench', 'us_tcia': r'^The Cancer Imaging Archive$', 'us_outros': r'^FlowRepository$', 'us_github': r'^GitHub$', 'us_codigo': r'^GitLab$|^Bitbucket$', 'int_zenodo': r'^Zenodo$', 'int_ena': r'^European Nucleotide Archive$',
 'int_ega': r'European Genome-phenome Archive$', 'int_biostudies': r'^BioStudies$', 'int_pride': r'^PRIDE|PRoteomics IDEntifications', 'int_px': r'^ProteomeXchange$', 'int_ebi': r'^MetaboLights$', 'int_pdb': r'^Worldwide Protein Data Bank$', 'gb_figshare': r'^figshare$',
 'gb_ukds': r'^UK Data Service$', 'nl_mendeley': r'^Mendeley Data$', 'nl_outros': r'^DataverseNL$', 'de_pangaea': r'^PANGAEA$', 'de_gisaid': r'^GISAID$', 'de_outros': r'^Edmond$', 'jp_ddbj': r'^DNA Data Bank of Japan$', 'jp_jpost': r'^jPOSTrepo$',
 'kr_kbds': r'K-BDS|Korea BioData|KOBIC|Korean Nucleotide', 'in_ibdc': r'Indian Biological Data|IBDC', 'za_rep': r'^DataFirst$', 'mx_rep': r'Repositorio Nacional|UNAM', 'ar_rep': r'CONICET', 'au_rep': r'^Australian Data Archive$', 'ca_rep': r'^Borealis$',
 'fr_rep': r'^Recherche Data Gouv', 'it_rep': r'UNIMI|Università degli Studi di Milano', 'es_rep': r'^DIGITAL\.CSIC$|^Digital\.CSIC$'}
linhas = []
for d in DICJ:
    m = tri[tri['nome'].str.contains(PRINC[d['id']], regex=True, case=True)]
    if len(m) == 0: linhas.append((d['id'], '', '', '', '')); continue
    r = m.sort_values('solto', ascending=False).iloc[0]
    linhas.append((d['id'], r['nome'][:34], r['acesso_dados'], r['licencas'][:60], r['tipos_instituicao'][:30]))
print('\n'.join('|'.join(x) for x in linhas))
ab = pd.DataFrame(linhas, columns=['entrada', 're3data_nome', 'acesso', 'licencas', 'tipo_inst'])
ab.to_pickle(os.path.join(WD, '.cache', 'liinc', 'abertura_re3data.pkl'))

# %% célula 21
import glob
print(type(tri))
if isinstance(tri, pd.DataFrame): print(tri.shape, list(tri.columns)); print(tri.head(3).to_string())
elif isinstance(tri, dict): print(len(tri), list(tri.items())[:3])
else: print(repr(tri)[:600])
print(sorted(os.listdir(os.path.join(WD, '.cache', 'liinc')))[:40])
r3 = pd.read_csv(os.path.join(WD, 're3data_registros.csv')); print(r3.shape, list(r3.columns)); print(r3.head(2).to_string())

# %% célula 22
h3_tripla_secao, h3_tripla_qualquer = float(tri), float(tri2)   # guarda os valores de H3 sob nomes próprios
DICJ = json.load(open(os.path.join(WD, 'dicionario_repositorios_v1.json'), encoding='utf-8'))
DICJ = DICJ['entradas'] if isinstance(DICJ, dict) else DICJ
PRINC = {'cn_gsa': r'^Genome Sequence Archive', 'cn_ngdc': r'National Genomics Data Center', 'cn_cngb': r'CNGB', 'cn_node': r'National Omics Data Encyclopedia', 'cn_scidb': r'^ScienceDB|Science Data Bank', 'cn_iprox': r'iProX',
 'cn_tpdc': r'Tibetan Plateau', 'cn_nmdc': r'National Microbiology Data Center', 'cn_pku': r'Peking University Open', 'cn_terra': r'Earth System Science|GeoData', 'cn_outros': r'Scientific Data Center|CASDC', 'cn_gigadb': r'^GigaDB', 'cn_gitee': r'^Gitee',
 'br_scielo': r'SciELO Data', 'br_inst': r'REDU|Unicamp', 'us_sra': r'Sequence Read Archive', 'us_geo': r'^Gene Expression Omnibus', 'us_genbank': r'^GenBank', 'us_ncbi': r'^NCBI$|^BioProject', 'us_dryad': r'^DRYAD|^Dryad', 'us_osf': r'Open Science Framework',
 'us_harvard': r'^Harvard Dataverse', 'us_kaggle': r'^Kaggle', 'us_synapse': r'^Synapse', 'us_physionet': r'^PhysioNet', 'us_openneuro': r'^OpenNeuro', 'us_vivli': r'^Vivli', 'us_icpsr': r'^Inter-university Consortium|^ICPSR', 'us_massive': r'^MassIVE|Mass Spectrometry Interactive',
 'us_metabo': r'Metabolomics Workbench', 'us_tcia': r'Cancer Imaging Archive', 'us_outros': r'^FlowRepository', 'us_github': r'^GitHub', 'us_codigo': r'^GitLab|^Bitbucket', 'int_zenodo': r'^Zenodo', 'int_ena': r'^European Nucleotide Archive',
 'int_ega': r'European Genome-phenome Archive', 'int_biostudies': r'^BioStudies', 'int_pride': r'^PRIDE|PRoteomics IDEntifications', 'int_px': r'^ProteomeXchange', 'int_ebi': r'^MetaboLights', 'int_pdb': r'Worldwide Protein Data Bank|^RCSB', 'gb_figshare': r'^figshare$|^Figshare$',
 'gb_ukds': r'^UK Data Service|^UK Data Archive', 'nl_mendeley': r'^Mendeley Data', 'nl_outros': r'^DataverseNL|^DANS|^4TU', 'de_pangaea': r'^PANGAEA', 'de_gisaid': r'^GISAID', 'de_outros': r'^Edmond', 'jp_ddbj': r'DNA Data Bank of Japan|^DDBJ', 'jp_jpost': r'jPOST',
 'kr_kbds': r'K-BDS|Korea BioData|KOBIC|Korean Nucleotide', 'in_ibdc': r'Indian Biological Data|IBDC', 'za_rep': r'^DataFirst', 'mx_rep': r'Repositorio Nacional|UNAM', 'ar_rep': r'CONICET', 'au_rep': r'^Australian Data Archive', 'ca_rep': r'^Borealis|Scholars Portal Dataverse',
 'fr_rep': r'Recherche Data Gouv', 'it_rep': r'UNIMI|Studi di Milano', 'es_rep': r'DIGITAL\.CSIC|Digital\.CSIC'}
linhas = []
for d in DICJ:
    m = r3[r3['nome'].astype(str).str.contains(PRINC[d['id']], regex=True)]
    if len(m) == 0: linhas.append((d['id'], d['jurisdicao'], d['classe'], 0, '', '', '', '', '')); continue
    r = m.iloc[0]
    linhas.append((d['id'], d['jurisdicao'], d['classe'], len(m), str(r['nome'])[:30], str(r['paises_instituicao'])[:15], str(r['tipos_instituicao'])[:34], str(r['acesso_dados']), str(r['licencas'])[:48]))
ab = pd.DataFrame(linhas, columns=['entrada', 'jur', 'classe', 'n_reg', 're3data_nome', 'paises', 'tipo_inst', 'acesso', 'licencas'])
print('\n'.join('|'.join(map(str, x)) for x in linhas))

# %% célula 23
for pad in ['iprox', 'geodata.cn', 'kbds|kobic', 'ibdc|rcb.res.in', 'gitee', 'ncbi.nlm.nih.gov/geo', 'datadryad']:
    m = r3[r3['url'].astype(str).str.contains(pad, case=False, regex=True) | r3['nome'].astype(str).str.contains(pad, case=False, regex=True)]
    for r in m.head(4).itertuples(): print(pad, '|', r.nome[:50], '|', r.url, '|', r.paises_instituicao, '|', r.tipos_instituicao, '|', r.acesso_dados, '|', r.licencas)
    if len(m) == 0: print(pad, '| sem registro')

# %% célula 24
D = {d['id']: d for d in DICJ}
for k in ['br_inst', 'br_scielo', 'cn_outros', 'cn_cngb', 'cn_scidb']: print(k, D[k]['frases'], D[k].get('curingas'))
ent = c[c['medida'].str.startswith('entrada:')].copy(); ent['entrada'] = ent['medida'].str.slice(8)
for cc in ['BR', 'CN']:
    for esc in ['secao_dados', 'qualquer_secao']:
        t = ent[(ent.pais == cc) & (ent.escopo == esc) & (ent.estrato == 'todos')].groupby('entrada')['n'].sum().sort_values(ascending=False)
        print(cc, esc, 'soma de todos os anos, 14 maiores e domésticas:'); print('  ', dict(t.head(14))); print('  ', {k: int(v) for k, v in t.items() if k.startswith(cc.lower() + '_')})
print(sorted(ent['estrato'].unique()), sorted(ent['escopo'].unique()))
print([k for k in globals() if 'epmc' in k.lower() or 'conta' in k.lower() or 'consult' in k.lower()])

# %% célula 25
for d in DICJ:
    if d['jurisdicao'] in ('US', 'INT', 'CN', 'GB', 'NL', 'DE', 'JP'): print(d['id'], '|', '; '.join(d['frases']), '|', ','.join(d.get('curingas') or []))
tot = ent[ent.estrato == 'todos'].groupby(['escopo', 'entrada'])['n'].sum().unstack(0).fillna(0).astype(int)
tot['razao'] = tot['qualquer_secao'] / tot['secao_dados'].clip(lower=1)
print(tot.sort_values('razao', ascending=False).head(15).to_string())
un = tod.groupby('escopo')['qualquer_repositorio'].sum(); print(un)

# %% célula 26
import inspect, glob
for f in ['epmc', 'conta']:
    try: print(inspect.getsource(globals()[f]))
    except Exception as ex: print(f, 'sem fonte:', type(ex).__name__, ex)
print([k for k, v in globals().items() if callable(v) and not k.startswith('_') and getattr(v, '__module__', '') == '__main__'])
arqs = glob.glob(os.path.join(WD, '.cache', 'liinc', 'coleta', '*.json')); print(len(arqs))
ach = {}
for a in arqs[:6000]:
    j = json.load(open(a, encoding='utf-8'))
    if not ach: print(list(j.keys()))
    q = j.get('consulta') or j.get('query') or ''
    for alvo in ['us_massive']:
        pass
    k = (len(q) > 3000, 'DATA_AVAILABILITY' in q[:60], 'GRANT_AGENCY' in q, 'NOT (AFF' in q)
    if k not in ach: ach[k] = (os.path.basename(a), q[:400], q[-500:], len(q))
for k, v in ach.items(): print(k, v[0], v[3]); print('   INI:', v[1]); print('   FIM:', v[2])

# %% célula 27
for f in ['clausula', 'ou', 'post', 'um', 'linha', 'pais_tem', 'chave2']:
    try: print(inspect.getsource(globals()[f]))
    except Exception as ex: print(f, 'sem fonte:', type(ex).__name__, ex)
print({k: (type(v).__name__, (len(v) if hasattr(v, '__len__') else v)) for k, v in globals().items() if k.isupper() and not k.startswith('_')})
print(D['kr_kbds']['frases'], D['us_massive'])

# %% célula 28
CD = os.path.join(WD, '.cache', 'liinc', 'coleta')
def qtxt(sha): return json.load(open(os.path.join(CD, sha + '.json'), encoding='utf-8'))['consulta']
for cc, est in [('CN', 'com_financiamento_nacional'), ('CN', 'sem_financiamento_nacional'), ('CN', 'sem_coautoria_dos_15'), ('BR', 'sem_coautoria_dos_15'), ('GB', 'todos')]:
    for esc in ['secao_dados', 'qualquer_secao']:
        for med in ['qualquer_repositorio', 'repositorio_domestico', 'repositorio_nao_domestico']:
            r = c[(c.pais == cc) & (c.ano == 2018) & (c.escopo == esc) & (c.estrato == est) & (c.medida == med)]
            if len(r):
                q = qtxt(r.iloc[0]['consulta_sha1']); i = q.find('PUB_YEAR'); j = q.find('(', i)
                print(cc, est, esc, med, len(q), '|', q[:i + 14 + 14][:0] + q[:j + 60].replace(FIN if 'FIN' in globals() else '§', '<FIN>')[-0:][:700])
r = c[(c.pais == 'CN') & (c.ano == 2018) & (c.medida.isin(['texto_completo', 'com_secao_dados', 'plataforma_codigo']))]
for x in r.itertuples(): print(x.escopo, x.estrato, x.medida, '|', qtxt(x.consulta_sha1)[:400])
r = c[(c.pais == 'GB') & (c.ano == 2018) & (c.medida == 'repositorio_domestico_com_ebi')]
for x in r.itertuples(): print(x.escopo, x.estrato, x.medida, '|', qtxt(x.consulta_sha1)[:900])

# %% célula 29
import hashlib, time, urllib.request, urllib.parse
AFF = {'CN': '(AFF:"China" NOT AFF:"Taiwan")', 'BR': '(AFF:"Brazil" OR AFF:"Brasil")', 'IN': '(AFF:"India")', 'ZA': '(AFF:"South Africa")',
 'MX': '((AFF:"Mexico" OR AFF:"México") NOT AFF:"New Mexico")', 'AR': '(AFF:"Argentina")', 'KR': '(AFF:"Korea" NOT AFF:"North Korea")', 'JP': '(AFF:"Japan")',
 'DE': '(AFF:"Germany" OR AFF:"Deutschland")', 'GB': '(AFF:"United Kingdom" OR AFF:"UK" OR AFF:"Scotland" OR AFF:"Wales" OR (AFF:"England" NOT AFF:"New England"))',
 'FR': '(AFF:"France")', 'IT': '(AFF:"Italy" OR AFF:"Italia")', 'ES': '(AFF:"Spain" OR AFF:"España")', 'US': '(AFF:"USA" OR AFF:"U.S.A." OR AFF:"United States")',
 'CA': '(AFF:"Canada")', 'AU': '(AFF:"Australia")'}
ANOS = {'qualquer_secao': range(2010, 2027), 'secao_dados': range(2016, 2027)}
FIN = '(GRANT_AGENCY:"National Natural Science Foundation of China" OR ACK_FUND:"National Natural Science Foundation" OR ACK_FUND:"National Key Research and Development Program" OR ACK_FUND:"National Key R&D Program")'
ORD = list(AFF)
def prefixo(cc, est):
    if est == 'todos': return AFF[cc]
    if est == 'com_financiamento_nacional': return AFF[cc] + ' AND ' + FIN
    if est == 'sem_financiamento_nacional': return '(' + AFF[cc] + ' NOT ' + FIN + ')'
    if est == 'sem_coautoria_dos_15': return '(' + AFF[cc] + ' NOT (' + ' OR '.join(AFF[o] for o in ORD if o != cc) + '))'
def consulta(cc, est, ano, esc, entradas):
    return prefixo(cc, est) + f' AND PUB_YEAR:{ano}' + (' AND HAS_FT:y' if esc == 'qualquer_secao' else '') + ' AND ' + ou(entradas, 'secao' if esc == 'secao_dados' else 'tudo')
def grupo(med, cc, dic):
    dep = [d for d in dic if d['classe'] == 'deposito']
    if med == 'qualquer_repositorio': return dep
    if med == 'repositorio_domestico': return [d for d in dep if d['jurisdicao'] == cc]
    if med == 'repositorio_nao_domestico': return [d for d in dep if d['jurisdicao'] != cc]
    if med.startswith('entrada:'): return [d for d in dic if d['id'] == med[8:]]
am = c[c.medida.isin(['qualquer_repositorio', 'repositorio_domestico', 'repositorio_nao_domestico', 'entrada:us_massive', 'entrada:cn_gsa'])].sample(400, random_state=1)
ok = sum(hashlib.sha1(consulta(r.pais, r.estrato, r.ano, r.escopo, grupo(r.medida, r.pais, DICJ)).encode()).hexdigest() == r.consulta_sha1 for r in am.itertuples())
print('consultas reconstruídas com hash idêntico:', ok, 'de', len(am))
t2 = pd.read_csv(os.path.join(WD, 're3data_triagem_2024.csv')); print(t2.shape, list(t2.columns)); print(t2.head(3).to_string())

# %% célula 30
RX = os.path.join(WD, '.cache', 'liinc', 're3data'); xs = glob.glob(os.path.join(RX, '*.xml')); print(len(xs), xs[0][-40:])
def envio(p):
    try: s = open(p, encoding='utf-8', errors='replace').read()
    except Exception: return None
    return ' | '.join(sorted(set(re.findall(r'<r3d:dataUploadType>([^<]+)</r3d:dataUploadType>', s))))
up = {os.path.basename(p)[:-4]: envio(p) for p in xs}
t2['envio'] = t2['re3data_id'].map(up); print(t2['envio'].value_counts(dropna=False).head(8).to_dict())
ISO = {'CHN': 'CN', 'BRA': 'BR', 'IND': 'IN', 'ZAF': 'ZA', 'MEX': 'MX', 'ARG': 'AR', 'KOR': 'KR', 'JPN': 'JP', 'DEU': 'DE', 'GBR': 'GB', 'FRA': 'FR', 'ITA': 'IT', 'ESP': 'ES', 'USA': 'US', 'CAN': 'CA', 'AUS': 'AU'}
def jur(s):
    ps = set(str(s).split(' | ')) - {'AAA', 'EEC', 'nan'}
    if len(ps) == 1 and next(iter(ps)) in ISO: return ISO[next(iter(ps))]
    return 'MISTO' if ps else 'INT'
t2['jur'] = t2['paises_instituicao'].map(jur)
RES = {'dx.doi.org', 'doi.org', 'hdl.handle.net', 'handle.net'}
n2 = t2[(t2['mencoes_2024_todos_os_paises'] >= 10) & t2['envio'].fillna('').str.contains('open|restricted') & ~t2['chave_dominio'].isin(RES) & t2['chave_dominio'].notna()].copy()
n2 = n2.sort_values('mencoes_2024_todos_os_paises', ascending=False).drop_duplicates('chave_dominio')   # um domínio conta uma vez, com a jurisdição do registro mais mencionado
print('repositórios no segundo nível:', len(n2)); print(n2['jur'].value_counts().to_dict())
print(n2[['nome', 'chave_dominio', 'jur', 'mencoes_2024_todos_os_paises']].head(25).to_string())
print('tamanho da cláusula com todos os domínios (qualquer seção / seção de dados):', sum(len(k) + 6 for k in n2['chave_dominio']), sum(len(k) + 24 for k in n2['chave_dominio']))

# %% célula 31
import copy, datetime, concurrent.futures as cf
UA2 = {'User-Agent': 'estudo-academico-ufes/1.0 (contato@exemplo.org)'}
def cont2(q):
    p = os.path.join(CD, hashlib.sha1(q.encode()).hexdigest() + '.json')
    if os.path.exists(p):
        try: return json.load(open(p, encoding='utf-8'))['hitCount']
        except Exception: pass
    data = urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': 1, 'resultType': 'idlist'}).encode()
    for k in range(5):
        try:
            req = urllib.request.Request('https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST', data=data, headers={**UA2, 'Content-Type': 'application/x-www-form-urlencoded'})
            with urllib.request.urlopen(req, timeout=90) as r: n = json.loads(r.read())['hitCount']
            json.dump({'hitCount': n, 'consulta': q, 'quando': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}, open(p, 'w', encoding='utf-8')); return n
        except Exception: time.sleep(3 * (k + 1))
    return None
DIC11 = copy.deepcopy(DICJ)
for d in DIC11:
    if d['id'] == 'us_massive': d['frases'] = ['massive.ucsd.edu']
D11 = {d['id']: d for d in DIC11}
ESTR = [(cc, 'todos') for cc in ORD] + [('CN', 'com_financiamento_nacional'), ('CN', 'sem_financiamento_nacional'), ('CN', 'sem_coautoria_dos_15'), ('BR', 'sem_coautoria_dos_15')]
T = []   # (bloco, pais, ano, escopo, medida, estrato, consulta)
for cc, est in ESTR:
    for esc, anos in ANOS.items():
        for a in anos:
            for med in ['qualquer_repositorio', 'repositorio_domestico', 'repositorio_nao_domestico', 'entrada:us_massive']:
                T.append(('correcao_massive', cc, a, esc, med, est, consulta(cc, est, a, esc, grupo(med, cc, DIC11))))
PARES = {'par_genomico_domestico': ['cn_gsa', 'cn_ngdc', 'cn_cngb'], 'par_genomico_todos': ['cn_gsa', 'cn_ngdc', 'cn_cngb', 'us_sra', 'int_ena', 'us_geo', 'us_genbank'], 'par_proteomico_domestico': ['cn_iprox'], 'par_proteomico_todos': ['cn_iprox', 'int_pride']}
for esc, anos in ANOS.items():
    for a in anos:
        for med, ids in PARES.items(): T.append(('pares', 'CN', a, esc, med, 'todos', consulta('CN', 'todos', a, esc, [D11[i] for i in ids])))
BRG = {'unicamp': ['redu.unicamp.br', 'Repositório de Dados de Pesquisa da Unicamp'], 'fiocruz': ['arcadados.fiocruz.br', 'Arca Dados'], 'embrapa': ['redape.dados.embrapa.br', 'Redape'], 'ufpr': ['bdc.c3sl.ufpr.br'],
 'ibict': ['aleia.ibict.br', 'depositadados.ibict.br', 'Deposita Dados', 'repositoriopesquisas.ibict.br'], 'usp': ['repositorio.uspdigital.usp.br', 'Repositório de Dados Científicos da USP'], 'fapesp_covid': ['repositoriodatasharingfapesp', 'FAPESP COVID-19 Data Sharing'],
 'unesp': ['repositorio.unesp.br'], 'ufscar': ['repositorio.ufscar.br'], 'unifesp': ['domusdados.unifesp.br'], 'fgv': ['dataverse.fgv.br'], 'ufg': ['dadosdepesquisa.ufg.br'], 'udesc': ['rdados.udesc.br'], 'ufrgs': ['cedap.ufrgs.br'], 'inpa': ['ppbio.inpa.gov.br'],
 'ufpb': ['dataverse.ideal.ufpb.br'], 'sibbr': ['sibbr.gov.br'], 'attodata': ['attodata.org'], 'scielo_data': ['SciELO Data', 'data.scielo.org']}
assert sorted(f for v in BRG.values() for f in v) == sorted(D['br_inst']['frases'] + D['br_scielo']['frases'])
for esc, (a0, a1) in {'secao_dados': (2016, 2026), 'qualquer_secao': (2010, 2026)}.items():
    for g, fr in BRG.items():
        q = AFF['BR'] + f' AND PUB_YEAR:[{a0} TO {a1}]' + (' AND HAS_FT:y' if esc == 'qualquer_secao' else '') + ' AND ' + ou([{'frases': fr, 'curingas': []}], 'secao' if esc == 'secao_dados' else 'tudo')
        T.append(('brasil_por_repositorio', 'BR', f'{a0}-{a1}', esc, 'repositorio:' + g, 'todos', q))
n2.to_csv('dicionario_nivel2_dominios.csv', index=False)
for cc in ORD:
    dom = [{'frases': list(n2.loc[n2.jur == cc, 'chave_dominio']), 'curingas': []}]; tud = [{'frases': list(n2['chave_dominio']), 'curingas': []}]
    for esc, anos in ANOS.items():
        for a in anos:
            T.append(('nivel2', cc, a, esc, 'nivel2_qualquer', 'todos', consulta(cc, 'todos', a, esc, tud)))
            if dom[0]['frases']: T.append(('nivel2', cc, a, esc, 'nivel2_domestico', 'todos', consulta(cc, 'todos', a, esc, dom)))
print('consultas previstas:', len(T), '| já em cache:', sum(os.path.exists(os.path.join(CD, hashlib.sha1(t[6].encode()).hexdigest() + '.json')) for t in T), '| maior consulta (caracteres):', max(len(t[6]) for t in T))
t0 = time.time()
with cf.ThreadPoolExecutor(8) as ex: R = list(ex.map(lambda t: cont2(t[6]), T))
comp = pd.DataFrame([(t[0], t[1], t[2], t[3], t[4], t[5], r, hashlib.sha1(t[6].encode()).hexdigest()) for t, r in zip(T, R)], columns=['bloco', 'pais', 'ano', 'escopo', 'medida', 'estrato', 'n', 'consulta_sha1'])
comp.to_csv('coleta_complementar_contagens.csv', index=False)
print(f'feito em {(time.time() - t0) / 60:.1f} min | sem resposta:', int(comp['n'].isna().sum()), '| por bloco:', comp.groupby('bloco')['n'].apply(lambda s: int(s.isna().sum())).to_dict())

# %% célula 32
import os, time, glob, json
wd = os.environ.get('CS_WORKDIR', os.getcwd()); cd = os.path.join(wd, '.cache', 'liinc', 'coleta')
agora = time.time(); fs = [(os.path.getmtime(p), p) for p in glob.glob(os.path.join(cd, '*.json'))]
rec = sorted([f for f in fs if agora - f[0] < 3600]); print('total', len(fs), '| gravadas na última hora', len(rec), '| nos últimos 2 min', sum(agora - f[0] < 120 for f in fs))
if rec:
    j = json.load(open(rec[-1][1])); print(round(agora - rec[-1][0]), 's atrás |', len(j['consulta']), 'caracteres |', j['consulta'][:90])
    import collections; print(collections.Counter('longa' if os.path.getsize(p) > 12000 else 'curta' for _, p in rec))

# %% célula 33
import os, json, re, time, random, hashlib, datetime, urllib.request, urllib.parse, calendar
import pandas as pd, numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd()); VD = os.path.join(WD, '.cache', 'liinc', 'validacao'); os.makedirs(VD, exist_ok=True)
UA = {'User-Agent': 'estudo-academico-ufes/1.0 (contato@exemplo.org)'}
c = pd.read_csv(os.path.join(WD, 'coleta_contagens.csv'))
DIC = json.load(open(os.path.join(WD, 'dicionario_repositorios_v1.json'), encoding='utf-8')); DIC = DIC['entradas'] if isinstance(DIC, dict) else DIC
for d in DIC:
    if d['id'] == 'us_massive': d['frases'] = ['massive.ucsd.edu']      # regra 3 do Adendo 1 (ver Adendo 2)
DEP = [d for d in DIC if d['classe'] == 'deposito']
AFF = {'CN': '(AFF:"China" NOT AFF:"Taiwan")', 'BR': '(AFF:"Brazil" OR AFF:"Brasil")'}
SECAO = '(DATA_AVAILABILITY:data OR DATA_AVAILABILITY:available OR DATA_AVAILABILITY:request)'
NUC = '(' + ' OR '.join([f'DATA_AVAILABILITY:"{f}"' for d in DEP for f in d['frases']] + [f'DATA_AVAILABILITY:{k}' for d in DEP for k in d['curingas']]) + ')'
def post(q, n=100):
    data = urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': n, 'resultType': 'lite'}).encode()
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST', data=data, headers={**UA, 'Content-Type': 'application/x-www-form-urlencoded'}), timeout=60) as r: return json.loads(r.read())
        except Exception: time.sleep(2 * (k + 1))
    return {}
def xml(pmcid):
    p = os.path.join(VD, pmcid + '.xml')
    if os.path.exists(p): return open(p, encoding='utf-8', errors='replace').read()
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML', headers=UA), timeout=60) as r: s = r.read().decode('utf-8', 'replace')
            open(p, 'w', encoding='utf-8').write(s); return s
        except Exception: time.sleep(2 * (k + 1))
    return ''
def limpa(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
def declaracao(s):
    blocos = re.findall(r'<(?:sec|notes)[^>]*(?:sec-type|notes-type)="[^"]*data-availability[^"]*"[^>]*>(.*?)</(?:sec|notes)>', s, flags=re.S | re.I)
    if not blocos:
        blocos = [m.group(2) for m in re.finditer(r'<(sec|notes|fn|p)\b[^>]*>\s*(?:<label>[^<]*</label>\s*)?<(?:title|bold)>\s*((?:Data|Availability)[^<]{0,60}(?:availab|sharing|access|deposit|materials)[^<]{0,40}</(?:title|bold)>.*?)</\1>', s, flags=re.S | re.I)]
    return limpa(' '.join(blocos))[:1500]
def afil(s): return ' || '.join(limpa(a)[:160] for a in re.findall(r'<aff[ >].*?</aff>', s, flags=re.S)[:12])
tot = c[(c.escopo == 'qualquer_secao') & (c.estrato == 'todos')].pivot_table(index=['pais', 'ano'], columns='medida', values='n')
nuc = c[(c.escopo == 'secao_dados') & (c.estrato == 'todos') & (c.medida == 'qualquer_repositorio')].set_index(['pais', 'ano'])['n']
linhas = []
for cc in ['CN', 'BR']:
    for estr in ['A_com_mencao', 'B_sem_mencao']:
        rng = random.Random(f'liinc-validacao-20261229-{cc}-{estr}')
        anos = list(range(2016, 2027))
        pesos = [float(nuc[(cc, a)]) if estr.startswith('A') else max(float(tot.loc[(cc, a), 'com_secao_dados'] - nuc[(cc, a)]), 0.0) for a in anos]
        vistos, tent = set(), 0
        while len(vistos) < 150 and tent < 1500:
            tent += 1
            a = rng.choices(anos, weights=pesos)[0]; m = rng.randint(1, 12); dia = rng.randint(1, calendar.monthrange(a, m)[1]); pos = rng.randint(0, 99)
            q = f'{AFF[cc]} AND FIRST_PDATE:{a}-{m:02d}-{dia:02d} AND OPEN_ACCESS:y AND IN_EPMC:y AND ' + (NUC if estr.startswith('A') else f'{SECAO} NOT {NUC}')
            res = post(q).get('resultList', {}).get('result', [])
            res = [r for r in res if r.get('pmcid')]
            if not res: continue
            r = res[pos % len(res)]
            if r['pmcid'] in vistos: continue
            s = xml(r['pmcid'])
            if not s: continue
            vistos.add(r['pmcid'])
            linhas.append({'pais': cc, 'estrato': estr, 'ordem': len(vistos), 'pmcid': r['pmcid'], 'ano': a, 'data': f'{a}-{m:02d}-{dia:02d}', 'periodico': r.get('journalTitle', ''), 'afiliacoes': afil(s), 'declaracao': declaracao(s)})
        print(cc, estr, 'sorteados', len(vistos), 'tentativas', tent, flush=True)
v = pd.DataFrame(linhas); v.to_csv(os.path.join(WD, 'validacao_amostra_bruta.csv'), index=False)
print(v.groupby(['pais', 'estrato']).agg(n=('pmcid', 'size'), com_texto=('declaracao', lambda s: int((s.str.len() > 20).sum()))).to_string())

# %% célula 34
import os, time, glob, json
wd = os.environ.get('CS_WORKDIR', os.getcwd()); cd = os.path.join(wd, '.cache', 'liinc', 'coleta')
agora = time.time(); fs = [(os.path.getmtime(p), p) for p in glob.glob(os.path.join(cd, '*.json'))]
print('total', len(fs), '(faltam', 29850 + 2642 - len(fs), ') | nos últimos 2 min', sum(agora - f[0] < 120 for f in fs))
u = max(fs); j = json.load(open(u[1])); print(round(agora - u[0]), 's atrás |', len(j['consulta']), 'caracteres |', j['consulta'][:70])
print('validação: xml baixados', len(glob.glob(os.path.join(wd, '.cache', 'liinc', 'validacao', '*.xml'))))

# %% célula 35
comp = pd.read_csv('coleta_complementar_contagens.csv', dtype={'ano': str})
falt = comp[comp['n'].isna()]
if len(falt):
    mapa = {hashlib.sha1(t[6].encode()).hexdigest(): t[6] for t in T}
    for i, r in falt.iterrows(): comp.loc[i, 'n'] = cont2(mapa[r.consulta_sha1])
    comp.to_csv('coleta_complementar_contagens.csv', index=False)
print('sem resposta depois da nova tentativa:', int(comp['n'].isna().sum()), '| linhas:', len(comp))
cm = comp[comp.bloco == 'correcao_massive'].copy(); cm['ano'] = cm['ano'].astype(int)
Pc = cm[~cm.medida.str.startswith('entrada:')].pivot_table(index=['pais', 'ano', 'escopo', 'estrato'], columns='medida', values='n', aggfunc='first').reset_index()
Pc['prop_dom'] = Pc['repositorio_domestico'] / Pc['qualquer_repositorio']; Pc.to_csv('painel_pais_ano_corrigido.csv', index=False)
Po = P.copy(); Po['prop_dom'] = Po['repositorio_domestico'] / Po['qualquer_repositorio']
def mats(df, esc, est='todos'):
    t = df[(df.escopo == esc) & (df.estrato == est)]
    return t.pivot(index='ano', columns='pais', values='repositorio_domestico'), t.pivot(index='ano', columns='pais', values='qualquer_repositorio')
def proj(v):
    u = np.sort(v)[::-1]; css = np.cumsum(u); rho = np.nonzero(u * np.arange(1, len(v) + 1) > (css - 1))[0][-1]; return np.maximum(v - (css[rho] - 1) / (rho + 1), 0)
def sint(S, trat, doad, pre):
    X0 = S.loc[pre, doad].values; x1 = S.loc[pre, trat].values; w = np.ones(len(doad)) / len(doad); L = max(np.linalg.norm(X0, 2) ** 2, 1e-12)
    for _ in range(20000): w = proj(w - (X0.T @ (X0 @ w - x1)) / L)
    gap = S[trat].values - S[doad].values @ w; npre = len(pre)
    return w, gap, np.sqrt(np.mean(gap[:npre] ** 2)), np.sqrt(np.mean(gap[npre:] ** 2))
def h2(df, esc, rot, corte=2018, comp_list=COMP, verb=True):
    d, a = mats(df, esc); Yl = elogit(d, a); S = d / a; anos = list(Yl.index); pre = [x for x in anos if x < corte]; pos = [x for x in anos if x >= corte]
    def dd(M, tr, gr): return (M.loc[pos, tr].mean() - M.loc[pre, tr].mean()) - (M.loc[pos, gr].mean(axis=1).mean() - M.loc[pre, gr].mean(axis=1).mean())
    ef = dd(Yl, 'CN', comp_list); plac = {p: dd(Yl, p, [q for q in comp_list if q != p]) for p in comp_list}; rk = 1 + sum(abs(v) >= abs(ef) for v in plac.values())
    efpp = dd(S, 'CN', comp_list); placpp = {p: dd(S, p, [q for q in comp_list if q != p]) for p in comp_list}; rkpp = 1 + sum(abs(v) >= abs(efpp) for v in placpp.values())
    ev = (Yl['CN'] - Yl.loc[2017, 'CN']) - Yl[comp_list].sub(Yl.loc[2017, comp_list], axis=1).mean(axis=1)
    evpp = (S['CN'] - S.loc[2017, 'CN']) - S[comp_list].sub(S.loc[2017, comp_list], axis=1).mean(axis=1)
    if verb: print(f'[{rot} | {esc} | corte {corte}] DiD logit {ef:.3f} (posição {rk}/{len(comp_list) + 1}) | DiD p.p. {100 * efpp:.2f} (posição {rkpp}/{len(comp_list) + 1}) | maior placebo p.p.: {max(placpp, key=lambda k: abs(placpp[k]))} {100 * max(placpp.values(), key=abs):.2f}')
    return dict(ef=ef, rk=rk, efpp=efpp, rkpp=rkpp, ev=ev, evpp=evpp, S=S, Yl=Yl, plac=plac, placpp=placpp)
R = {}
for rot, df in [('original', Po), ('corrigido', Pc)]:
    for esc in ['secao_dados', 'qualquer_secao']: R[(rot, esc)] = h2(df, esc, rot)
print('\n== H1 Brasil (corrigido, seção de dados): ano, n, domésticos, proporção, IC95 superior')
for cc in ['BR', 'CN']:
    t = Pc[(Pc.pais == cc) & (Pc.escopo == 'secao_dados') & (Pc.estrato == 'todos')]
    print(cc, [(int(r.ano), int(r.qualquer_repositorio), int(r.repositorio_domestico), round(100 * r.prop_dom, 2), round(100 * wilson(r.repositorio_domestico, r.qualquer_repositorio)[0], 2), round(100 * wilson(r.repositorio_domestico, r.qualquer_repositorio)[1], 2)) for r in t.itertuples()])
t = Pc[(Pc.pais == 'BR') & (Pc.escopo == 'qualquer_secao') & (Pc.estrato == 'todos')]; print('BR qualquer seção, proporção % por ano:', [(int(r.ano), round(100 * r.prop_dom, 2)) for r in t.itertuples()])
print('\n== diferença entre versões, denominador (qualquer repositório), soma de todos os países e anos:')
for esc in ['secao_dados', 'qualquer_secao']:
    o = Po[(Po.escopo == esc) & (Po.estrato == 'todos')]['qualquer_repositorio'].sum(); k = Pc[(Pc.escopo == esc) & (Pc.estrato == 'todos')]['qualquer_repositorio'].sum(); print(f'  {esc}: original {int(o)} | corrigido {int(k)} | redução {100 * (1 - k / o):.1f}%')
print('\n== proporção doméstica corrigida (%), seção de dados'); print((100 * R[('corrigido', 'secao_dados')]['S']).round(1).to_string())
print('\n== proporção doméstica corrigida (%), qualquer seção, países selecionados'); print((100 * R[('corrigido', 'qualquer_secao')]['S'][['CN', 'BR', 'US', 'GB', 'DE', 'JP', 'KR', 'IN', 'FR']]).round(2).to_string())
for esc in ['secao_dados', 'qualquer_secao']:
    r = R[('corrigido', esc)]; print(f'\nestudo de evento corrigido, {esc}: logit', {int(k): round(float(v), 2) for k, v in r['ev'].items()}); print('   em p.p.:', {int(k): round(100 * float(v), 1) for k, v in r['evpp'].items()})
# robustez em torno de H2 (corrigido)
print('\n== robustez H2 (corrigido)')
for esc in ['secao_dados', 'qualquer_secao']:
    h2(Pc, esc, 'pós a partir de 2019', corte=2019)
    lo = [h2(Pc, esc, '', comp_list=[q for q in COMP if q != x], verb=False) for x in COMP]
    print(f'   exclusão de um país por vez, {esc}: DiD logit de {min(v["ef"] for v in lo):.3f} a {max(v["ef"] for v in lo):.3f}; DiD p.p. de {100 * min(v["efpp"] for v in lo):.2f} a {100 * max(v["efpp"] for v in lo):.2f}; pior posição em p.p.: {max(v["rkpp"] for v in lo)}')
d, a = mats(Pc, 'qualquer_secao'); Yq = elogit(d, a); Sq = d / a
def dd2(M, tr, gr, pre, pos): return (M.loc[pos, tr].mean() - M.loc[pre, tr].mean()) - (M.loc[pos, gr].mean(axis=1).mean() - M.loc[pre, gr].mean(axis=1).mean())
pre_p, pos_p = list(range(2010, 2015)), [2015, 2016, 2017]
for nome, M in [('logit', Yq), ('p.p.', Sq)]:
    e = dd2(M, 'CN', COMP, pre_p, pos_p); pl = [dd2(M, p, [q for q in COMP if q != p], pre_p, pos_p) for p in COMP]; print(f'   placebo temporal 2015 ({nome}): efeito {e * (100 if nome == "p.p." else 1):.3f}, posição {1 + sum(abs(v) >= abs(e) for v in pl)}/15')
# controle sintético com permutação (qualquer seção, corrigido)
pre = list(range(2010, 2018)); w, gap, rpre, rpos = sint(Sq, 'CN', COMP, pre)
raz = {'CN': rpos / rpre}
for p_ in COMP:
    _, g_, a_, b_ = sint(Sq, p_, [q for q in COMP if q != p_], pre); raz[p_] = b_ / a_ if a_ > 0 else np.nan
print('\n== controle sintético (qualquer seção, corrigido): pesos', {p_: round(float(x), 3) for p_, x in zip(COMP, w) if x > 0.005}, f'| REQM pré {100 * rpre:.2f} p.p. | pós {100 * rpos:.2f} p.p.')
print('   diferença China - sintético (p.p.):', {int(y): round(100 * float(g), 1) for y, g in zip(Sq.index, gap)})
print('   razão REQM pós/pré:', {k: round(float(v), 1) for k, v in sorted(raz.items(), key=lambda kv: -kv[1])})
sint_serie = pd.DataFrame({'ano': Sq.index, 'china': Sq['CN'].values, 'sintetico': Sq['CN'].values - gap, 'media_comparacao': Sq[COMP].mean(axis=1).values}); sint_serie.to_csv('controle_sintetico_serie.csv', index=False)
# EBI atribuído ao Reino Unido
gbe = c[(c.pais == 'GB') & (c.medida == 'repositorio_domestico_com_ebi')].set_index(['escopo', 'ano'])['n']
for esc in ['secao_dados', 'qualquer_secao']:
    df2 = Pc.copy(); msk = (df2.pais == 'GB') & (df2.escopo == esc) & (df2.estrato == 'todos'); df2.loc[msk, 'repositorio_domestico'] = [gbe[(esc, y)] for y in df2.loc[msk, 'ano']]
    h2(df2, esc, 'EMBL-EBI atribuído ao Reino Unido')
# H3 corrigido, com série
print('\n== H3 (corrigido)')
H3 = {}
for esc in ['secao_dados', 'qualquer_secao']:
    t = Pc[(Pc.pais == 'CN') & (Pc.escopo == esc) & Pc.estrato.isin(['com_financiamento_nacional', 'sem_financiamento_nacional'])]
    S3 = t.pivot(index='ano', columns='estrato', values='prop_dom'); Y3 = elogit(t.pivot(index='ano', columns='estrato', values='repositorio_domestico'), t.pivot(index='ano', columns='estrato', values='qualquer_repositorio'))
    tr = (Y3.loc[2018:, 'com_financiamento_nacional'].mean() - Y3.loc[:2017, 'com_financiamento_nacional'].mean()) - (Y3.loc[2018:, 'sem_financiamento_nacional'].mean() - Y3.loc[:2017, 'sem_financiamento_nacional'].mean())
    trpp = (S3.loc[2018:, 'com_financiamento_nacional'].mean() - S3.loc[:2017, 'com_financiamento_nacional'].mean()) - (S3.loc[2018:, 'sem_financiamento_nacional'].mean() - S3.loc[:2017, 'sem_financiamento_nacional'].mean())
    H3[esc] = S3; print(f'  {esc}: tripla diferença logit {tr:.3f} | em p.p. {100 * trpp:.2f}'); print('   com fin. %:', {int(k): round(100 * v, 1) for k, v in S3['com_financiamento_nacional'].items()}); print('   sem fin. %:', {int(k): round(100 * v, 1) for k, v in S3['sem_financiamento_nacional'].items()})
    n3 = t.pivot(index='ano', columns='estrato', values='qualquer_repositorio'); print('   n com / sem em 2017 e 2026:', int(n3.loc[2017, 'com_financiamento_nacional']), int(n3.loc[2017, 'sem_financiamento_nacional']), int(n3.loc[2026, 'com_financiamento_nacional']), int(n3.loc[2026, 'sem_financiamento_nacional']))
# sem coautoria
for cc in ['CN', 'BR']:
    t = Pc[(Pc.pais == cc) & (Pc.escopo == 'secao_dados') & (Pc.estrato == 'sem_coautoria_dos_15')]; print(f'{cc} sem coautoria dos outros 15 (seção de dados) %:', {int(r.ano): round(100 * r.prop_dom, 1) for r in t.itertuples()}, '| n 2026:', int(t[t.ano == 2026]['qualquer_repositorio'].iloc[0]))
# pares e segundo nível
pr = comp[comp.bloco == 'pares'].copy(); pr['ano'] = pr['ano'].astype(int); pp_ = pr.pivot_table(index=['escopo', 'ano'], columns='medida', values='n')
for esc in ['secao_dados', 'qualquer_secao']:
    q = pp_.loc[esc]; print(f'\npar genômico China {esc} %:', {int(y): round(100 * r.par_genomico_domestico / max(r.par_genomico_todos, 1), 1) for y, r in q.iterrows()}); print(f'par proteômico China {esc} % (n):', {int(y): (round(100 * r.par_proteomico_domestico / max(r.par_proteomico_todos, 1), 1), int(r.par_proteomico_todos)) for y, r in q.iterrows()})
n2c = comp[comp.bloco == 'nivel2'].copy(); n2c['ano'] = n2c['ano'].astype(int)
N2 = n2c.pivot_table(index=['pais', 'ano', 'escopo'], columns='medida', values='n').reset_index().fillna({'nivel2_domestico': 0}); N2['estrato'] = 'todos'
N2 = N2.rename(columns={'nivel2_domestico': 'repositorio_domestico', 'nivel2_qualquer': 'qualquer_repositorio'}); N2['prop_dom'] = N2['repositorio_domestico'] / N2['qualquer_repositorio']
print('\n== segundo nível (442 domínios da re3data)')
for esc in ['secao_dados', 'qualquer_secao']:
    r2 = h2(N2, esc, 'segundo nível'); print('   China %:', {int(k): round(100 * v, 1) for k, v in r2['S']['CN'].items()}); print('   Brasil %:', {int(k): round(100 * v, 2) for k, v in r2['S']['BR'].items()})
json.dump({f'{k[0]}|{k[1]}': {'did_logit': float(v['ef']), 'posicao_logit': int(v['rk']), 'did_pp': float(100 * v['efpp']), 'posicao_pp': int(v['rkpp'])} for k, v in R.items()}, open('h2_resumo.json', 'w'), indent=1)

# %% célula 36
INFRA = [["cn_gsa","ngdc.cncb.ac.cn","CN","CN","CN",0],["cn_ngdc","ngdc.cncb.ac.cn","CN","CN","CN",0],["cn_ngdc","bigd.big.ac.cn","CN","CN","CN",0],["cn_cngb","db.cngb.org","US","US","CN",1],["cn_node","www.biosino.org","CN","CN","CN",0],["cn_scidb","www.scidb.cn","CN","US","CN",1],["cn_iprox","www.iprox.cn","CN","CN","CN",0],["cn_tpdc","data.tpdc.ac.cn","CN","CN","CN",0],["cn_nmdc","nmdc.cn","CN","CN","CN",0],["cn_pku","opendata.pku.edu.cn","CN","CN","CN",0],["cn_terra","www.geodata.cn","CN","CN","CN",0],["cn_terra","www.ncdc.ac.cn","CN","CN","CN",0],["cn_terra","www.geodoi.ac.cn","CN","CN","CN",0],["cn_terra","www.nssdc.ac.cn","CN","CN","CN",0],["cn_terra","nadc.china-vo.org","CN","CN","CN",0],["cn_outros","instdb.casdc.cn","CN","CN","CN",0],["cn_outros","www.nbsdc.cn","CN","CN","CN",0],["cn_outros","www.ncmi.cn","CN","CN","CN",0],["cn_outros","www.nhepsdc.cn","CN","CN","CN",0],["cn_outros","www.forestdata.cn","CN","CN","CN",0],["cn_gigadb","gigadb.org","CN","CN","CN",0],["cn_gitee","gitee.com","CN","CN","CN",0],["br_scielo","data.scielo.org","GB","GB","GB",1],["br_inst","redu.unicamp.br","BR","BR","BR",0],["br_inst","arcadados.fiocruz.br","BR","BR","BR",0],["br_inst","www.redape.dados.embrapa.br","BR","BR","BR",0],["br_inst","bdc.c3sl.ufpr.br","BR","BR","BR",0],["br_inst","aleia.ibict.br","BR","BR","BR",0],["br_inst","depositadados.ibict.br","BR","BR","BR",0],["br_inst","repositorio.uspdigital.usp.br","BR","BR","BR",0],["br_inst","repositorio.unesp.br","BR","BR","BR",0],["br_inst","domusdados.unifesp.br","US","US","US",1],["br_inst","dataverse.fgv.br","US","US","US",0],["br_inst","dadosdepesquisa.ufg.br","BR","BR","BR",0],["br_inst","ppbio.inpa.gov.br","BR","BR","BR",0],["us_sra","www.ncbi.nlm.nih.gov","US","US","US",0],["us_geo","www.ncbi.nlm.nih.gov","US","US","US",0],["us_genbank","www.ncbi.nlm.nih.gov","US","US","US",0],["us_ncbi","www.ncbi.nlm.nih.gov","US","US","US",0],["us_dryad","datadryad.org","US","US","US",0],["us_osf","osf.io","US","US","US",0],["us_harvard","dataverse.harvard.edu","US","US","US",0],["us_kaggle","www.kaggle.com","US","US","US",0],["us_synapse","www.synapse.org","US","US","US",0],["us_physionet","physionet.org","US","US","US",0],["us_openneuro","openneuro.org","US","US","US",0],["us_vivli","vivli.org","US","US","US",1],["us_icpsr","www.icpsr.umich.edu","US","US","US",1],["us_massive","massive.ucsd.edu","US","US","US",0],["us_metabo","www.metabolomicsworkbench.org","US","US","US",0],["us_tcia","www.cancerimagingarchive.net","US","US","US",0],["us_outros","flowrepository.org","US","US","US",0],["us_outros","www.morphosource.org","US","US","US",0],["us_outros","ieee-dataport.org","US","US","US",1],["us_outros","nda.nih.gov","US","US","US",0],["us_outros","dandiarchive.org","US","US","US",0],["us_outros","www.immport.org","US","US","US",0],["us_outros","qdr.syr.edu","US","US","US",0],["us_github","github.com","US","US","US",0],["us_codigo","gitlab.com","US","US","US",1],["us_codigo","bitbucket.org","US","US","US",0],["us_codigo","codeocean.com","US","US","US",0],["us_codigo","huggingface.co","US","US","US",0],["int_zenodo","zenodo.org","CH","CH","CH",0],["int_ena","www.ebi.ac.uk","GB","GB","GB",0],["int_ega","ega-archive.org","US","US","US",0],["int_biostudies","www.ebi.ac.uk","GB","GB","GB",0],["int_pride","www.ebi.ac.uk","GB","GB","GB",0],["int_px","www.proteomexchange.org","GB","GB","GB",0],["int_ebi","www.ebi.ac.uk","GB","GB","GB",0],["int_pdb","www.rcsb.org","US","US","US",0],["int_pdb","www.wwpdb.org","US","US","US",0],["gb_figshare","figshare.com","US","US","US",0],["gb_ukds","ukdataservice.ac.uk","US","US","US",0],["nl_mendeley","data.mendeley.com","US","US","US",1],["nl_outros","dataverse.nl","NL","NL","NL",0],["nl_outros","data.4tu.nl","NL","NL","NL",0],["nl_outros","dans.knaw.nl","NL","NL","NL",0],["de_pangaea","www.pangaea.de","DE","DE","DE",0],["de_gisaid","gisaid.org","DE","DE","DE",0],["de_outros","edmond.mpg.de","DE","DE","DE",0],["de_outros","heidata.uni-heidelberg.de","DE","DE","DE",0],["de_outros","www.gfbio.org","DE","DE","DE",0],["de_outros","www.radar-service.eu","DE","DE","DE",0],["de_outros","gin.g-node.org","DE","DE","DE",0],["de_outros","darus.uni-stuttgart.de","DE","DE","DE",0],["jp_ddbj","www.ddbj.nig.ac.jp","JP","JP","JP",0],["jp_jpost","repository.jpostdb.org","JP","JP","JP",0],["kr_kbds","kbds.re.kr","KR","KR","KR",0],["kr_kbds","www.kobic.re.kr","KR","KR","KR",0],["za_rep","www.datafirst.uct.ac.za","ZA","ZA","ZA",0],["za_rep","www.saeon.ac.za","ZA","ZA","ZA",0],["mx_rep","repositorionacionalcti.mx","MX","MX","MX",0],["mx_rep","datos.unam.mx","MX","MX","MX",0],["ar_rep","ri.conicet.gov.ar","AR","AR","AR",0],["ar_rep","rdu.unc.edu.ar","AR","AR","AR",0],["au_rep","ada.edu.au","AU","AU","AU",0],["au_rep","researchdata.edu.au","US","US","US",1],["au_rep","data.csiro.au","US","US","US",1],["au_rep","bridges.monash.edu","US","US","US",0],["ca_rep","borealisdata.ca","CA","CA","CA",0],["ca_rep","www.frdr-dfdr.ca","CA","CA","CA",0],["fr_rep","entrepot.recherche.data.gouv.fr","FR","FR","FR",0],["fr_rep","data.inrae.fr","FR","FR","FR",0],["fr_rep","www.seanoe.org","FR","FR","FR",0],["it_rep","dataverse.unimi.it","US","US","US",0],["it_rep","researchdata.cab.unipd.it","IT","IT","IT",0],["it_rep","amsacta.unibo.it","IT","IT","IT",0],["es_rep","digital.csic.es","ES","ES","ES",0],["es_rep","edatos.consorciomadrono.es","ES","ES","ES",0],["es_rep","dataverse.csuc.cat","ES","ES","ES",0],["in_ibdc","ibdc.rcb.res.in","IN","IN","IN",0],["br_inst","repositoriopesquisas.ibict.br","BR","BR","BR",0],["br_inst","repositoriodatasharingfapesp.uspdigital.usp.br","BR","BR","BR",0],["br_inst","repositorio.ufscar.br","US","US","US",0],["br_inst","rdados.udesc.br","BR","BR","BR",0],["br_inst","cedap.ufrgs.br","BR","BR","BR",0],["br_inst","dataverse.ideal.ufpb.br","BR","BR","BR",0],["br_inst","sibbr.gov.br","US","US","US",0],["br_inst","attodata.org","DE","DE","DE",0]]
inf = pd.DataFrame(INFRA, columns=['entrada', 'host', 'US', 'BR', 'CN', 'cdn']); inf.to_csv('infra_entradas_hosts_resumo.csv', index=False)
# atributos da re3data por entrada (registro principal)
SUBST = {'cn_terra': r'^Data Sharing Infrastructure of Earth System Science', 'kr_kbds': r'^Korea Sequence Read Archive'}
ABERTAS = {'CC', 'CC0', 'ODC', 'Public Domain', 'OGL', 'Apache License 2.0', 'BSD'}
atr = []
for d in DICJ:
    if d['classe'] != 'deposito': continue
    m = r3[r3['nome'].astype(str).str.contains(SUBST.get(d['id'], PRINC[d['id']]), regex=True)]
    if d['id'] == 'cn_iprox' or len(m) == 0:
        atr.append({'entrada': d['id'], 'jur': d['jurisdicao'], 're3data': '', 'acesso': 'open' if d['id'] == 'cn_iprox' else '', 'licencas': '', 'tipos': 'non-profit' if d['id'] == 'cn_iprox' else '', 'sem_registro': True}); continue
    r = m.iloc[0]; atr.append({'entrada': d['id'], 'jur': d['jurisdicao'], 're3data': r['nome'], 'acesso': str(r['acesso_dados']), 'licencas': str(r['licencas']), 'tipos': str(r['tipos_instituicao']), 'sem_registro': False})
atr = pd.DataFrame(atr)
atr['acesso_aberto'] = atr['acesso'].map(lambda s: 'open' in s.split(' | ')).astype(int)
atr['licenca_aberta'] = atr['licencas'].map(lambda s: bool(set(s.split(' | ')) & ABERTAS)).astype(int)
atr['aberto'] = atr['acesso_aberto'] * atr['licenca_aberta']; atr['comercial'] = atr['tipos'].str.contains('commercial').astype(int)
atr.to_csv('atributos_entradas_re3data.csv', index=False)
print('entradas de depósito:', len(atr), '| sem registro na re3data:', list(atr[atr.sem_registro].entrada), '| comerciais:', list(atr[atr.comercial == 1].entrada))
print('não abertas pela regra estrita:', list(atr[atr.aberto == 0].entrada)); print('sem acesso aberto:', list(atr[atr.acesso_aberto == 0].entrada))
# contagens por entrada (seção de dados), com a entrada MassIVE corrigida
ent = c[c['medida'].str.startswith('entrada:') & (c.estrato == 'todos')].copy(); ent['entrada'] = ent['medida'].str.slice(8)
mc = cm[(cm.medida == 'entrada:us_massive') & (cm.estrato == 'todos')].set_index(['pais', 'ano', 'escopo'])['n']
msk = ent.entrada == 'us_massive'; ent.loc[msk, 'n'] = [mc[(r.pais, r.ano, r.escopo)] for r in ent[msk].itertuples()]
ent = ent[ent.entrada.isin(atr.entrada)].merge(atr[['entrada', 'jur', 'aberto', 'acesso_aberto', 'comercial']], on='entrada'); ent.to_csv('contagens_por_entrada_corrigidas.csv', index=False)
# rede: fração dos hosts da entrada em rede do país do autor, vista do país do autor (BR, CN, US) ou dos EUA (demais)
brr = comp[comp.bloco == 'brasil_por_repositorio'].copy(); brr['rep'] = brr['medida'].str.slice(12)
REDE_BR = {'unicamp': 'BR', 'fiocruz': 'BR', 'embrapa': 'BR', 'ufpr': 'BR', 'ibict': 'BR', 'usp': 'BR', 'fapesp_covid': 'BR', 'unesp': 'BR', 'ufscar': 'US', 'unifesp': 'US', 'fgv': 'US', 'ufg': 'BR', 'udesc': 'BR', 'ufrgs': 'BR', 'inpa': 'BR', 'ufpb': 'BR', 'sibbr': 'US', 'attodata': 'DE', 'scielo_data': 'GB'}
print('\nBrasil, menções por repositório doméstico (seção de dados 2016-2026 | qualquer seção 2010-2026) e país da rede:')
tb = brr.pivot_table(index='rep', columns='escopo', values='n').fillna(0).astype(int); tb['rede'] = tb.index.map(REDE_BR); print(tb.sort_values('secao_dados', ascending=False).to_string())
wbr = tb[tb.index != 'scielo_data']; frac_br_inst = float(wbr.loc[wbr.rede == 'BR', 'secao_dados'].sum() / max(wbr['secao_dados'].sum(), 1))
def frac_rede(e, cc):
    if e == 'br_inst' and cc == 'BR': return frac_br_inst
    h = inf[inf.entrada == e]; v = cc if cc in ('US', 'BR', 'CN') else 'US'
    return float((h[v] == cc).mean()) if len(h) else np.nan
PER = {'2016-2017': (2016, 2017), '2018-2026': (2018, 2026), '2024-2026': (2024, 2026)}
lin = []
for cc in ORD:
    for per, (a0, a1) in PER.items():
        t = ent[(ent.pais == cc) & (ent.escopo == 'secao_dados') & ent.ano.between(a0, a1)].groupby('entrada').agg(n=('n', 'sum'), jur=('jur', 'first'), aberto=('aberto', 'first'), acesso=('acesso_aberto', 'first'), com=('comercial', 'first')).reset_index()
        tot = t['n'].sum(); t['rede'] = [frac_rede(e, cc) for e in t.entrada]
        J = t.loc[t.jur == cc, 'n'].sum() / tot; I = (t['n'] * t['rede']).sum() / tot; Pp = t.loc[(t.jur == cc) & (t.com == 0), 'n'].sum() / tot
        A = (t['n'] * t['aberto']).sum() / tot; A2 = (t['n'] * t['acesso']).sum() / tot; S_ = (J + I + Pp) / 3
        cl = 'soberania cooperativa' if S_ >= .5 and A >= .5 else 'soberania fechada' if S_ >= .5 else 'abertura colonizada' if A >= .5 else 'não prevista'
        lin.append(dict(pais=cc, periodo=per, mencoes=int(tot), J=J, I=I, P=Pp, S=S_, A=A, A_acesso=A2, classe=cl,
                        classe_04='/'.join(['S+' if S_ >= .4 else 'S-', 'A+' if A >= .4 else 'A-']), classe_06='/'.join(['S+' if S_ >= .6 else 'S-', 'A+' if A >= .6 else 'A-']), S_J=J, S_JI=(J + I) / 2))
ind = pd.DataFrame(lin); ind.to_csv('indices_pais_periodo.csv', index=False)
pd.set_option('display.float_format', lambda v: f'{v:.3f}')
print('\n== índices por país e período (seção de dados, ponderados por menção)'); print(ind[['pais', 'periodo', 'mencoes', 'J', 'I', 'P', 'S', 'A', 'A_acesso', 'classe', 'classe_04', 'classe_06']].to_string(index=False))
# H4: abertura dos repositórios domésticos e dos estrangeiros usados por autores chineses
print('\n== H4 (China)')
for per, (a0, a1) in PER.items():
    t = ent[(ent.pais == 'CN') & (ent.escopo == 'secao_dados') & ent.ano.between(a0, a1)]
    for nome, col in [('acesso e licença', 'aberto'), ('só acesso', 'acesso_aberto')]:
        dm = t[t.jur == 'CN']; fo = t[t.jur != 'CN']; ad = (dm['n'] * dm[col]).sum() / dm['n'].sum(); af = (fo['n'] * fo[col]).sum() / fo['n'].sum()
        print(f'  {per} | {nome}: domésticos {100 * ad:.1f}% (n={int(dm.n.sum())}) | estrangeiros {100 * af:.1f}% (n={int(fo.n.sum())}) | diferença {100 * (ad - af):.1f} p.p.')
t = ent[(ent.pais == 'CN') & (ent.escopo == 'secao_dados') & ent.ano.between(2018, 2026)].groupby(['entrada', 'jur', 'aberto', 'acesso_aberto'])['n'].sum().reset_index().sort_values('n', ascending=False)
print('  maiores entradas usadas por autores chineses 2018-2026:', [(r.entrada, int(r.n), r.aberto, r.acesso_aberto) for r in t.head(22).itertuples()])
ax_ = ent[(ent.pais == 'CN') & (ent.escopo == 'secao_dados') & ent.ano.between(2018, 2026)]
for excl, rot in [(['cn_iprox'], 'iProX tratado como aberto'), ([], '')]:
    if excl:
        t2 = ax_.copy(); t2.loc[t2.entrada.isin(excl), 'aberto'] = 1; dm = t2[t2.jur == 'CN']; fo = t2[t2.jur != 'CN']; print(f'  sensibilidade ({rot}): domésticos {100 * (dm.n * dm.aberto).sum() / dm.n.sum():.1f}% | estrangeiros {100 * (fo.n * fo.aberto).sum() / fo.n.sum():.1f}%')
# GSA-Human (acesso controlado): prefixo HRA na seção de dados
hra = {a: cont2(consulta('CN', 'todos', a, 'secao_dados', [{'frases': [], 'curingas': ['HRA0*']}])) for a in range(2016, 2027)}
gsa = ent[(ent.pais == 'CN') & (ent.escopo == 'secao_dados') & (ent.entrada == 'cn_gsa')].set_index('ano')['n']
print('\nGSA-Human (prefixo HRA) entre os artigos chineses com menção ao GSA, seção de dados:', {a: (int(hra[a]), int(gsa[a])) for a in hra}, '| 2018-2026:', sum(hra[a] for a in range(2018, 2027)), 'de', int(gsa.loc[2018:].sum()))
# H5: entre as menções a repositórios domésticos, parcela servida por rede de operador estrangeiro
print('\n== H5')
dm = ent[(ent.pais == 'CN') & (ent.escopo == 'secao_dados') & (ent.jur == 'CN')].groupby('entrada')['n'].sum()
for v in ['CN', 'US', 'BR']:
    fora = sum(n * (1 - float((inf[inf.entrada == e][v] == 'CN').mean())) for e, n in dm.items()); lo, hi = wilson(fora, dm.sum()); print(f'  China, vista de {v}: {fora:.0f} de {int(dm.sum())} menções domésticas fora de rede chinesa = {100 * fora / dm.sum():.1f}% (IC95 {100 * lo:.1f} a {100 * hi:.1f})')
print('  China, por entrada:', {e: int(n) for e, n in dm.sort_values(ascending=False).items()})
for esc in ['secao_dados', 'qualquer_secao']:
    fora = int(tb.loc[tb.rede != 'BR', esc].sum()); tot = int(tb[esc].sum()); lo, hi = wilson(fora, tot); print(f'  Brasil, {esc}: {fora} de {tot} menções domésticas servidas por rede de operador estrangeiro = {100 * fora / tot:.1f}% (IC95 {100 * lo:.1f} a {100 * hi:.1f}) | só SciELO Data: {int(tb.loc["scielo_data", esc])}')

# %% célula 37
import os, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
Sd = 100 * R[('corrigido', 'secao_dados')]['S']; sc = pd.read_csv('controle_sintetico_serie.csv')
print('resumo do que será plotado: China', Sd['CN'].round(1).to_dict()); print('Brasil', Sd['BR'].round(2).to_dict()); print('EUA', Sd['US'].round(1).to_dict(), '| Japão', Sd['JP'].round(1).to_dict(), '| Reino Unido', Sd['GB'].round(1).to_dict())
print('sintético 2026:', round(100 * sc.sintetico.iloc[-1], 2), '| China 2026 qualquer seção:', round(100 * sc.china.iloc[-1], 2))
h3s = 100 * H3['secao_dados']; prs = pp_.loc['secao_dados']; gen = 100 * prs.par_genomico_domestico / prs.par_genomico_todos; pro = 100 * prs.par_proteomico_domestico / prs.par_proteomico_todos
COR_CN, COR_BR, CINZA = '#D55E00', '#0072B2', '#8C8C8C'
# Shows: Proporção doméstica de menções a repositórios: quatro gráficos de linha, ano no eixo horizontal e percentual no vertical. Na seção de dados a China vai de 4,3% (2017) a 26,3% (2026) e o Brasil fica abaixo de 1,6%.
# Methods:
# 1. Contagens da Europe PMC por país de afiliação e ano, coletadas em 29/12/2026, com o dicionário corrigido (MassIVE só por domínio).
# 2. Proporção doméstica = artigos com menção a repositório sob jurisdição do país do autor / artigos com menção a algum repositório do dicionário.
# 3. Painel a: seção de disponibilidade de dados, 2016 a 2026; os Estados Unidos ficam fora do painel por escala e são citados no texto.
# 4. Painel b: menções em qualquer seção; o controle sintético combina os 14 países de comparação com pesos ajustados a 2010-2017.
# 5. Painel c: artigos chineses com e sem financiamento público nacional declarado (NSFC ou Programa Nacional de P&D), seção de dados.
# 6. Painel d: China, seção de dados; par genômico = GSA, NGDC e CNGBdb sobre esses mais SRA, ENA, GEO e GenBank; par proteômico = iProX sobre iProX mais PRIDE.
fig, axs = plt.subplots(2, 2, figsize=(5.9, 4.9), layout='constrained')
ax = axs[0, 0]
for p_ in [q for q in COMP if q not in ('US', 'JP', 'GB')]: ax.plot(Sd.index, Sd[p_], color='#C4C4C4', lw=0.7, zorder=1)
for p_, nome in [('JP', 'Japão'), ('GB', 'Reino Unido')]:
    ax.plot(Sd.index, Sd[p_], color=CINZA, lw=1.0, ls=(0, (4, 2)) if p_ == 'GB' else '-', zorder=2); ax.text(2026.25, Sd.loc[2026, p_] + (1.2 if p_ == 'JP' else -1.5), nome, color='#5E5E5E', fontsize=7, va='center')
ax.plot(Sd.index, Sd['CN'], color=COR_CN, lw=1.8, marker='o', ms=3.2, zorder=4); ax.text(2026.25, Sd.loc[2026, 'CN'] + 2.2, 'China', color='#A34700', fontsize=8, va='center')
ax.plot(Sd.index, Sd['BR'], color=COR_BR, lw=1.8, marker='s', ms=3.0, zorder=4); ax.text(2026.25, Sd.loc[2026, 'BR'] + 1.6, 'Brasil', color=COR_BR, fontsize=8, va='center')
ax.text(2026.25, 6.0, 'outros 11', color='#6B6B6B', fontsize=7, va='center')
ax.set_title('Seção de dados, 15 países'); ax.set_ylim(-1, 34); ax.set_xlim(2015.6, 2030.4); ax.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
ax = axs[0, 1]
ax.plot(sc.ano, 100 * sc.sintetico, color=CINZA, lw=1.2, ls=(0, (4, 2)), zorder=2); ax.plot(sc.ano, 100 * sc.china, color=COR_CN, lw=1.8, marker='o', ms=3.2, zorder=4)
ax.text(2026.3, 100 * sc.china.iloc[-1], 'China', color='#A34700', fontsize=8, va='center'); ax.text(2026.3, 100 * sc.sintetico.iloc[-1] + 1.0, 'controle\nsintético', color='#5E5E5E', fontsize=7, va='center', linespacing=0.9)
ax.set_title('Qualquer seção'); ax.set_ylim(-0.6, 21); ax.set_xlim(2009.5, 2032.5); ax.set_xticks([2010, 2014, 2018, 2022, 2026])
ax = axs[1, 0]
ax.plot(h3s.index, h3s['com_financiamento_nacional'], color=COR_CN, lw=1.8, marker='o', ms=3.2); ax.plot(h3s.index, h3s['sem_financiamento_nacional'], color=COR_CN, lw=1.2, ls=(0, (4, 2)), marker='^', ms=3.2, mfc='white')
ax.text(2026.25, h3s.loc[2026, 'com_financiamento_nacional'], 'com', color='#A34700', fontsize=8, va='center'); ax.text(2026.25, h3s.loc[2026, 'sem_financiamento_nacional'], 'sem', color='#A34700', fontsize=8, va='center')
ax.set_title('China, por financiamento nacional declarado'); ax.set_ylim(-1, 34); ax.set_xlim(2015.6, 2028.6); ax.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
ax = axs[1, 1]
ax.plot(pro.index, pro, color=COR_CN, lw=1.2, ls=(0, (4, 2)), marker='^', ms=3.2, mfc='white'); ax.plot(gen.index, gen, color=COR_CN, lw=1.8, marker='o', ms=3.2)
ax.text(2026.25, pro.loc[2026], 'proteômico', color='#A34700', fontsize=8, va='center'); ax.text(2026.25, gen.loc[2026], 'genômico', color='#A34700', fontsize=8, va='center')
ax.set_title('China, pares de repositórios'); ax.set_ylim(-2, 78); ax.set_xlim(2015.6, 2031.6); ax.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
for k, ax in enumerate(axs.flat):
    ax.axvspan(2018, 2019, color='#EDEDED', zorder=0, lw=0); panel_letter(ax, 'abcd'[k], dx=-0.2, dy=1.04)
    if k % 2 == 0: ax.set_ylabel('Proporção doméstica (%)')
    if k >= 2: ax.set_xlabel('Ano de publicação')
axs[0, 0].text(2018.5, 32.6, '2018-2019', color='#6B6B6B', fontsize=7, ha='center', va='center')
out = 'figura1_trajetorias.png'; fig.savefig(out)
check_figure(fig, out, final_width_in=5.9, min_pt=7)
plt.close(fig)

# %% célula 38
import warnings; warnings.filterwarnings('ignore')
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
# Shows: figura1_trajetorias.png: Proporção doméstica de menções a repositórios: quatro gráficos de linha, ano no eixo horizontal e percentual no vertical. Na seção de dados a China vai de 4,3% (2017) a 26,3% (2026) e o Brasil fica abaixo de 1,6%.
# Changed: título do painel c encurtado para não tocar a letra do painel d.
# Methods: figura1_trajetorias.png
# 1. Contagens da Europe PMC por país de afiliação e ano, coletadas em 29/12/2026, com o dicionário corrigido (MassIVE só por domínio).
# 2. Proporção doméstica = artigos com menção a repositório sob jurisdição do país do autor / artigos com menção a algum repositório do dicionário.
# 3. Painel a: seção de disponibilidade de dados, 2016 a 2026; os Estados Unidos ficam fora do painel por escala e são citados no texto.
# 4. Painel b: menções em qualquer seção; o controle sintético combina os 14 países de comparação com pesos ajustados a 2010-2017.
# 5. Painel c: artigos chineses com e sem financiamento público nacional declarado (NSFC ou Programa Nacional de P&D), seção de dados.
# 6. Painel d: China, seção de dados; par genômico = GSA, NGDC e CNGBdb sobre esses mais SRA, ENA, GEO e GenBank; par proteômico = iProX sobre iProX mais PRIDE.
fig, axs = plt.subplots(2, 2, figsize=(5.9, 4.9), layout='constrained')
ax = axs[0, 0]
for p_ in [q for q in COMP if q not in ('US', 'JP', 'GB')]: ax.plot(Sd.index, Sd[p_], color='#C4C4C4', lw=0.7, zorder=1)
for p_, nome in [('JP', 'Japão'), ('GB', 'Reino Unido')]:
    ax.plot(Sd.index, Sd[p_], color=CINZA, lw=1.0, ls=(0, (4, 2)) if p_ == 'GB' else '-', zorder=2); ax.text(2026.25, Sd.loc[2026, p_] + (1.2 if p_ == 'JP' else -1.5), nome, color='#5E5E5E', fontsize=7, va='center')
ax.plot(Sd.index, Sd['CN'], color=COR_CN, lw=1.8, marker='o', ms=3.2, zorder=4); ax.text(2026.25, Sd.loc[2026, 'CN'] + 2.2, 'China', color='#A34700', fontsize=8, va='center')
ax.plot(Sd.index, Sd['BR'], color=COR_BR, lw=1.8, marker='s', ms=3.0, zorder=4); ax.text(2026.25, Sd.loc[2026, 'BR'] + 1.6, 'Brasil', color=COR_BR, fontsize=8, va='center')
ax.text(2026.25, 6.0, 'outros 11', color='#6B6B6B', fontsize=7, va='center')
ax.set_title('Seção de dados, 15 países'); ax.set_ylim(-1, 34); ax.set_xlim(2015.6, 2030.4); ax.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
ax = axs[0, 1]
ax.plot(sc.ano, 100 * sc.sintetico, color=CINZA, lw=1.2, ls=(0, (4, 2)), zorder=2); ax.plot(sc.ano, 100 * sc.china, color=COR_CN, lw=1.8, marker='o', ms=3.2, zorder=4)
ax.text(2026.3, 100 * sc.china.iloc[-1], 'China', color='#A34700', fontsize=8, va='center'); ax.text(2026.3, 100 * sc.sintetico.iloc[-1] + 1.0, 'controle\nsintético', color='#5E5E5E', fontsize=7, va='center', linespacing=0.9)
ax.set_title('Qualquer seção'); ax.set_ylim(-0.6, 21); ax.set_xlim(2009.5, 2032.5); ax.set_xticks([2010, 2014, 2018, 2022, 2026])
ax = axs[1, 0]
ax.plot(h3s.index, h3s['com_financiamento_nacional'], color=COR_CN, lw=1.8, marker='o', ms=3.2); ax.plot(h3s.index, h3s['sem_financiamento_nacional'], color=COR_CN, lw=1.2, ls=(0, (4, 2)), marker='^', ms=3.2, mfc='white')
ax.text(2026.25, h3s.loc[2026, 'com_financiamento_nacional'], 'com', color='#A34700', fontsize=8, va='center'); ax.text(2026.25, h3s.loc[2026, 'sem_financiamento_nacional'], 'sem', color='#A34700', fontsize=8, va='center')
ax.set_title('China, por financiamento'); ax.set_ylim(-1, 34); ax.set_xlim(2015.6, 2028.6); ax.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
ax = axs[1, 1]
ax.plot(pro.index, pro, color=COR_CN, lw=1.2, ls=(0, (4, 2)), marker='^', ms=3.2, mfc='white'); ax.plot(gen.index, gen, color=COR_CN, lw=1.8, marker='o', ms=3.2)
ax.text(2026.25, pro.loc[2026], 'proteômico', color='#A34700', fontsize=8, va='center'); ax.text(2026.25, gen.loc[2026], 'genômico', color='#A34700', fontsize=8, va='center')
ax.set_title('China, pares de repositórios'); ax.set_ylim(-2, 78); ax.set_xlim(2015.6, 2031.6); ax.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
for k, ax in enumerate(axs.flat):
    ax.axvspan(2018, 2019, color='#EDEDED', zorder=0, lw=0); panel_letter(ax, 'abcd'[k], dx=-0.2, dy=1.04)
    if k % 2 == 0: ax.set_ylabel('Proporção doméstica (%)')
    if k >= 2: ax.set_xlabel('Ano de publicação')
axs[0, 0].text(2018.5, 32.6, '2018-2019', color='#6B6B6B', fontsize=7, ha='center', va='center')
out = 'figura1_trajetorias.png'; fig.savefig(out); check_figure(fig, out, final_width_in=5.9, min_pt=7); plt.close(fig)

# ---------- Figura 2
a1 = ind[ind.periodo == '2016-2017'].set_index('pais'); a2 = ind[ind.periodo == '2018-2026'].set_index('pais')
print('plano: (S, A) antes e depois:', {p_: (round(a1.loc[p_, 'S'], 3), round(a1.loc[p_, 'A'], 3), round(a2.loc[p_, 'S'], 3), round(a2.loc[p_, 'A'], 3)) for p_ in ['CN', 'BR', 'US', 'JP', 'GB']})
# Shows: figura2_plano.png: Plano soberania e abertura: dispersão com setas, índice de soberania S no eixo horizontal e abertura A no vertical, 16 países em 2016-2017 e 2018-2026. A China passa de S 0,02 para 0,18 e o Brasil de 0,002 para 0,007; só os Estados Unidos ficam com S acima de 0,5.
# Methods: figura2_plano.png
# 1. Menções a repositórios na seção de dados, por país de afiliação, somadas em 2016-2017 e 2018-2026; cada artigo conta uma vez por repositório citado.
# 2. J = parcela das menções a repositórios sob jurisdição do país; I = parcela servida por rede do país; P = parcela em repositório doméstico sem mantenedor comercial; S = média de J, I e P.
# 3. A = parcela das menções a repositórios com acesso aberto e licença aberta no registro re3data.
# 4. Cada seta liga a posição do país em 2016-2017 à posição em 2018-2026; as linhas tracejadas marcam o limiar de 0,5 fixado no protocolo.
fig, ax = plt.subplots(figsize=(5.9, 3.5), layout='constrained')
ax.axvline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0); ax.axhline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0)
DEST = {'CN': ('China', COR_CN, '#A34700', 'o'), 'BR': ('Brasil', COR_BR, COR_BR, 's'), 'US': ('Estados Unidos', '#4D4D4D', '#4D4D4D', 'D'), 'JP': ('Japão', '#4D4D4D', '#4D4D4D', '^'), 'GB': ('Reino Unido', '#4D4D4D', '#4D4D4D', 'v')}
for p_ in ORD:
    x0, y0, x1, y1 = a1.loc[p_, 'S'], a1.loc[p_, 'A'], a2.loc[p_, 'S'], a2.loc[p_, 'A']
    if p_ in DEST:
        nome, cor, cort, mk = DEST[p_]
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', color=cor, lw=1.4 if p_ in ('CN', 'BR') else 1.0, shrinkA=2, shrinkB=2, mutation_scale=8), zorder=3)
        ax.scatter([x0], [y0], s=22, marker=mk, facecolor='white', edgecolor=cor, linewidth=1.1, zorder=4); ax.scatter([x1], [y1], s=24, marker=mk, color=cor, zorder=5)
    else:
        ax.plot([x0, x1], [y0, y1], color='#C4C4C4', lw=0.7, zorder=1); ax.scatter([x1], [y1], s=9, color='#B0B0B0', zorder=2)
ax.text(a2.loc['CN', 'S'] + 0.012, a2.loc['CN', 'A'] - 0.035, 'China', color='#A34700', fontsize=8, va='center')
ax.text(a2.loc['BR', 'S'] - 0.012, a2.loc['BR', 'A'] + 0.055, 'Brasil', color=COR_BR, fontsize=8, va='center', ha='left')
ax.text(a2.loc['US', 'S'] + 0.015, a2.loc['US', 'A'] + 0.04, 'Estados Unidos', color='#4D4D4D', fontsize=8, va='center', ha='center')
ax.text(a1.loc['JP', 'S'] + 0.018, a1.loc['JP', 'A'] - 0.03, 'Japão', color='#4D4D4D', fontsize=8, va='center')
ax.text(a2.loc['GB', 'S'] + 0.015, a2.loc['GB', 'A'] + 0.03, 'Reino Unido', color='#4D4D4D', fontsize=8, va='center')
for (x_, y_, t_) in [(0.25, 0.95, 'abertura colonizada'), (0.75, 0.95, 'soberania cooperativa'), (0.75, 0.06, 'soberania fechada'), (0.25, 0.06, 'combinação não prevista')]: ax.text(x_, y_, t_, color='#6B6B6B', fontsize=8, ha='center', va='center', style='italic')
ax.scatter([0.60], [0.30], s=22, marker='o', facecolor='white', edgecolor='#4D4D4D', linewidth=1.1); ax.text(0.615, 0.30, '2016-2017', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.23], s=24, marker='o', color='#4D4D4D'); ax.text(0.615, 0.23, '2018-2026', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.16], s=9, color='#B0B0B0'); ax.text(0.615, 0.16, 'outros 11 países (2018-2026)', fontsize=7, va='center', color='#4D4D4D')
ax.set_xlim(-0.03, 1.0); ax.set_ylim(0, 1.0); ax.set_xlabel('Índice de soberania (S)'); ax.set_ylabel('Abertura (A)'); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
out = 'figura2_plano.png'; fig.savefig(out); check_figure(fig, out, final_width_in=5.9, min_pt=7); plt.close(fig)

# %% célula 39
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
# Shows: Plano soberania e abertura: dispersão com setas, índice de soberania S no eixo horizontal e abertura A no vertical, 16 países em 2016-2017 e 2018-2026. A China passa de S 0,02 para 0,18 e o Brasil de 0,002 para 0,007; só os Estados Unidos ficam com S acima de 0,5.
# Changed: rótulos de China e Japão afastados um do outro.
# Methods:
# 1. Menções a repositórios na seção de dados, por país de afiliação, somadas em 2016-2017 e 2018-2026; cada artigo conta uma vez por repositório citado.
# 2. J = parcela das menções a repositórios sob jurisdição do país; I = parcela servida por rede do país; P = parcela em repositório doméstico sem mantenedor comercial; S = média de J, I e P.
# 3. A = parcela das menções a repositórios com acesso aberto e licença aberta no registro re3data.
# 4. Cada seta liga a posição do país em 2016-2017 à posição em 2018-2026; as linhas tracejadas marcam o limiar de 0,5 fixado no protocolo.
fig, ax = plt.subplots(figsize=(5.9, 3.5), layout='constrained')
ax.axvline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0); ax.axhline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0)
for p_ in ORD:
    x0, y0, x1, y1 = a1.loc[p_, 'S'], a1.loc[p_, 'A'], a2.loc[p_, 'S'], a2.loc[p_, 'A']
    if p_ in DEST:
        nome, cor, cort, mk = DEST[p_]
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', color=cor, lw=1.4 if p_ in ('CN', 'BR') else 1.0, shrinkA=2, shrinkB=2, mutation_scale=8), zorder=3)
        ax.scatter([x0], [y0], s=22, marker=mk, facecolor='white', edgecolor=cor, linewidth=1.1, zorder=4); ax.scatter([x1], [y1], s=24, marker=mk, color=cor, zorder=5)
    else:
        ax.plot([x0, x1], [y0, y1], color='#C4C4C4', lw=0.7, zorder=1); ax.scatter([x1], [y1], s=9, color='#B0B0B0', zorder=2)
ax.text(0.105, 0.555, 'China', color='#A34700', fontsize=8, va='center', ha='center')
ax.text(a2.loc['BR', 'S'] - 0.012, a2.loc['BR', 'A'] + 0.055, 'Brasil', color=COR_BR, fontsize=8, va='center', ha='left')
ax.text(a2.loc['US', 'S'] + 0.015, a2.loc['US', 'A'] + 0.04, 'Estados Unidos', color='#4D4D4D', fontsize=8, va='center', ha='center')
ax.text(a1.loc['JP', 'S'] + 0.022, a1.loc['JP', 'A'], 'Japão', color='#4D4D4D', fontsize=8, va='center')
ax.text(a2.loc['GB', 'S'] + 0.005, a2.loc['GB', 'A'] + 0.055, 'Reino Unido', color='#4D4D4D', fontsize=8, va='center')
for (x_, y_, t_) in [(0.25, 0.95, 'abertura colonizada'), (0.75, 0.95, 'soberania cooperativa'), (0.75, 0.06, 'soberania fechada'), (0.25, 0.06, 'combinação não prevista')]: ax.text(x_, y_, t_, color='#6B6B6B', fontsize=8, ha='center', va='center', style='italic')
ax.scatter([0.60], [0.30], s=22, marker='o', facecolor='white', edgecolor='#4D4D4D', linewidth=1.1); ax.text(0.615, 0.30, '2016-2017', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.23], s=24, marker='o', color='#4D4D4D'); ax.text(0.615, 0.23, '2018-2026', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.16], s=9, color='#B0B0B0'); ax.text(0.615, 0.16, 'outros 11 países (2018-2026)', fontsize=7, va='center', color='#4D4D4D')
ax.set_xlim(-0.03, 1.0); ax.set_ylim(0, 1.0); ax.set_xlabel('Índice de soberania (S)'); ax.set_ylabel('Abertura (A)'); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
out = 'figura2_plano.png'; fig.savefig(out); check_figure(fig, out, final_width_in=5.9, min_pt=7); plt.close(fig)

# %% célula 40
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
# Shows: Plano soberania e abertura: dispersão com setas, índice de soberania S no eixo horizontal e abertura A no vertical, 16 países em 2016-2017 e 2018-2026. A China passa de S 0,02 para 0,18 e o Brasil de 0,002 para 0,007; só os Estados Unidos ficam com S acima de 0,5.
# Changed: rótulo da China movido para baixo da ponta da seta, fora do marcador do Reino Unido.
# Methods:
# 1. Menções a repositórios na seção de dados, por país de afiliação, somadas em 2016-2017 e 2018-2026; cada artigo conta uma vez por repositório citado.
# 2. J = parcela das menções a repositórios sob jurisdição do país; I = parcela servida por rede do país; P = parcela em repositório doméstico sem mantenedor comercial; S = média de J, I e P.
# 3. A = parcela das menções a repositórios com acesso aberto e licença aberta no registro re3data.
# 4. Cada seta liga a posição do país em 2016-2017 à posição em 2018-2026; as linhas tracejadas marcam o limiar de 0,5 fixado no protocolo.
fig, ax = plt.subplots(figsize=(5.9, 3.5), layout='constrained')
ax.axvline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0); ax.axhline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0)
for p_ in ORD:
    x0, y0, x1, y1 = a1.loc[p_, 'S'], a1.loc[p_, 'A'], a2.loc[p_, 'S'], a2.loc[p_, 'A']
    if p_ in DEST:
        nome, cor, cort, mk = DEST[p_]
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', color=cor, lw=1.4 if p_ in ('CN', 'BR') else 1.0, shrinkA=2, shrinkB=2, mutation_scale=8), zorder=3)
        ax.scatter([x0], [y0], s=22, marker=mk, facecolor='white', edgecolor=cor, linewidth=1.1, zorder=4); ax.scatter([x1], [y1], s=24, marker=mk, color=cor, zorder=5)
    else:
        ax.plot([x0, x1], [y0, y1], color='#C4C4C4', lw=0.7, zorder=1); ax.scatter([x1], [y1], s=9, color='#B0B0B0', zorder=2)
ax.text(0.2, 0.578, 'China', color='#A34700', fontsize=8, va='center', ha='left')
ax.text(a2.loc['BR', 'S'] - 0.012, a2.loc['BR', 'A'] + 0.055, 'Brasil', color=COR_BR, fontsize=8, va='center', ha='left')
ax.text(a2.loc['US', 'S'] + 0.015, a2.loc['US', 'A'] + 0.04, 'Estados Unidos', color='#4D4D4D', fontsize=8, va='center', ha='center')
ax.text(a1.loc['JP', 'S'] + 0.022, a1.loc['JP', 'A'] + 0.012, 'Japão', color='#4D4D4D', fontsize=8, va='center')
ax.text(a2.loc['GB', 'S'] + 0.005, a2.loc['GB', 'A'] + 0.055, 'Reino Unido', color='#4D4D4D', fontsize=8, va='center')
for (x_, y_, t_) in [(0.25, 0.95, 'abertura colonizada'), (0.75, 0.95, 'soberania cooperativa'), (0.75, 0.06, 'soberania fechada'), (0.25, 0.06, 'combinação não prevista')]: ax.text(x_, y_, t_, color='#6B6B6B', fontsize=8, ha='center', va='center', style='italic')
ax.scatter([0.60], [0.30], s=22, marker='o', facecolor='white', edgecolor='#4D4D4D', linewidth=1.1); ax.text(0.615, 0.30, '2016-2017', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.23], s=24, marker='o', color='#4D4D4D'); ax.text(0.615, 0.23, '2018-2026', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.16], s=9, color='#B0B0B0'); ax.text(0.615, 0.16, 'outros 11 países (2018-2026)', fontsize=7, va='center', color='#4D4D4D')
ax.set_xlim(-0.03, 1.0); ax.set_ylim(0, 1.0); ax.set_xlabel('Índice de soberania (S)'); ax.set_ylabel('Abertura (A)'); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
out = 'figura2_plano.png'; fig.savefig(out); check_figure(fig, out, final_width_in=5.9, min_pt=7); plt.close(fig)

# %% célula 41
xs_ = glob.glob(os.path.join(WD, '.cache', 'liinc', 'validacao', '*.xml')); t_ = sorted(os.path.getmtime(p) for p in xs_)
print(len(xs_), 'XML | primeiros/últimos intervalos (s):', [round(b - a) for a, b in zip(t_[:6], t_[1:7])], [round(b - a) for a, b in zip(t_[-7:], t_[-6:])], '| último há', round(time.time() - t_[-1]), 's')

# %% célula 42
NUC = ou([d for d in DIC11 if d['classe'] == 'deposito'], 'secao'); SECAO = '(DATA_AVAILABILITY:data OR DATA_AVAILABILITY:available OR DATA_AVAILABILITY:request)'
def busca(q, n=1000, tipo='idlist'):
    data = urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': n, 'resultType': tipo}).encode()
    with urllib.request.urlopen(urllib.request.Request('https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST', data=data, headers={**UA2, 'Content-Type': 'application/x-www-form-urlencoded'}), timeout=90) as r: return json.loads(r.read())
for rot, q in [('A dia CN', f"{AFF['CN']} AND FIRST_PDATE:2024-05-14 AND OPEN_ACCESS:y AND {NUC}"), ('B dia CN', f"{AFF['CN']} AND FIRST_PDATE:2024-05-14 AND OPEN_ACCESS:y AND {SECAO} NOT {NUC}"), ('A mês BR', f"{AFF['BR']} AND FIRST_PDATE:[2024-05-01 TO 2024-05-31] AND OPEN_ACCESS:y AND {NUC}"), ('pop dia CN', f"{AFF['CN']} AND FIRST_PDATE:2024-05-14 AND OPEN_ACCESS:y AND {SECAO}")]:
    t0 = time.time(); j = busca(q); res = j.get('resultList', {}).get('result', []); print(rot, '| hits', j.get('hitCount'), '| devolvidos', len(res), '| com pmcid', sum(1 for r in res if r.get('pmcid')), f'| {time.time() - t0:.1f} s')
pm = [r['pmcid'] for r in res if r.get('pmcid')][:3]
for x_ in pm:
    t0 = time.time()
    with urllib.request.urlopen(urllib.request.Request(f'https://www.ebi.ac.uk/europepmc/webservices/rest/{x_}/fullTextXML', headers=UA2), timeout=90) as r: s = r.read()
    print(x_, len(s), f'{time.time() - t0:.1f} s')

# %% célula 43
import os, json, re, time, random, math, datetime, urllib.request, urllib.parse, concurrent.futures as cf
import pandas as pd, numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd()); VD = os.path.join(WD, '.cache', 'liinc', 'validacao'); os.makedirs(VD, exist_ok=True)
UA = {'User-Agent': 'estudo-academico-ufes/1.0 (contato@exemplo.org)'}
c = pd.read_csv(os.path.join(WD, 'coleta_contagens.csv'))
DIC = json.load(open(os.path.join(WD, 'dicionario_repositorios_v1.json'), encoding='utf-8')); DIC = DIC['entradas'] if isinstance(DIC, dict) else DIC
for d in DIC:
    if d['id'] == 'us_massive': d['frases'] = ['massive.ucsd.edu']
DEP = [d for d in DIC if d['classe'] == 'deposito']
AFF = {'CN': '(AFF:"China" NOT AFF:"Taiwan")', 'BR': '(AFF:"Brazil" OR AFF:"Brasil")'}
SECAO = '(DATA_AVAILABILITY:data OR DATA_AVAILABILITY:available OR DATA_AVAILABILITY:request)'
NUC = '(' + ' OR '.join([f'DATA_AVAILABILITY:"{f}"' for d in DEP for f in d['frases']] + [f'DATA_AVAILABILITY:{k}' for d in DEP for k in d['curingas']]) + ')'
def busca(q):
    data = urllib.parse.urlencode({'query': q, 'format': 'json', 'pageSize': 1000, 'resultType': 'lite'}).encode()
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST', data=data, headers={**UA, 'Content-Type': 'application/x-www-form-urlencoded'}), timeout=90) as r: return json.loads(r.read()).get('resultList', {}).get('result', [])
        except Exception: time.sleep(3 * (k + 1))
    return []
def xml(pmcid):
    p = os.path.join(VD, pmcid + '.xml')
    if os.path.exists(p) and os.path.getsize(p) > 2000: return open(p, encoding='utf-8', errors='replace').read()
    for u in [f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML', f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML']:
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=150) as r: s = r.read().decode('utf-8', 'replace')
            if len(s) > 2000: open(p, 'w', encoding='utf-8').write(s); return s
        except Exception: time.sleep(4)
    return ''
def limpa(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
def declaracao(s):
    b = re.findall(r'<(?:sec|notes)[^>]*(?:sec-type|notes-type)="[^"]*data-availability[^"]*"[^>]*>(.*?)</(?:sec|notes)>', s, flags=re.S | re.I)
    if not b: b = [m.group(2) for m in re.finditer(r'<(sec|notes|fn|p)\b[^>]*>\s*(?:<label>[^<]*</label>\s*)?<(?:title|bold)>\s*((?:Data|Availability)[^<]{0,60}(?:availab|sharing|access|deposit|materials)[^<]{0,40}</(?:title|bold)>.*?)</\1>', s, flags=re.S | re.I)]
    return limpa(' '.join(b))[:1500]
def afil(s): return ' || '.join(limpa(a)[:160] for a in re.findall(r'<aff[ >].*?</aff>', s, flags=re.S)[:12])
tot = c[(c.escopo == 'qualquer_secao') & (c.estrato == 'todos')].pivot_table(index=['pais', 'ano'], columns='medida', values='n')
nuc = c[(c.escopo == 'secao_dados') & (c.estrato == 'todos') & (c.medida == 'qualquer_repositorio')].set_index(['pais', 'ano'])['n']
ANOS = list(range(2016, 2027)); tarefas = []
for cc in ['CN', 'BR']:
    for estr in ['A_com_mencao', 'B_sem_mencao']:
        pesos = [float(nuc[(cc, a)]) if estr.startswith('A') else max(float(tot.loc[(cc, a), 'com_secao_dados'] - nuc[(cc, a)]), 0.0) for a in ANOS]
        rng = random.Random(f'liinc-validacao-v2-{cc}-{estr}'); sorte = rng.choices(ANOS, weights=pesos, k=150)
        for a, w in zip(ANOS, pesos):
            if sorte.count(a): tarefas.append((cc, estr, a, sorte.count(a), w))
def roda(t):
    cc, estr, a, n, w = t; rng = random.Random(f'liinc-validacao-v2-{cc}-{estr}-{a}'); jan = int(min(31, max(1, math.ceil(40 / max(w / 365, 1e-6))))); out, vistos, tent = [], set(), 0
    fim_ano = datetime.date(a, 12, 28) if a == 2026 else datetime.date(a, 12, 31)
    while len(out) < n and tent < 40:
        tent += 1; d0 = datetime.date(a, 1, 1) + datetime.timedelta(days=rng.randint(0, (fim_ano - datetime.date(a, 1, 1)).days)); d1 = min(d0 + datetime.timedelta(days=jan - 1), fim_ano)
        q = f'{AFF[cc]} AND FIRST_PDATE:[{d0.isoformat()} TO {d1.isoformat()}] AND OPEN_ACCESS:y AND IN_EPMC:y AND ' + (NUC if estr.startswith('A') else f'{SECAO} NOT {NUC}')
        res = sorted([r for r in busca(q) if r.get('pmcid') and r['pmcid'] not in vistos], key=lambda r: r['pmcid']); rng.shuffle(res)
        for r in res[:max(1, math.ceil(n / 2))]:
            if len(out) >= n: break
            s = xml(r['pmcid']); vistos.add(r['pmcid'])
            if not s: continue
            out.append({'pais': cc, 'estrato': estr, 'pmcid': r['pmcid'], 'ano': a, 'janela': f'{d0.isoformat()}/{d1.isoformat()}', 'periodico': r.get('journalTitle', ''), 'afiliacoes': afil(s), 'declaracao': declaracao(s)})
    return out
t0 = time.time(); linhas = []
with cf.ThreadPoolExecutor(8) as ex:
    for k, o in enumerate(ex.map(roda, tarefas)):
        linhas += o
        if k % 6 == 5:
            pd.DataFrame(linhas).to_csv(os.path.join(VD, 'parcial.csv'), index=False); print(f'{k + 1}/{len(tarefas)} tarefas | {len(linhas)} artigos | {(time.time() - t0) / 60:.1f} min', flush=True)
v = pd.DataFrame(linhas); v.to_csv(os.path.join(WD, 'validacao_amostra_bruta.csv'), index=False)
print(v.groupby(['pais', 'estrato']).agg(n=('pmcid', 'size'), com_texto=('declaracao', lambda s: int((s.str.len() > 20).sum()))).to_string(), f'| {(time.time() - t0) / 60:.1f} min')

# %% célula 44
dados_fig = {'Sd': {p_: [round(float(v), 3) for v in Sd[p_]] for p_ in Sd.columns}, 'anos_sd': [int(x) for x in Sd.index], 'sc': {k: [round(100 * float(v), 3) for v in sc[k]] for k in ['china', 'sintetico']}, 'anos_sc': [int(x) for x in sc.ano],
             'h3': {k: [round(float(v), 3) for v in h3s[k]] for k in h3s.columns}, 'gen': [round(float(v), 3) for v in gen], 'pro': [round(float(v), 3) for v in pro],
             'plano': {p_: [round(float(a1.loc[p_, 'S']), 4), round(float(a1.loc[p_, 'A']), 4), round(float(a2.loc[p_, 'S']), 4), round(float(a2.loc[p_, 'A']), 4)] for p_ in ORD}}
json.dump(dados_fig, open('dados_figuras.json', 'w')); print(json.dumps(dados_fig, separators=(',', ':')))

# %% célula 45
xs_ = glob.glob(os.path.join(WD, '.cache', 'liinc', 'validacao', '*.xml')); t_ = sorted(os.path.getmtime(p) for p in xs_); pc = os.path.join(WD, '.cache', 'liinc', 'validacao', 'parcial.csv')
print(len(xs_), 'XML | nos últimos 5 min:', sum(time.time() - x < 300 for x in t_), '| parcial:', (pd.read_csv(pc).groupby(['pais', 'estrato']).size().to_dict() if os.path.exists(pc) else 'ainda não'))

# %% célula 46
def parc(cc, a0, a1):
    t = ent[(ent.pais == cc) & (ent.escopo == 'secao_dados') & ent.ano.between(a0, a1)].groupby('entrada')['n'].sum(); tot = t.sum()
    g = {'NCBI (NCBI, SRA, GEO, GenBank)': t[['us_ncbi', 'us_sra', 'us_geo', 'us_genbank']].sum(), 'Figshare': t['gb_figshare'], 'Zenodo': t['int_zenodo'], 'EMBL-EBI e ProteomeXchange': t[['int_ena', 'int_ega', 'int_biostudies', 'int_pride', 'int_px', 'int_ebi']].sum(), 'GSA e NGDC': t[['cn_gsa', 'cn_ngdc']].sum(), 'domésticos': t[[e for e in t.index if e.startswith(cc.lower() + '_')]].sum()}
    return int(tot), {k: (int(v), round(100 * v / tot, 1)) for k, v in g.items()}
print('China 2018-2026:', parc('CN', 2018, 2026)); print('China 2016-2026:', parc('CN', 2016, 2026)); print('Brasil 2016-2026:', parc('BR', 2016, 2026)); print('EUA 2018-2026:', parc('US', 2018, 2026))

# %% célula 47
t = ent[(ent.pais == 'US') & (ent.escopo == 'secao_dados')].pivot_table(index='ano', columns='entrada', values='n', aggfunc='sum'); tt = t.sum(axis=1)
print('EUA, % das menções:', {int(a): (round(100 * t.loc[a, 'int_zenodo'] / tt[a], 1), round(100 * t.loc[a, 'gb_figshare'] / tt[a], 1), round(100 * t.loc[a, [e for e in t.columns if e.startswith('us_')]].sum() / tt[a], 1)) for a in t.index}, '(Zenodo, Figshare, domésticos)')
xs_ = glob.glob(os.path.join(WD, '.cache', 'liinc', 'validacao', '*.xml')); pc = os.path.join(WD, '.cache', 'liinc', 'validacao', 'parcial.csv')
print(len(xs_), 'XML | últimos 5 min:', sum(time.time() - os.path.getmtime(p) < 300 for p in xs_), '| parcial:', (pd.read_csv(pc).groupby(['pais', 'estrato']).size().to_dict() if os.path.exists(pc) else 'ainda não'))

# %% célula 48
v = pd.read_csv('validacao_amostra_bruta.csv').fillna(''); v['id'] = [f"{r.pais}{r.estrato[0]}{i:03d}" for i, r in zip(v.groupby(['pais', 'estrato']).cumcount() + 1, v.itertuples())]
def af_ok(r):
    a = r.afiliacoes
    if r.pais == 'CN': return bool(re.search(r'China', re.sub(r'Republic of China[^|]{0,20}Taiwan|Taiwan[^|]{0,40}China|Taiwan, China|R\.?O\.?C', '', a)))
    return bool(re.search(r'Bra[sz]il', a))
v['afil_ok'] = [af_ok(r) for r in v.itertuples()]; v['afil_vazia'] = v.afiliacoes.str.len() < 5
print('afiliação conferida no XML:', v.groupby('pais').agg(n=('id', 'size'), ok=('afil_ok', 'sum'), sem_afiliacao_no_xml=('afil_vazia', 'sum')).to_dict('index'))
print('não confirmadas com afiliação presente:', [(r.id, r.afiliacoes[:110]) for r in v[~v.afil_ok & ~v.afil_vazia].itertuples()][:12])
DEP11 = [d for d in DIC11 if d['classe'] == 'deposito']
def casa(txt):
    out = []
    for d in DEP11:
        for f in d['frases']:
            m = re.search(re.escape(f), txt, flags=re.I)
            if m: out.append((d['id'], m.start())); break
        else:
            for k in d['curingas']:
                m = re.search(r'\b' + re.escape(k[:-1]) + r'\w+', txt, flags=re.I)
                if m: out.append((d['id'], m.start())); break
    return out
v['casas'] = [casa(t) for t in v.declaracao]; v['n_casas'] = v.casas.map(len); v['sem_texto'] = v.declaracao.str.len() < 20
print('estrato A: artigos em que o dicionário casa com o trecho extraído:', v[v.estrato.str.startswith('A')].groupby('pais').agg(n=('id', 'size'), casa=('n_casas', lambda s: int((s > 0).sum())), sem_texto=('sem_texto', 'sum')).to_dict('index'))
print('estrato B: artigos em que o dicionário casa com o trecho extraído (deveria ser zero):', v[v.estrato.str.startswith('B')].groupby('pais').agg(n=('id', 'size'), casa=('n_casas', lambda s: int((s > 0).sum())), sem_texto=('sem_texto', 'sum')).to_dict('index'))
v.to_pickle(os.path.join(WD, '.cache', 'liinc', 'validacao', 'v.pkl'))
def trecho(r, larg=95):
    t = r.declaracao
    if not r.casas: return '[sem casamento] ' + t[:200]
    ps = sorted(p for _, p in r.casas)[:2]; return ' … '.join(t[max(0, p - larg):p + larg] for p in ps)
for r in v[(v.pais == 'CN') & v.estrato.str.startswith('A')].itertuples():
    print(f"{r.id[3:]}|{r.ano}|{','.join(e for e, _ in r.casas)}|{trecho(r)}")

# %% célula 49
VDIR = os.path.join(WD, '.cache', 'liinc', 'validacao')
def af_xml(r):
    s = open(os.path.join(VDIR, r.pmcid + '.xml'), encoding='utf-8', errors='replace').read(); i = s.find('<body'); cab = s[:i if i > 0 else 60000]
    cab = re.sub(r'<[^>]+>', ' ', cab)
    if r.pais == 'CN': return bool(re.search(r'China|Hong Kong|Macau|Macao', re.sub(r'Taiwan[^.;|]{0,60}China|China[^.;|]{0,25}Taiwan|Republic of China', ' ', cab))) and bool(re.search(r'China|Hong Kong|Macau|Macao', cab))
    return bool(re.search(r'Bra[sz]il', cab))
v['afil_ok2'] = [af_xml(r) for r in v.itertuples()]
print('afiliação do país no cabeçalho do XML:', v.groupby(['pais', 'estrato'])['afil_ok2'].agg(['size', 'sum']).to_dict('index')); print('não confirmadas:', list(v[~v.afil_ok2].id))
def trecho1(r, larg=80):
    t = r.declaracao
    if not r.casas: return '[sem casamento] ' + t[:170]
    dom = [p for e, p in r.casas if e.startswith(r.pais.lower() + '_')]; p = (dom or [p for _, p in r.casas])[0]; return t[max(0, p - larg):p + larg]
def lista(pais, estr, i0, i1):
    for r in v[(v.pais == pais) & v.estrato.str.startswith(estr)].iloc[i0 - 1:i1].itertuples(): print(f"{r.id[3:]}|{','.join(e.split('_', 1)[1] if not e.startswith(pais.lower()) else e.upper() for e, _ in r.casas)}|{trecho1(r)}")
lista('CN', 'A', 4, 46)

# %% célula 50
lista('CN', 'A', 47, 88)

# %% célula 51
lista('CN', 'A', 89, 126)

# %% célula 52
lista('BR', 'A', 1, 50)

# %% célula 53
lista('BR', 'A', 51, 100)

# %% célula 54
lista('BR', 'A', 101, 150)

# %% célula 55
TOK = r'https?://|www\.|doi\.org|10\.\d{4,9}/|accession|deposit|repositor|archiv|databank|data bank|dataverse|github|gitee|zenodo|figshare|dryad|osf\b|genbank|ncbi|\bgeo\b|\bsra\b|mendeley|scielo|tcga|database'
vb = v[v.estrato.str.startswith('B')].copy(); vb['tok'] = [bool(re.search(TOK, t, flags=re.I)) for t in vb.declaracao]
print('estrato B: com indício de repositório ou endereço:', vb.groupby('pais')['tok'].agg(['size', 'sum']).to_dict('index'))
def lista_b(pais, i0, i1, larg=85):
    k = 0
    for r in vb[(vb.pais == pais) & vb.tok].iloc[i0 - 1:i1].itertuples():
        m = re.search(TOK, r.declaracao, flags=re.I); p = m.start(); print(f"{r.id[3:]}|{','.join(e for e, _ in r.casas)}|{r.declaracao[max(0, p - larg):p + larg + 40]}")
lista_b('CN', 1, 45)

# %% célula 56
lista_b('BR', 1, 40)
print('sem indício, amostra de 12 por país para conferência:')
for pais in ['CN', 'BR']:
    for r in vb[(vb.pais == pais) & ~vb.tok].sample(12, random_state=7).itertuples(): print(f"{r.id}|{r.declaracao[:110]}")

# %% célula 57
COD = {'CN': {'R': [1, 23, 33, 35, 47, 65, 77, 78, 87, 127, 128, 139, 140, 142, 145], 'U': [42, 58, 59, 73], 'N': [], 'X': [117]},
       'BR': {'R': [30, 47, 66, 82, 103], 'U': [80, 99, 111, 116, 146], 'N': [96, 119], 'X': [5, 18]}}
FN = {'CN': {12: 'Zenodo (DOI)', 33: 'GEO (sigla)', 38: 'GEO (números de acesso)', 43: 'GEO (endereço)', 54: 'GEO (número de acesso)', 56: 'GEO', 83: 'Zenodo (endereço)', 90: 'GEO (sigla)', 93: 'GEO (sigla)'}, 'BR': {20: 'Figshare (endereço)', 126: 'NCBI ClinVar (endereço)', 139: 'PhysioNet (DOI)'}}
OUTRO = {'CN': {24: 'Clinflash'}, 'BR': {90: 'CCDC', 91: 'REPLICK', 97: 'ClinicalStudyDataRequest', 121: 'plataforma da Universidade de Gdańsk'}}
v['num'] = v.id.str.slice(3).astype(int); v['codigo'] = ''
for cc in COD:
    a = (v.pais == cc) & v.estrato.str.startswith('A'); v.loc[a, 'codigo'] = 'D'
    for k, ns in COD[cc].items(): v.loc[a & v.num.isin(ns), 'codigo'] = k
    b = (v.pais == cc) & v.estrato.str.startswith('B'); v.loc[b, 'codigo'] = 'sem repositório do dicionário'
    v.loc[b & v.num.isin(FN[cc]), 'codigo'] = 'FN: ' + v.loc[b & v.num.isin(FN[cc]), 'num'].map(FN[cc]); v.loc[b & v.num.isin(OUTRO[cc]), 'codigo'] = 'outro repositório: ' + v.loc[b & v.num.isin(OUTRO[cc]), 'num'].map(OUTRO[cc])
v['domestico_auto'] = [any(e.startswith(r.pais.lower() + '_') for e, _ in r.casas) for r in v.itertuples()]
v['afil_ok3'] = [bool(re.search(r'China|Hong Kong|Macau|Macao|P\.? ?R\.? ?C', re.sub(r'<[^>]+>', ' ', open(os.path.join(VDIR, r.pmcid + '.xml'), encoding='utf-8', errors='replace').read()[:80000]))) if r.pais == 'CN' else True for r in v.itertuples()]
print('afiliação chinesa confirmada no XML:', int(v[v.pais == 'CN'].afil_ok3.sum()), 'de 300')
v.drop(columns=['casas']).assign(entradas=[','.join(e for e, _ in cs) for cs in v.casas]).to_csv('validacao_amostra_codificada.csv', index=False)
pop = c[(c.escopo == 'qualquer_secao') & (c.estrato == 'todos') & (c.medida == 'com_secao_dados') & c.ano.between(2016, 2026)].groupby('pais')['n'].sum(); popA = Pc[(Pc.escopo == 'secao_dados') & (Pc.estrato == 'todos')].groupby('pais')['qualquer_repositorio'].sum()
for cc in ['CN', 'BR']:
    a = v[(v.pais == cc) & v.estrato.str.startswith('A')]; ok = a[a.codigo != 'X']; nA = len(ok); cont = ok.codigo.value_counts().to_dict(); dom = ok[ok.domestico_auto]; dep = ok[ok.codigo == 'D']
    b = v[(v.pais == cc) & v.estrato.str.startswith('B')]; nfn = int(b.codigo.str.startswith('FN').sum()); lo, hi = wilson(nfn, len(b)); NA, NB = popA[cc], pop[cc] - popA[cc]; prec = 1 - cont.get('N', 0) / nA
    rec = NA * prec / (NA * prec + NB * nfn / len(b)); rec_lo = NA * prec / (NA * prec + NB * hi); rec_hi = NA * prec / (NA * prec + NB * lo)
    print(f"{cc} | estrato A avaliáveis {nA}: {cont} | menção verdadeira {100 * prec:.1f}% | depósito próprio {100 * cont.get('D', 0) / nA:.1f}% | reúso {100 * cont.get('R', 0) / nA:.1f}%")
    print(f"   domésticos na amostra A: {len(dom)} ({100 * len(dom) / nA:.1f}%), dos quais depósito próprio {int((dom.codigo == 'D').sum())} | proporção doméstica só entre depósitos próprios: {100 * dep.domestico_auto.mean():.1f}% (n={len(dep)})")
    print(f"   estrato B: {nfn} de {len(b)} com repositório do dicionário não captado ({100 * nfn / len(b):.1f}%; IC95 {100 * lo:.1f} a {100 * hi:.1f}); domésticos não captados: 0 | população A {int(NA)}, B {int(NB)} | revocação estimada {100 * rec:.0f}% (de {100 * rec_lo:.0f}% a {100 * rec_hi:.0f}%)")
# dicionário ampliado (sensibilidade posterior à validação)
DIC12 = copy.deepcopy(DIC11); AMPL = {'us_geo': (['GEO database', 'GEO repository', 'GEO under', 'GEO accession'], [f'GSE{k}*' for k in range(1, 10)]), 'int_zenodo': (['zenodo.org'], []), 'gb_figshare': (['figshare.com'], []), 'cn_ngdc': (['cncb.ac.cn', 'CNCB', 'NGDC'], ['OMIX0*']), 'cn_scidb': (['sciencedb'], []), 'cn_iprox': ([], ['IPX0*']), 'cn_cngb': (['CNGB', 'CNSA'], []), 'us_physionet': (['physionet.org'], []), 'us_sra': (['SRA database', 'SRA under', 'SRA accession'], [])}
for d in DIC12:
    if d['id'] in AMPL: d['frases'] = d['frases'] + AMPL[d['id']][0]; d['curingas'] = d['curingas'] + AMPL[d['id']][1]
json.dump({'entradas': DIC12}, open('dicionario_repositorios_v1_2_sensibilidade.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
T2 = [(cc, a, med, consulta(cc, 'todos', a, 'secao_dados', grupo(med, cc, DIC12))) for cc in ORD for a in range(2016, 2027) for med in (['qualquer_repositorio', 'repositorio_domestico'] if cc in ('CN', 'US', 'GB') else ['qualquer_repositorio'])]
t0 = time.time()
with cf.ThreadPoolExecutor(8) as ex: R2 = list(ex.map(lambda t: cont2(t[3]), T2))
amp = pd.DataFrame([(t[0], t[1], t[2], r, hashlib.sha1(t[3].encode()).hexdigest()) for t, r in zip(T2, R2)], columns=['pais', 'ano', 'medida', 'n', 'consulta_sha1']); amp.to_csv('coleta_sensibilidade_dicionario_ampliado.csv', index=False)
print(f'sensibilidade: {len(amp)} consultas em {(time.time() - t0) / 60:.1f} min | sem resposta {int(amp.n.isna().sum())}')

# %% célula 58
import inspect
try: print(inspect.getsource(h2)[:1800])
except Exception as e: print('sem fonte', e)
print(list(Pc.columns), Pc.escopo.unique(), Pc.estrato.unique()[:6])
print(Pc[(Pc.pais == 'CN') & (Pc.escopo == 'secao_dados') & (Pc.estrato == 'todos')].tail(2).to_string())

# %% célula 59
a = amp.pivot_table(index=['pais', 'ano'], columns='medida', values='n').reset_index()
base = Pc[(Pc.escopo == 'secao_dados') & (Pc.estrato == 'todos')][['pais', 'ano', 'qualquer_repositorio', 'repositorio_domestico']].rename(columns={'qualquer_repositorio': 'q0', 'repositorio_domestico': 'd0'})
m = base.merge(a, on=['pais', 'ano']); m['dom'] = m['repositorio_domestico'].fillna(m.d0); m['q'] = m.qualquer_repositorio
P12 = m.assign(escopo='secao_dados', estrato='todos')[['pais', 'ano', 'escopo', 'estrato', 'q', 'dom']].rename(columns={'q': 'qualquer_repositorio', 'dom': 'repositorio_domestico'}); P12['prop_dom'] = P12.repositorio_domestico / P12.qualquer_repositorio
P12.to_csv('painel_pais_ano_dicionario_ampliado.csv', index=False)
tot = m.groupby('pais')[['q0', 'q', 'd0', 'dom']].sum(); print('denominador total 16 países:', int(tot.q0.sum()), '->', int(tot.q.sum()), f'(+{100 * (tot.q.sum() / tot.q0.sum() - 1):.1f}%)')
for cc in ['CN', 'BR', 'US', 'GB', 'JP']: print(cc, 'menções', int(tot.loc[cc, 'q0']), '->', int(tot.loc[cc, 'q']), f'(+{100 * (tot.loc[cc, "q"] / tot.loc[cc, "q0"] - 1):.1f}%) | domésticos', int(tot.loc[cc, 'd0']), '->', int(tot.loc[cc, 'dom']))
for cc in ['CN', 'BR']:
    x = P12[P12.pais == cc].set_index('ano'); print(cc, 'proporção doméstica % por ano, dicionário ampliado:', ' '.join(f'{y}:{100 * x.loc[y, "prop_dom"]:.2f}' for y in x.index))
try:
    r12 = h2(P12, 'secao_dados', 'dicionário ampliado'); print('estudo de evento p.p.:', ' '.join(f'{y}:{100 * r12["evpp"][y]:.1f}' for y in r12['evpp'].index))
    r12b = h2(P12, 'secao_dados', 'dicionário ampliado', corte=2019)
except Exception as e: print('h2 falhou:', repr(e)[:300])

# %% célula 60
print(v.groupby(['pais', 'estrato']).ano.agg(lambda s: ' '.join(f'{k}:{n}' for k, n in s.value_counts().sort_index().items())).to_string())
for cc in ['CN', 'BR']:
    ok = v[(v.pais == cc) & v.estrato.str.startswith('A') & (v.codigo != 'X')]; n = len(ok)
    for k, rot in [('D', 'depósito próprio'), ('R', 'reúso'), ('U', 'incerto'), ('N', 'menção falsa')]:
        x = int((ok.codigo == k).sum()); lo, hi = wilson(x, n); print(f'{cc} {rot}: {x}/{n} = {100 * x / n:.1f}% (IC95 {100 * lo:.1f} a {100 * hi:.1f})')
    print(cc, 'declaração extraída:', int((~v[(v.pais == cc)].sem_texto).sum()), 'de 300 | casamento automático do dicionário no estrato A:', int((ok.n_casas > 0).sum()), 'de', n)
print('periódicos distintos na amostra:', v.periodico.nunique(), '| hashes:', hashlib.sha256(open('validacao_amostra_codificada.csv', 'rb').read()).hexdigest()[:16], hashlib.sha256(open('dicionario_repositorios_v1_2_sensibilidade.json', 'rb').read()).hexdigest()[:16])

# %% célula 61
pub = pd.read_csv('validacao_amostra_codificada.csv')[['id', 'pais', 'estrato', 'pmcid', 'ano', 'janela', 'periodico', 'entradas', 'domestico_auto', 'sem_texto', 'codigo']]
pub.to_csv('validacao_codificada_publica.csv', index=False)
arqs = sorted(f for f in os.listdir('.') if os.path.isfile(f) and f.rsplit('.', 1)[-1] in ('csv', 'json', 'png', 'md', 'py', 'txt'))
tot = 0
for f in arqs:
    b = open(f, 'rb').read(); tot += len(b); print(f'{hashlib.sha256(b).hexdigest()}  {len(b):>9d}  {f}')
print(len(arqs), 'arquivos,', round(tot / 1e6, 2), 'MB | consultas em cache:', len(os.listdir('.cache/liinc/coleta')) if os.path.isdir('.cache/liinc/coleta') else '?')

# %% célula 62
import warnings; warnings.filterwarnings('ignore')
vz = v[v.declaracao.fillna('').str.strip().str.len() < 5][['id', 'codigo', 'sem_texto']]; print('declaração vazia:', vz.to_dict('records'))
sen = v[v.declaracao.fillna('').str.contains(r'password|passcode|senha|token', case=False, regex=True)]; print('com campo de senha ou token:', list(sen.id), '| estratos:', sen.estrato.value_counts().to_dict())
for nome in ['inf', 'atr', 'ind', 'ent', 'cm', 'comp', 'H3', 'Sd', 'sc', 'pp_', 'N2', 'r3', 'D11']:
    o = globals().get(nome)
    if isinstance(o, pd.DataFrame): print(nome, o.shape, list(o.columns)[:14])
    else: print(nome, type(o).__name__, (list(o)[:8] if isinstance(o, dict) else str(o)[:120]))

# %% célula 63
for r in v[v.id.isin(['BRB025', 'BRB028', 'BRB036', 'BRB070'])].itertuples():
    x = open(os.path.join(VDIR, r.pmcid + '.xml'), encoding='utf-8', errors='replace').read(); t = re.sub(r'<[^>]+>', ' ', x); t = re.sub(r'\s+', ' ', t)
    ms_ = [m.start() for m in re.finditer(r'data availab|availability of data|data sharing|disponibilidade d|data access|data statement|data are available|data is available|datasets? (used|generated|analy)', t, flags=re.I)]
    print(r.id, r.pmcid, r.ano, r.periodico, '| xml', len(x), '| trechos:', len(ms_)); [print('   ', t[max(0, i - 30):i + 260]) for i in ms_[:2]]
print('inf Brasil:'); print(inf[inf.entrada.str.startswith('br')].to_string(index=False))
print('H3:', {k: (v_ if not hasattr(v_, 'shape') else v_.shape) for k, v_ in H3['secao_dados'].items()} if isinstance(H3['secao_dados'], dict) else H3['secao_dados'])
print(Pc[(Pc.pais == 'CN') & (Pc.escopo == 'secao_dados') & Pc.estrato.str.contains('financ')].pivot(index='ano', columns='estrato', values=['qualquer_repositorio', 'repositorio_domestico']).astype(int).to_string())
print('países com estrato de financiamento:', Pc[Pc.estrato.str.contains('financ')].pais.unique())

# %% célula 64
rng = np.random.default_rng(20261229)
# 1) validação: BRB025 cita GEO (GSE) fora da seção indexada; BRB028 e BRB070 sem repositório; BRB036 sem declaração
v.loc[v.id == 'BRB025', 'codigo'] = 'FN: GEO (número de acesso, tabela de especificações)'; v.loc[v.id == 'BRB036', 'codigo'] = 'X'
VAL = {}
for cc in ['CN', 'BR']:
    a = v[(v.pais == cc) & v.estrato.str.startswith('A') & (v.codigo != 'X')]; b = v[(v.pais == cc) & v.estrato.str.startswith('B') & (v.codigo != 'X')]; nfn = int(b.codigo.str.startswith('FN').sum()); nB = len(b)
    prec = 1 - (a.codigo == 'N').mean(); NA, NB = popA[cc], pop[cc] - popA[cc]; lo, hi = wilson(nfn, nB)
    rec = NA * prec / (NA * prec + NB * nfn / nB); sims = NA * rng.beta(len(a) - (a.codigo == 'N').sum() + .5, (a.codigo == 'N').sum() + .5, 20000); simb = NB * rng.beta(nfn + .5, nB - nfn + .5, 20000); rs = np.percentile(sims / (sims + simb), [2.5, 97.5])
    VAL[cc] = dict(nA=len(a), nB=nB, fn=nfn, prec=prec, rec=rec); print(f'{cc} | B avaliáveis {nB}, não captados {nfn} ({100 * nfn / nB:.1f}%; Wilson {100 * lo:.1f} a {100 * hi:.1f}) | NA {int(NA)} NB {int(NB)} | revocação {100 * rec:.0f}% | intervalo só com Wilson de B: {100 * NA * prec / (NA * prec + NB * hi):.0f} a {100 * NA * prec / (NA * prec + NB * lo):.0f} | simulação beta (A e B): {rs[0] * 100:.0f} a {rs[1] * 100:.0f}')
v.drop(columns=['casas']).assign(entradas=[','.join(e for e, _ in cs) for cs in v.casas]).to_csv('validacao_amostra_codificada.csv', index=False)
pubc = ['id', 'pais', 'estrato', 'pmcid', 'ano', 'janela', 'periodico', 'entradas', 'domestico_auto', 'sem_texto', 'codigo']; pd.read_csv('validacao_amostra_codificada.csv')[pubc].to_csv('validacao_codificada_publica.csv', index=False)
# 2) H5 Brasil em três categorias
print('blocos:', comp.bloco.unique(), '| medidas do bloco brasileiro:', comp[comp.bloco == 'brasil_por_repositorio'].medida.unique()[:25])

# %% célula 65
br = comp[(comp.bloco == 'brasil_por_repositorio') & (comp.escopo == 'secao_dados')].groupby('medida')['n'].sum(); br.index = br.index.str.replace('repositorio:', ''); br = br[br > 0]
cat = {'scielo_data': 'rede de distribuição estrangeira', 'unifesp': 'rede de distribuição estrangeira', 'ufscar': 'hospedagem em rede estrangeira', 'attodata': 'hospedagem em rede estrangeira', 'fgv': 'hospedagem em rede estrangeira', 'sibbr': 'hospedagem em rede estrangeira'}
h5 = br.groupby(lambda k: cat.get(k, 'rede nacional')).sum(); nt = int(br.sum()); print('H5 Brasil, seção de dados:', br.sort_values(ascending=False).to_dict())
for k, x in h5.items(): lo, hi = wilson(int(x), nt); print(f'   {k}: {int(x)}/{nt} = {100 * x / nt:.1f}% (IC95 {100 * lo:.1f} a {100 * hi:.1f})')
x = nt - int(br.get('scielo_data', 0)); print(f'   sem SciELO Data: {int(h5.sum() - h5.get("rede nacional", 0) - br.get("scielo_data", 0))}/{x} em rede estrangeira')
# H3: diferença em diferenças entre estratos de financiamento na China, com incerteza binomial
f = Pc[(Pc.pais == 'CN') & (Pc.escopo == 'secao_dados') & Pc.estrato.str.contains('financ')].pivot(index='ano', columns='estrato', values=['qualquer_repositorio', 'repositorio_domestico'])
def dd3(dom, tot):
    S_ = dom / tot; pre = S_.index < 2018; return (S_[~pre].mean() - S_[pre].mean())
N_ = f['qualquer_repositorio'].astype(int); K_ = f['repositorio_domestico'].astype(int); c1, c0 = 'com_financiamento_nacional', 'sem_financiamento_nacional'
est = dd3(K_[c1], N_[c1]) - dd3(K_[c0], N_[c0]); bs = []
for _ in range(10000):
    k1 = rng.binomial(N_[c1].values, (K_[c1] / N_[c1]).values); k0 = rng.binomial(N_[c0].values, (K_[c0] / N_[c0]).values); bs.append(dd3(pd.Series(k1, index=N_.index), N_[c1]) - dd3(pd.Series(k0, index=N_.index), N_[c0]))
print(f'H3: ganho com financiamento {100 * dd3(K_[c1], N_[c1]):.2f} p.p.; sem {100 * dd3(K_[c0], N_[c0]):.2f} p.p.; diferença {100 * est:.2f} p.p. (IC95 binomial paramétrico {100 * np.percentile(bs, 2.5):.1f} a {100 * np.percentile(bs, 97.5):.1f})')
# índices: dependência entre dimensões, 2018-2026
i2 = ind[ind.periodo == '2018-2026'].set_index('pais'); print('correlação de Pearson entre países (n=16):', i2[['J', 'I', 'P']].corr().round(3).to_dict()); print('Spearman:', i2[['J', 'I', 'P']].corr(method='spearman').round(3).to_dict())
for nome, cols in [('J e I', ['J', 'I']), ('J e P', ['J', 'P']), ('I e P', ['I', 'P'])]:
    s2 = i2[cols].mean(axis=1); cl = np.where(s2 >= .5, np.where(i2.A >= .5, 'cooperativa', 'fechada'), np.where(i2.A >= .5, 'colonizada', 'não prevista')); print(f'S com {nome}: CN {s2["CN"]:.3f} BR {s2["BR"]:.3f} US {s2["US"]:.3f} GB {s2["GB"]:.3f} | classes:', pd.Series(cl).value_counts().to_dict(), '| mudam em relação à principal:', list(i2.index[cl != i2.classe.values]) if 'classe' in i2 else '')
print('classes principais:', i2.classe.value_counts().to_dict(), '| rótulos:', i2.classe.unique())
# custódia em quatro tipos (ponderada por menção, seção de dados, 2018-2026)
e = ent[(ent.escopo == 'secao_dados') & (ent.estrato == 'todos') & ent.ano.between(2018, 2026) & ent.entrada.isin(atr.entrada)].copy(); print('medidas em ent:', e.medida.unique()[:4], '| us_massive total:', int(e[e.entrada == 'us_massive'].n.sum()))
e['tipo'] = np.where(e.jur == e.pais, 'nacional', np.where(e.jur == 'INT', 'internacional', np.where(e.comercial.astype(bool), 'estrangeira comercial', 'estrangeira pública ou acadêmica')))
cu = e.pivot_table(index='pais', columns='tipo', values='n', aggfunc='sum', fill_value=0); cu = cu.div(cu.sum(axis=1), axis=0)[['nacional', 'estrangeira pública ou acadêmica', 'estrangeira comercial', 'internacional']]
print((100 * cu).round(1).to_string()); cu.to_csv('custodia_quatro_tipos_2018_2026.csv')
e['us'] = (e.jur == 'US') & (e.pais != 'US'); print('parcela das menções em repositórios sob jurisdição dos EUA (%):', (100 * e[e.us].groupby('pais').n.sum() / e.groupby('pais').n.sum()).round(1).to_dict())
dc = e[(e.jur == e.pais) & e.comercial.astype(bool)].groupby('pais').n.sum() / e.groupby('pais').n.sum(); print('nacional com mantenedor comercial (%):', (100 * dc.dropna()).round(1).to_dict())

# %% célula 66
for f in ['validacao_codificada_publica.csv', 'custodia_quatro_tipos_2018_2026.csv']: print(hashlib.sha256(open(f, 'rb').read()).hexdigest(), f)
pb = pd.read_csv('validacao_codificada_publica.csv'); print(list(pb.columns), '| ocorrências de senha ou token na versão pública:', int(pb.astype(str).apply(lambda s: s.str.contains('password|passcode|senha|token', case=False)).values.sum()), '| códigos:', pb.codigo.str.slice(0, 2).value_counts().to_dict())
