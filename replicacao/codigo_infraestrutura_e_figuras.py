# Código executado para a camada de infraestrutura (DNS com sub-rede de cliente e RIPEstat) e para as figuras, na ordem de execução (29/12/2026).
# Registro das células como foram executadas. Única alteração: endereços de e-mail trocados por um endereço genérico.

# %% célula 1
import os, json, urllib.request, urllib.parse, urllib.error, datetime
import pandas as pd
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

# %% célula 2
import os, json, time, urllib.request, urllib.parse, urllib.error, datetime, csv
from concurrent.futures import ThreadPoolExecutor
CACHE = os.path.join(os.environ.get('CS_WORKDIR', os.getcwd()), '.cache', 'liinc_infra'); os.makedirs(CACHE, exist_ok=True)
UA = {'User-Agent': 'liinc-sovereignty/1.0 (mailto:contato@exemplo.org)'}
def getj(url, timeout=25, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r: return json.loads(r.read())
        except Exception as e:
            err = repr(e)[:100]; time.sleep(1.5 * (k + 1))
    return {'_erro': err}
HOSTS = {  # host principal de cada entrada do dicionário v1 (um ou mais)
 'cn_gsa': ['ngdc.cncb.ac.cn'], 'cn_ngdc': ['ngdc.cncb.ac.cn', 'bigd.big.ac.cn'], 'cn_cngb': ['db.cngb.org'], 'cn_node': ['www.biosino.org'], 'cn_scidb': ['www.scidb.cn'], 'cn_iprox': ['www.iprox.cn'],
 'cn_tpdc': ['data.tpdc.ac.cn'], 'cn_nmdc': ['nmdc.cn'], 'cn_pku': ['opendata.pku.edu.cn'], 'cn_terra': ['www.geodata.cn', 'www.ncdc.ac.cn', 'www.geodoi.ac.cn', 'www.nssdc.ac.cn', 'nadc.china-vo.org'],
 'cn_outros': ['instdb.casdc.cn', 'www.nbsdc.cn', 'www.ncmi.cn', 'www.nhepsdc.cn', 'www.forestdata.cn'], 'cn_gigadb': ['gigadb.org'], 'cn_gitee': ['gitee.com'],
 'br_scielo': ['data.scielo.org'], 'br_inst': ['redu.unicamp.br', 'arcadados.fiocruz.br', 'www.redape.dados.embrapa.br', 'bdc.c3sl.ufpr.br', 'aleia.ibict.br', 'depositadados.ibict.br', 'repositorio.uspdigital.usp.br', 'repositorio.unesp.br', 'domusdados.unifesp.br', 'dataverse.fgv.br', 'dadosdepesquisa.ufg.br', 'ppbio.inpa.gov.br'],
 'us_sra': ['www.ncbi.nlm.nih.gov'], 'us_geo': ['www.ncbi.nlm.nih.gov'], 'us_genbank': ['www.ncbi.nlm.nih.gov'], 'us_ncbi': ['www.ncbi.nlm.nih.gov'], 'us_dryad': ['datadryad.org'], 'us_osf': ['osf.io'], 'us_harvard': ['dataverse.harvard.edu'],
 'us_kaggle': ['www.kaggle.com'], 'us_synapse': ['www.synapse.org'], 'us_physionet': ['physionet.org'], 'us_openneuro': ['openneuro.org'], 'us_vivli': ['vivli.org'], 'us_icpsr': ['www.icpsr.umich.edu'], 'us_massive': ['massive.ucsd.edu'],
 'us_metabo': ['www.metabolomicsworkbench.org'], 'us_tcia': ['www.cancerimagingarchive.net'], 'us_outros': ['flowrepository.org', 'www.morphosource.org', 'ieee-dataport.org', 'nda.nih.gov', 'dandiarchive.org', 'www.immport.org', 'qdr.syr.edu'],
 'us_github': ['github.com'], 'us_codigo': ['gitlab.com', 'bitbucket.org', 'codeocean.com', 'huggingface.co'],
 'int_zenodo': ['zenodo.org'], 'int_ena': ['www.ebi.ac.uk'], 'int_ega': ['ega-archive.org'], 'int_biostudies': ['www.ebi.ac.uk'], 'int_pride': ['www.ebi.ac.uk'], 'int_px': ['www.proteomexchange.org'], 'int_ebi': ['www.ebi.ac.uk'], 'int_pdb': ['www.rcsb.org', 'www.wwpdb.org'],
 'gb_figshare': ['figshare.com'], 'gb_ukds': ['ukdataservice.ac.uk'], 'nl_mendeley': ['data.mendeley.com'], 'nl_outros': ['dataverse.nl', 'data.4tu.nl', 'dans.knaw.nl'], 'de_pangaea': ['www.pangaea.de'], 'de_gisaid': ['gisaid.org'],
 'de_outros': ['edmond.mpg.de', 'heidata.uni-heidelberg.de', 'www.gfbio.org', 'www.radar-service.eu', 'gin.g-node.org', 'darus.uni-stuttgart.de'],
 'jp_ddbj': ['www.ddbj.nig.ac.jp'], 'jp_jpost': ['repository.jpostdb.org'], 'kr_kbds': ['kbds.re.kr', 'www.kobic.re.kr'], 'in_ibdc': ['ibdc.dbtindia.gov.in'], 'za_rep': ['www.datafirst.uct.ac.za', 'www.saeon.ac.za'],
 'mx_rep': ['repositorionacionalcti.mx', 'datos.unam.mx'], 'ar_rep': ['ri.conicet.gov.ar', 'rdu.unc.edu.ar'], 'au_rep': ['ada.edu.au', 'researchdata.edu.au', 'data.csiro.au', 'bridges.monash.edu'], 'ca_rep': ['borealisdata.ca', 'www.frdr-dfdr.ca'],
 'fr_rep': ['entrepot.recherche.data.gouv.fr', 'data.inrae.fr', 'www.seanoe.org'], 'it_rep': ['dataverse.unimi.it', 'researchdata.cab.unipd.it', 'amsacta.unibo.it'], 'es_rep': ['digital.csic.es', 'edatos.consorciomadrono.es', 'dataverse.csuc.cat'],
}
VISTAS = {'US': '128.32.0.0/24', 'BR': '200.160.0.0/24', 'CN': '202.112.0.0/24'}
hosts = sorted({h for v in HOSTS.values() for h in v})
def dns(h, sub):
    j = getj('https://dns.google/resolve?' + urllib.parse.urlencode({'name': h, 'type': 'A', 'edns_client_subnet': sub}))
    ips = [a['data'] for a in j.get('Answer', []) or [] if a.get('type') == 1]
    cn = [a['data'].rstrip('.') for a in j.get('Answer', []) or [] if a.get('type') == 5]
    return ips, cn, j.get('Status'), j.get('_erro')
asn_cache = {}; ip_cache = {}
def ip_info(ip):
    if ip in ip_cache: return ip_cache[ip]
    d = getj('https://stat.ripe.net/data/network-info/data.json?' + urllib.parse.urlencode({'resource': ip})).get('data', {})
    a = (d.get('asns') or [None])[0]; ip_cache[ip] = (a, d.get('prefix')); return ip_cache[ip]
def asn_info(a):
    if a in asn_cache: return asn_cache[a]
    ov = getj('https://stat.ripe.net/data/as-overview/data.json?resource=AS' + str(a)).get('data', {})
    cc = getj('https://stat.ripe.net/data/rir-stats-country/data.json?resource=AS' + str(a)).get('data', {})
    pais = ((cc.get('located_resources') or [{}])[0]).get('location')
    asn_cache[a] = (ov.get('holder'), pais); return asn_cache[a]
def um(h):
    out = []
    for v, sub in VISTAS.items():
        ips, cn, st, err = dns(h, sub)
        ip = ips[0] if ips else None
        a, pref = ip_info(ip) if ip else (None, None)
        hol, pais = asn_info(a) if a else (None, None)
        out.append({'host': h, 'vista': v, 'ip': ip, 'n_ips': len(ips), 'cname': ' > '.join(cn), 'asn': a, 'prefixo': pref, 'operador': hol, 'pais_asn': pais, 'status_dns': st, 'erro': err})
    return out
with ThreadPoolExecutor(6) as ex: linhas = [r for rs in ex.map(um, hosts) for r in rs]
quando = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
ent = [{'entrada': e, 'host': h} for e, hs in HOSTS.items() for h in hs]
with open('infra_hosts_v1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()) + ['coletado_em']); w.writeheader()
    for r in linhas: w.writerow({**r, 'coletado_em': quando})
with open('infra_entradas_hosts_v1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['entrada', 'host']); w.writeheader(); w.writerows(ent)
import pandas as pd
df = pd.DataFrame(linhas)
print('hosts:', len(hosts), '| linhas:', len(df), '| sem IP:', int(df['ip'].isna().sum()), '| coletado em', quando)
piv = df.pivot(index='host', columns='vista', values='pais_asn'); piv['operador_US'] = df[df.vista == 'US'].set_index('host')['operador'].str.slice(0, 46)
piv['muda_com_a_vista'] = piv[['US', 'BR', 'CN']].nunique(axis=1, dropna=False) > 1
pd.set_option('display.width', 220); pd.set_option('display.max_rows', 300); pd.set_option('display.max_colwidth', 50)
print(piv.to_string())

# %% célula 3
import pandas as pd, os
base = os.path.join(os.environ.get('CS_WORKDIR', os.getcwd()))
def acha(nome):
    for d in [os.getcwd(), os.path.join(base, 'results'), base]:
        p = os.path.join(d, nome)
        if os.path.exists(p): return p
h = pd.read_csv(acha('infra_hosts_v1.csv')); e = pd.read_csv(acha('infra_entradas_hosts_v1.csv'))
w = h.pivot(index='host', columns='vista', values='pais_asn').add_prefix('rede_'); op = h[h.vista == 'US'].set_index('host')[['operador', 'asn', 'cname']]
t = e.merge(w, left_on='host', right_index=True, how='left').merge(op, left_on='host', right_index=True, how='left')
pri = t.groupby('entrada', sort=False).first().reset_index()
print('\n'.join(f"{r.entrada}|{r.host}|{r.rede_US},{r.rede_BR},{r.rede_CN}|{str(r.operador)[:34]}" for r in pri.itertuples()))
print('--- hosts secundários com rede diferente do principal')
for ent, g in t.groupby('entrada', sort=False):
    if g['rede_US'].nunique(dropna=False) > 1: print(ent, list(zip(g['host'], g['rede_US'], g['operador'].astype(str).str.slice(0, 24))))

# %% célula 4
import pandas as pd, os, json, urllib.request, urllib.parse, datetime, re
base = os.environ.get('CS_WORKDIR', os.getcwd())
def acha(nome):
    for d in [os.getcwd(), os.path.join(base, 'results'), base]:
        p = os.path.join(d, nome)
        if os.path.exists(p): return p
h = pd.read_csv(acha('infra_hosts_v1.csv')); e = pd.read_csv(acha('infra_entradas_hosts_v1.csv'))
VISTAS = {'US': '128.32.0.0/24', 'BR': '200.160.0.0/24', 'CN': '202.112.0.0/24'}
def gj(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'estudo-academico-ufes/1.0'}), timeout=25) as r: return json.loads(r.read().decode())
    except Exception as ex: return {'_erro': type(ex).__name__ + ': ' + str(ex)[:80]}
novas = []
for host in ['ibdc.dbt.gov.in', 'ibdc.rcb.res.in', 'inda.rcb.ac.in']:
    for v, sub in VISTAS.items():
        d = gj('https://dns.google/resolve?' + urllib.parse.urlencode({'name': host, 'type': 'A', 'edns_client_subnet': sub}))
        ips = [a['data'] for a in d.get('Answer', []) if a.get('type') == 1]; cn = [a['data'] for a in d.get('Answer', []) if a.get('type') == 5]
        lin = {'host': host, 'vista': v, 'ip': ips[0] if ips else None, 'n_ips': len(ips), 'cname': cn[-1] if cn else None, 'status_dns': d.get('Status'), 'erro': d.get('_erro'), 'coletado_em': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ')}
        if ips:
            ni = gj('https://stat.ripe.net/data/network-info/data.json?resource=' + ips[0]).get('data', {})
            asn = (ni.get('asns') or [None])[0]; lin['asn'] = asn; lin['prefixo'] = ni.get('prefix')
            if asn:
                lin['operador'] = gj(f'https://stat.ripe.net/data/as-overview/data.json?resource=AS{asn}').get('data', {}).get('holder')
                loc = gj(f'https://stat.ripe.net/data/rir-stats-country/data.json?resource=AS{asn}').get('data', {}).get('located_resources') or [{}]
                lin['pais_asn'] = loc[0].get('location')
        novas.append(lin)
nv = pd.DataFrame(novas); print(nv[['host', 'vista', 'ip', 'asn', 'operador', 'pais_asn', 'status_dns', 'erro']].to_string(index=False))

# %% célula 5
def resolve_host(host):
    out = []
    for v, sub in VISTAS.items():
        d = gj('https://dns.google/resolve?' + urllib.parse.urlencode({'name': host, 'type': 'A', 'edns_client_subnet': sub}))
        ips = [a['data'] for a in d.get('Answer', []) if a.get('type') == 1]; cn = [a['data'] for a in d.get('Answer', []) if a.get('type') == 5]
        lin = {'host': host, 'vista': v, 'ip': ips[0] if ips else None, 'n_ips': len(ips), 'cname': cn[-1] if cn else None, 'status_dns': d.get('Status'), 'erro': d.get('_erro'), 'coletado_em': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')}
        if ips:
            ni = gj('https://stat.ripe.net/data/network-info/data.json?resource=' + ips[0]).get('data', {})
            asn = (ni.get('asns') or [None])[0]; lin['asn'] = asn; lin['prefixo'] = ni.get('prefix')
            if asn:
                lin['operador'] = gj(f'https://stat.ripe.net/data/as-overview/data.json?resource=AS{asn}').get('data', {}).get('holder')
                loc = gj(f'https://stat.ripe.net/data/rir-stats-country/data.json?resource=AS{asn}').get('data', {}).get('located_resources') or [{}]
                lin['pais_asn'] = loc[0].get('location')
        out.append(lin)
    return out
BRX = {'repositoriopesquisas.ibict.br': 'br_inst', 'repositoriodatasharingfapesp.uspdigital.usp.br': 'br_inst', 'repositorio.ufscar.br': 'br_inst', 'rdados.udesc.br': 'br_inst', 'cedap.ufrgs.br': 'br_inst', 'dataverse.ideal.ufpb.br': 'br_inst', 'sibbr.gov.br': 'br_inst', 'www.sibbr.gov.br': 'br_inst', 'attodata.org': 'br_inst', 'www.attodata.org': 'br_inst'}
ex = []
for hst in BRX: ex += resolve_host(hst)
ex = pd.DataFrame(ex)
h11 = pd.concat([h[h.host != 'ibdc.dbtindia.gov.in'], nv[nv.host == 'ibdc.rcb.res.in'], ex], ignore_index=True)
e11 = pd.concat([e[e.host != 'ibdc.dbtindia.gov.in'], pd.DataFrame({'entrada': ['in_ibdc'] + list(BRX.values()), 'host': ['ibdc.rcb.res.in'] + list(BRX)})], ignore_index=True)
CDN = r'cloudflare|cdn77|datacamp|zenlayer|akamai|fastly'
h11['rede_de_distribuicao'] = h11['operador'].fillna('').str.contains(CDN, case=False)
os.makedirs('results', exist_ok=True) if not os.path.exists('results') else None
h11.to_csv(os.path.join(os.path.dirname(acha('infra_hosts_v1.csv')), 'infra_hosts_v1_1.csv'), index=False); e11.to_csv(os.path.join(os.path.dirname(acha('infra_hosts_v1.csv')), 'infra_entradas_hosts_v1_1.csv'), index=False)
print(ex[['host', 'vista', 'ip', 'operador', 'pais_asn', 'status_dns']].to_string(index=False))
w = h11.pivot_table(index='host', columns='vista', values='pais_asn', aggfunc='first'); cd = h11.groupby('host')['rede_de_distribuicao'].any(); opb = h11[h11.vista == 'BR'].set_index('host')['operador']
m = e11.merge(w, left_on='host', right_index=True, how='left').merge(cd.rename('cdn'), left_on='host', right_index=True, how='left')
print('hosts:', h11.host.nunique(), '| linhas:', len(h11), '| hosts sem IP:', sorted(set(h11[h11.ip.isna()].host)))
print('INFRA=' + json.dumps([[r.entrada, r.host, r.US if isinstance(r.US, str) else '', r.BR if isinstance(r.BR, str) else '', r.CN if isinstance(r.CN, str) else '', int(bool(r.cdn))] for r in m.itertuples()], separators=(',', ':')))

# %% célula 6
import os, json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9, 8, 7))
DF = json.loads('{"Sd":{"AR":[0.0,0.0,0.0,0.0,0.0,0.0,0.0,1.036,1.546,3.125,2.553],"AU":[2.051,1.257,0.876,1.311,2.102,1.395,1.592,1.163,2.062,1.107,1.65],"BR":[0.0,0.376,0.282,0.441,0.21,1.015,1.376,1.353,1.276,1.408,1.519],"CA":[0.351,0.569,0.458,0.83,1.164,1.482,1.067,0.884,0.89,1.241,0.837],"CN":[1.382,4.265,5.281,5.579,9.439,12.546,16.861,18.494,20.6,23.319,26.303],"DE":[2.098,4.135,3.251,2.455,2.904,3.201,3.332,2.753,2.157,2.024,1.715],"ES":[1.114,0.868,1.235,1.245,0.376,0.365,1.082,1.045,1.002,1.363,1.479],"FR":[0.183,0.0,0.0,0.516,0.63,0.666,1.102,1.739,2.299,1.976,1.839],"GB":[18.547,15.957,14.395,16.11,15.836,14.612,13.152,13.532,14.33,14.189,13.93],"IN":[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.505,1.505,1.267],"IT":[0.0,0.0,0.0,0.162,0.559,0.485,0.635,0.898,0.723,1.064,1.321],"JP":[29.396,27.462,23.662,26.644,25.97,25.729,23.223,24.511,25.369,24.979,23.703],"KR":[0.0,0.0,0.0,0.274,0.0,0.0,0.715,2.267,2.074,2.57,2.051],"MX":[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0],"US":[77.97,74.581,72.236,72.596,70.707,68.455,66.914,66.193,65.877,64.047,62.31],"ZA":[0.806,1.399,2.66,1.515,1.718,3.226,2.296,3.133,2.128,1.429,1.587]},"anos_sd":[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025,2026],"sc":{"china":[0.0,0.0,0.089,0.214,0.667,0.637,0.96,1.639,2.367,2.976,4.994,6.892,9.328,11.692,13.616,15.927,18.849],"sintetico":[0.04,0.097,0.152,0.288,0.662,0.941,1.115,1.228,1.328,1.603,1.75,1.872,1.76,1.91,2.126,2.309,2.268]},"anos_sc":[2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025,2026],"h3":{"com_financiamento_nacional":[0.774,4.729,5.833,6.592,11.482,14.843,20.791,22.295,24.215,27.709,31.623],"sem_financiamento_nacional":[2.016,3.693,4.497,3.97,6.352,8.866,10.509,12.377,14.757,16.832,18.366]},"gen":[0.0,2.486,3.064,5.941,10.713,13.555,18.547,22.282,24.805,28.239,32.947],"pro":[10.0,25.641,33.898,32.432,40.8,44.811,49.153,52.547,59.596,62.083,71.566],"plano":{"CN":[0.0201,0.54,0.1814,0.6377],"BR":[0.0015,0.673,0.0072,0.7249],"IN":[0.0,0.5349,0.0045,0.6886],"ZA":[0.0091,0.6098,0.0148,0.7125],"MX":[0.0,0.5292,0.0,0.6863],"AR":[0.0,0.6379,0.0095,0.7221],"KR":[0.0,0.5879,0.0107,0.631],"JP":[0.2107,0.6361,0.1699,0.6982],"DE":[0.0263,0.5925,0.0176,0.7061],"GB":[0.1061,0.5675,0.1043,0.7091],"FR":[0.0006,0.5813,0.0101,0.6915],"IT":[0.0,0.5819,0.0053,0.7012],"ES":[0.0078,0.5607,0.0079,0.6995],"US":[0.7975,0.5059,0.6744,0.6188],"CA":[0.0037,0.5304,0.0071,0.6577],"AU":[0.0095,0.5557,0.0077,0.6725]}}')
json.dump(DF, open('dados_figuras.json', 'w'))
Sd = pd.DataFrame(DF['Sd'], index=DF['anos_sd']); anos_sc = DF['anos_sc']; scc, scs = DF['sc']['china'], DF['sc']['sintetico']; h3 = pd.DataFrame(DF['h3'], index=DF['anos_sd']); gen = pd.Series(DF['gen'], index=DF['anos_sd']); pro = pd.Series(DF['pro'], index=DF['anos_sd'])
COMP = ['IN', 'ZA', 'MX', 'AR', 'KR', 'JP', 'DE', 'GB', 'FR', 'IT', 'ES', 'US', 'CA', 'AU']; COR_CN, COR_BR, CINZA = '#D55E00', '#0072B2', '#8C8C8C'
print('conferência: China 2017 e 2026', Sd.loc[2017, 'CN'], Sd.loc[2026, 'CN'], '| Brasil máx.', Sd['BR'].max(), '| sintético 2026', scs[-1], '| China qualquer seção 2026', scc[-1])
# Shows: figura1_trajetorias.png: Proporção doméstica de menções a repositórios: quatro gráficos de linha, ano no eixo horizontal e percentual no vertical. Na seção de dados a China vai de 4,3% (2017) a 26,3% (2026) e o Brasil fica abaixo de 1,6%.
# Methods: figura1_trajetorias.png
# 1. Contagens da Europe PMC por país de afiliação e ano, coletadas em 29/12/2026, com o dicionário corrigido (MassIVE só por domínio); as séries vêm do arquivo dados_figuras.json, exportado da análise.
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
ax.plot(anos_sc, scs, color=CINZA, lw=1.2, ls=(0, (4, 2)), zorder=2); ax.plot(anos_sc, scc, color=COR_CN, lw=1.8, marker='o', ms=3.2, zorder=4)
ax.text(2026.3, scc[-1], 'China', color='#A34700', fontsize=8, va='center'); ax.text(2026.3, scs[-1] + 1.0, 'controle\nsintético', color='#5E5E5E', fontsize=7, va='center', linespacing=0.9)
ax.set_title('Qualquer seção'); ax.set_ylim(-0.6, 21); ax.set_xlim(2009.5, 2032.5); ax.set_xticks([2010, 2014, 2018, 2022, 2026])
ax = axs[1, 0]
ax.plot(h3.index, h3['com_financiamento_nacional'], color=COR_CN, lw=1.8, marker='o', ms=3.2); ax.plot(h3.index, h3['sem_financiamento_nacional'], color=COR_CN, lw=1.2, ls=(0, (4, 2)), marker='^', ms=3.2, mfc='white')
ax.text(2026.25, h3.loc[2026, 'com_financiamento_nacional'], 'com', color='#A34700', fontsize=8, va='center'); ax.text(2026.25, h3.loc[2026, 'sem_financiamento_nacional'], 'sem', color='#A34700', fontsize=8, va='center')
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
# Shows: figura2_plano.png: Plano soberania e abertura: dispersão com setas, índice de soberania S no eixo horizontal e abertura A no vertical, 16 países em 2016-2017 e 2018-2026. A China passa de S 0,02 para 0,18 e o Brasil de 0,002 para 0,007; só os Estados Unidos ficam com S acima de 0,5.
# Methods: figura2_plano.png
# 1. Menções a repositórios na seção de dados, por país de afiliação, somadas em 2016-2017 e 2018-2026; cada artigo conta uma vez por repositório citado; valores do arquivo dados_figuras.json.
# 2. J = parcela das menções a repositórios sob jurisdição do país; I = parcela servida por rede do país; P = parcela em repositório doméstico sem mantenedor comercial; S = média de J, I e P.
# 3. A = parcela das menções a repositórios com acesso aberto e licença aberta no registro re3data.
# 4. Cada seta liga a posição do país em 2016-2017 à posição em 2018-2026; as linhas tracejadas marcam o limiar de 0,5 fixado no protocolo.
PL = DF['plano']; DEST = {'CN': (COR_CN, 'o'), 'BR': (COR_BR, 's'), 'US': ('#4D4D4D', 'D'), 'JP': ('#4D4D4D', '^'), 'GB': ('#4D4D4D', 'v')}
fig, ax = plt.subplots(figsize=(5.9, 3.5), layout='constrained')
ax.axvline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0); ax.axhline(0.5, color='#9A9A9A', lw=0.8, ls=(0, (4, 3)), zorder=0)
for p_, (x0, y0, x1, y1) in PL.items():
    if p_ in DEST:
        cor, mk = DEST[p_]
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', color=cor, lw=1.4 if p_ in ('CN', 'BR') else 1.0, shrinkA=2, shrinkB=2, mutation_scale=8), zorder=3)
        ax.scatter([x0], [y0], s=22, marker=mk, facecolor='white', edgecolor=cor, linewidth=1.1, zorder=4); ax.scatter([x1], [y1], s=24, marker=mk, color=cor, zorder=5)
    else:
        ax.plot([x0, x1], [y0, y1], color='#C4C4C4', lw=0.7, zorder=1); ax.scatter([x1], [y1], s=9, color='#B0B0B0', zorder=2)
ax.text(0.2, 0.578, 'China', color='#A34700', fontsize=8, va='center', ha='left')
ax.text(PL['BR'][2] - 0.012, PL['BR'][3] + 0.055, 'Brasil', color=COR_BR, fontsize=8, va='center', ha='left')
ax.text(PL['US'][2] + 0.015, PL['US'][3] + 0.04, 'Estados Unidos', color='#4D4D4D', fontsize=8, va='center', ha='center')
ax.text(PL['JP'][0] + 0.022, PL['JP'][1] + 0.012, 'Japão', color='#4D4D4D', fontsize=8, va='center')
ax.text(PL['GB'][2] + 0.005, PL['GB'][3] + 0.055, 'Reino Unido', color='#4D4D4D', fontsize=8, va='center')
for (x_, y_, t_) in [(0.25, 0.95, 'abertura colonizada'), (0.75, 0.95, 'soberania cooperativa'), (0.75, 0.06, 'soberania fechada'), (0.25, 0.06, 'combinação não prevista')]: ax.text(x_, y_, t_, color='#6B6B6B', fontsize=8, ha='center', va='center', style='italic')
ax.scatter([0.60], [0.30], s=22, marker='o', facecolor='white', edgecolor='#4D4D4D', linewidth=1.1); ax.text(0.615, 0.30, '2016-2017', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.23], s=24, marker='o', color='#4D4D4D'); ax.text(0.615, 0.23, '2018-2026', fontsize=7, va='center', color='#4D4D4D')
ax.scatter([0.60], [0.16], s=9, color='#B0B0B0'); ax.text(0.615, 0.16, 'outros 11 países (2018-2026)', fontsize=7, va='center', color='#4D4D4D')
ax.set_xlim(-0.03, 1.0); ax.set_ylim(0, 1.0); ax.set_xlabel('Índice de soberania (S)'); ax.set_ylabel('Abertura (A)'); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
out = 'figura2_plano.png'; fig.savefig(out); check_figure(fig, out, final_width_in=5.9, min_pt=7); plt.close(fig)
print(os.path.abspath('figura1_trajetorias.png'))
