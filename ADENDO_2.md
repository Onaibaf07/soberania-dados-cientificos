# Adendo 2 ao protocolo: correção do dicionário, coletas complementares, validação e desvios

Estudo registrado: Onde moram os dados científicos? Jurisdição, nuvem e soberania no Brasil e na China, 2010 a 2026. No artigo, o título passou a usar "infraestrutura" no lugar de "nuvem", porque o que se mede é a rede que responde pelo domínio do repositório, e não o provedor de armazenamento.
Protocolo v1.0: DOI 10.5281/zenodo.25758680. Adendo 1 (v1.1): DOI 10.5281/zenodo.25760506.
Data deste adendo: 29/12/2026, redigido depois da coleta principal e da análise. Ele não altera hipóteses nem desfechos. Registra o que foi feito além do previsto, o que foi feito de forma diferente e por quê.

## 1. Coleta principal

A coleta principal foi executada em 29/12/2026 conforme o Adendo 1: 30.130 consultas agregadas à Europe PMC (arquivo `coleta_contagens.csv`), para 16 países, dois escopos (seção de dados, 2016 a 2026; qualquer seção, 2010 a 2026) e os estratos previstos. Cada consulta ficou gravada com o texto, a data e a contagem devolvida. A reconstrução das consultas a partir do dicionário foi conferida em 400 consultas sorteadas, todas idênticas às gravadas.

## 2. Correção de uma entrada do dicionário

Depois da coleta, verificou-se que a entrada `us_massive` continha a frase "MassIVE", que a busca da Europe PMC trata sem distinção de caixa e que casa com o adjetivo inglês "massive". O efeito é pequeno na seção de dados (4.710 ocorrências) e grande em qualquer seção (428.802 ocorrências). A regra 3 do Adendo 1 já determinava que nomes que são palavras comuns valem apenas pelo domínio; a entrada escapou dessa regra por erro de curadoria.

Correção: a entrada passou a ter apenas o domínio `massive.ucsd.edu`. As medidas agregadas afetadas foram coletadas de novo (bloco `correcao_massive` de `coleta_complementar_contagens.csv`). O dicionário registrado (v1, SHA-256 314769649f...) não foi alterado; a correção está descrita aqui e aplicada no código de análise.

| Medida | Versão registrada | Versão corrigida |
|---|---|---|
| Artigos com menção, seção de dados, 16 países, 2016 a 2026 | 378.076 | 377.043 |
| Artigos com menção, qualquer seção, 16 países, 2010 a 2026 | 1.748.273 | 1.403.491 |
| H2, diferenças em diferenças, seção de dados (pontos percentuais) | 13,22 | 13,26 |
| H2, diferenças em diferenças, qualquer seção (pontos percentuais) | 7,23 | 8,84 |

Todos os resultados do artigo usam a versão corrigida. O painel original (`painel_pais_ano.csv`) e o corrigido (`painel_pais_ano_corrigido.csv`) integram o pacote de replicação.

## 3. Coletas complementares

Arquivo `coleta_complementar_contagens.csv`, 3.230 consultas, nenhuma sem resposta:

- `correcao_massive`: medidas agregadas com a entrada corrigida (seção 2).
- `pares`: pares de repositórios equivalentes para a China. Par genômico: GSA, NGDC e CNGBdb frente a SRA, ENA, GEO e GenBank. Par proteômico: iProX frente a PRIDE.
- `brasil_por_repositorio`: contagem por repositório institucional brasileiro, necessária para ponderar a camada de infraestrutura da entrada agregada `br_inst`.
- `nivel2`: segundo nível previsto na seção 6 do Adendo 1, com 442 domínios da re3data (`dicionario_nivel2_dominios.csv`).

Outras 11 consultas contaram, por ano, os artigos chineses com número de acesso de prefixo HRA (GSA-Human) na seção de dados. Essa contagem não estava prevista e foi incluída para qualificar H4.

## 4. Operacionalizações fixadas depois da coleta

O protocolo definiu as dimensões J, I, P e A e os limiares da tipologia, mas não o detalhe de codificação de A, P e I. As regras abaixo foram fixadas depois de conhecidos os resultados de H1 a H3 e antes do cálculo dos índices e de H4 e H5.

- A, abertura (critério principal): o registro re3data informa acesso aberto ("open") e ao menos uma licença entre CC, CC0, ODC, Public Domain, OGL, Apache License 2.0 e BSD. Critério alternativo, relatado junto: apenas o tipo de acesso.
- P, controle institucional: entrada sob jurisdição do país do autor e sem instituição responsável classificada como comercial na re3data. Entradas com mantenedor comercial: GigaDB, Kaggle, Figshare e Mendeley Data.
- I, infraestrutura: proporção das menções a entradas cujos domínios respondem em rede de operador do país do autor. Para Brasil, China e Estados Unidos, vale o ponto de vista do próprio país; para os outros 13, o ponto de vista dos Estados Unidos. Redes de distribuição de conteúdo foram marcadas à parte.
- Os índices usam proporções ponderadas por menção, na seção de dados, nos períodos 2016 a 2017, 2018 a 2026 e 2024 a 2026. Entradas genéricas (por exemplo NCBI) podem coexistir com específicas (por exemplo SRA) no mesmo artigo.
- O iProX não tem registro na re3data e foi codificado como acesso aberto, licença não declarada.
- Na camada de infraestrutura, o domínio registrado do IBDC (`ibdc.dbtindia.gov.in`) não resolvia e foi substituído por `ibdc.rcb.res.in`. Oito domínios de repositórios brasileiros foram acrescentados para a ponderação de `br_inst`. Total: 115 domínios, três pontos de vista (`infra_hosts_v1_1.csv`).

## 5. Desvios do protocolo

1. Correção da entrada `us_massive` (seção 2).
2. A contagem fracionária por país, prevista como sensibilidade, não é executável com contagens agregadas. Foi substituída pela análise dos artigos sem coautoria com os outros 15 países.
3. As regras da seção 4 foram fixadas depois de H1 a H3. Os resultados de H4 e H5 e a tipologia devem ser lidos com essa ressalva; o artigo relata os dois critérios de abertura e a sensibilidade a limiares de 0,4 e 0,6 e a pesos alternativos de S.
4. H2 foi registrada com período posterior iniciado em 2018 e inferência por permutação. Os resultados em logit e em pontos percentuais divergem quanto à pré-tendência (placebo de 2015: 1,95 em logit, primeira de 15 posições; 0,1 ponto percentual, 14ª de 15). O artigo relata as duas escalas.
5. O protocolo chamou a estimativa de H3 de "tripla diferença". Como os estratos de financiamento público chinês só existem para artigos da China, o que se calcula é uma diferença em diferenças entre estratos: para cada estrato, média das proporções domésticas anuais de 2018 a 2026 menos média de 2016 e 2017; a estimativa é a diferença entre os dois ganhos (15,62 e 7,87 pontos percentuais; diferença de 7,75). O intervalo de 95%, de 6,4 a 9,1 pontos, vem de 10.000 reamostragens binomiais das contagens anuais e cobre apenas a variação amostral das contagens.
6. A validação (seção 6), a análise com dicionário ampliado (seção 7) e as análises da seção 8 não estavam no protocolo.

## 6. Validação manual

- Amostra: 600 artigos, 150 por país focal (Brasil, China) e por estrato. Estrato A: artigo com menção a repositório de depósito do dicionário corrigido na seção de dados. Estrato B: artigo com seção de dados e sem menção. Restrita a artigos de acesso aberto com texto completo na Europe PMC (`OPEN_ACCESS:y`, `IN_EPMC:y`), porque só esses têm XML disponível.
- Sorteio: por janelas de datas dentro de cada ano, com sementes derivadas das cadeias `liinc-validacao-v2-{país}-{estrato}` e do ano. A alocação por ano acompanha o sorteio das janelas.
- Extração: a declaração de disponibilidade de dados foi extraída do XML. A extração automática funcionou em 593 dos 600 artigos. Dos sete restantes, três foram recuperados por leitura do XML (BRB025, BRB028 e BRB070) e quatro ficaram como não avaliáveis (CNA117, BRA005, BRA018 e BRB036).
- Codificação do estrato A: D, depósito próprio; R, apenas reúso de dados de terceiros; U, incerto; N, menção falsa (o repositório citado não guarda dados do estudo nem de terceiros usados nele); X, sem texto avaliável. Codificação do estrato B: presença de repositório do dicionário não captado pela consulta.
- A leitura e a codificação foram feitas com apoio de ferramenta de inteligência artificial generativa (Claude, Anthropic), sob direção do autor. A planilha `validacao_codificada_publica.csv` traz identificador, PMCID, entradas casadas e código, para conferência por terceiros. O texto das declarações não é depositado: quatro delas (BRA029, BRA048, BRA060 e BRA114) reproduzem credenciais de acesso de revisores que os próprios artigos publicaram, e o texto pode ser recuperado pelo PMCID.
- Revocação: R = N_A·p / (N_A·p + N_B·f), em que N_A é o número de artigos com menção na população (China 73.859; Brasil 6.672), N_B o número de artigos com seção de dados e sem menção (China 395.183; Brasil 34.174), p a proporção de menções verdadeiras no estrato A e f a fração do estrato B com repositório do dicionário não captado. O intervalo aplica a R os limites de Wilson de 95% de f.

Resultados:

| | China | Brasil |
|---|---|---|
| Estrato A, avaliáveis | 149 | 148 |
| Depósito próprio | 130 (87,2%; IC 95% 80,9 a 91,7) | 136 (91,9%; 86,4 a 95,3) |
| Reúso | 15 (10,1%) | 5 (3,4%) |
| Incerto | 4 | 5 |
| Menção falsa | 0 | 2 |
| Com repositório doméstico | 30, dos quais 28 depósitos próprios | 4, todos depósitos próprios |
| Estrato B, repositório do dicionário não captado | 9 de 150 (6,0%; 3,2 a 11,0) | 4 de 149 (2,7%; 1,0 a 6,7) |
| Estrato B, repositório doméstico não captado | 0 | 0 |
| Revocação estimada na população | 76% (63 a 85) | 88% (74 a 95) |

As formas não captadas foram a sigla GEO e números GSE (8 casos, um deles em tabela de especificações fora da seção indexada), Zenodo por DOI ou endereço (2), Figshare por endereço (1), ClinVar por endereço do NCBI (1) e PhysioNet por DOI (1). A afiliação chinesa foi confirmada no XML dos 300 artigos da China.

## 7. Sensibilidade com dicionário ampliado

Motivada pela validação, uma versão ampliada do dicionário (`dicionario_repositorios_v1_2_sensibilidade.json`, SHA-256 18ef80f745f7c74f0b62e8d2f67aaea6b86a393fd39188469d760c5631b49e3d) acrescenta: para o GEO, as frases "GEO database", "GEO repository", "GEO under" e "GEO accession" e os prefixos GSE1 a GSE9; para o SRA, "SRA database", "SRA under" e "SRA accession"; os domínios zenodo.org, figshare.com e physionet.org; e, do lado chinês, cncb.ac.cn, CNCB, NGDC, OMIX0, sciencedb, IPX0, CNGB e CNSA. Foram 209 consultas na seção de dados (`coleta_sensibilidade_dicionario_ampliado.csv`), nenhuma sem resposta.

| Medida | Dicionário corrigido | Dicionário ampliado |
|---|---|---|
| Artigos com menção, 16 países | 377.043 | 406.944 (+7,9%) |
| China, artigos com menção | 73.859 | 82.258 (+11,4%) |
| China, artigos com repositório doméstico | 14.100 | 14.311 |
| China, proporção doméstica em 2026 | 26,3% | 24,7% |
| Brasil, proporção doméstica máxima | 1,5% | 1,5% |
| H2, diferenças em diferenças (pontos percentuais) | 13,26, 1ª de 15 | 11,95, 1ª de 15 |
| H2, diferenças em diferenças (logit) | 1,62, 2ª de 15 | 1,55, 2ª de 15 |

A análise principal do artigo continua a usar o dicionário registrado com a correção da seção 2. O dicionário ampliado é relatado como sensibilidade.

## 8. Análises acrescentadas na revisão final

- H5, Brasil, por tipo de rede (71 menções domésticas na seção de dados): rede nacional, 45 (63,4%; IC 95% 51,8 a 73,6); rede de distribuição de conteúdo estrangeira, 24 (33,8%; 23,9 a 45,4), das quais 23 do SciELO Data e 1 do repositório da Unifesp; hospedagem em rede estrangeira, 2 (2,8%; 0,8 a 9,7), UFSCar e attodata. Sem o SciELO Data, 3 de 48. Nos casos de rede de distribuição, o local de armazenamento não é observado.
- Dependência entre as dimensões de S, 16 países, 2018 a 2026: correlação de Pearson J e I 0,994, J e P 0,991, I e P 0,972; de Spearman 0,897, 0,997 e 0,888. P não pode superar J, por construção. Com S calculado por qualquer par de dimensões, a classificação é a mesma: 15 países em abertura colonizada e 1 em soberania cooperativa.
- Custódia em quatro tipos, ponderada por menção, seção de dados, 2018 a 2026 (`custodia_quatro_tipos_2018_2026.csv`): nacional; estrangeira pública ou acadêmica (jurisdição de outro país, mantenedor não comercial); estrangeira comercial; internacional (código INT). Brasil: 0,8%, 65,4%, 12,6% e 21,2%. China: 18,2%, 58,2%, 8,1% e 15,4%. Parcela sob jurisdição dos Estados Unidos nos outros 15 países: de 47,9% (Reino Unido) a 65,4% (México).
- H2: com 15 unidades, o menor valor de p da permutação é 1/15 (0,067). O artigo trata o resultado como evidência descritiva consistente, com identificação causal limitada.

## 9. Arquivos e somas de verificação (SHA-256)

```
c3b980eb17ac11de2221926ab902b0f3635369b6a131514c2afc21561b9eb2ac  coleta_contagens.csv
d2bf5e3966d4bee3306810a24f6feb57cf7e62b34e8587e816297b47cda676be  coleta_complementar_contagens.csv
aad5e1e40a2c2c0120c3b887dfd07d6b4e2a4a43df1c93e46d21e5a21d9fec37  coleta_sensibilidade_dicionario_ampliado.csv
0c2ab84f6553c21b7c0220c1900dead82d7bf3b75ebafb012d5990bd2beacb75  contagens_por_entrada_corrigidas.csv
2785448db63d5e7576b1c376dbcafbea3a3f3d1824db90327526526bb187ed53  painel_pais_ano.csv
0cb900398a07fe3e83315e12ff0de2891cccf73ae1e94f2ddba8ec3a8809adce  painel_pais_ano_corrigido.csv
542532afab68d840606815c201eb9e7b84e3ab12673df4cff3a016a0e9415669  painel_pais_ano_dicionario_ampliado.csv
921ff18dbe6e2729004674d1ee15ee769f325cc273aaaec275be6a41819f8290  controle_sintetico_serie.csv
9a5e35494fbc4a31d292c400f2a4ab6bfabbf2bf74aa4e58c29b06c9ddeb15e6  h2_resumo.json
b97512969aa1106d813dd2f886e154ed51d77358f4bf6edda9aacf9a3a2802a1  indices_pais_periodo.csv
b2d85c26fefdaa5f28a7b1328b2f8d5d566969d6101319eb361dfb877c639612  atributos_entradas_re3data.csv
60cba9a60c5f8e1defebb023e3da0237882f58a30270d472a6836912ff21c8c9  infra_entradas_hosts_resumo.csv
314769649fe0e04dbcc1b564ae484f4a228961b82c43d5cffe653bb0330cb06b  dicionario_repositorios_v1.json
18ef80f745f7c74f0b62e8d2f67aaea6b86a393fd39188469d760c5631b49e3d  dicionario_repositorios_v1_2_sensibilidade.json
6a8cd3d0deff2f82731219b5ca60aea4e51a1bb2f9a961ecc487ad41ed38b4c5  dicionario_nivel2_dominios.csv
3e105311d31bfebd3c66adf61c38d7310d037bc3f8a6816faf43c33d6918d271  dicionario_candidatos_2024.csv
20c21f01ebb07dc7e2c1ddb53f0853e3f55a91bcfac3a5cb5ed2ab530c9fa0ca  re3data_registros.csv
f1d3b3d345dd2be8fd48980dd97165249b4caf3d266f53fa01dbff2691ccdb4c  re3data_triagem_2024.csv
d042fefdf690ad15430b6b1a40b2069e9d25e8c267279e72633949b678d9f537  validacao_codificada_publica.csv
aa5e0f0a2aadfd368ccfefea5fd08de950cb1228d941efae478bf59aa42c132a  custodia_quatro_tipos_2018_2026.csv
49f74119d0283cc950c43b74d403dec35af6ed06d6c757cdfbd486d2fdafeba4  dados_figuras.json
```
