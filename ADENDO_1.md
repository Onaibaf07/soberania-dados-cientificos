# Adendo 1 ao protocolo: fechamento do dicionário de repositórios

Estudo: Onde moram os dados científicos? Jurisdição, nuvem e soberania no Brasil e na China, 2010 a 2026.
Protocolo v1.0: DOI 10.5281/zenodo.25758680.
Data deste adendo: 29/12/2026, registrado antes de qualquer consulta por país.

## 1. O que foi feito desde o protocolo

- Etapa 0: download dos 3.553 registros da re3data, sem falhas (88 com instituição na China, 28 no Brasil).
- Etapa 1: triagem das menções de 2024 no conjunto de todos os países, na Europe PMC, para os 3.553 repositórios (28 sem resposta). Os 300 com 40 ou mais menções foram recontados apenas na seção de disponibilidade de dados.

Nenhuma consulta por país foi feita nessas etapas. A única exceção é o teste técnico da consulta agregada, com China em 2024, ano cujo nível já constava do piloto: 11.035 artigos com menção a algum repositório do núcleo na seção de dados e 2.272 com menção a repositório chinês.

## 2. Desvio em relação ao protocolo e motivo

O protocolo previa incluir "os 100 repositórios mais mencionados em 2024". A triagem mostrou que a regra mecânica não serve:

- nomes que são palavras comuns geram falsos positivos (por exemplo "ARChive", com 8.589 ocorrências, "IMPACT", "DARWIN", "Discovery", "National Data");
- domínios institucionais genéricos e resolvedores de DOI entram no topo (dx.doi.org, ucl.ac.uk, monash.edu);
- parte do topo não é depósito de dados: registros de ensaios clínicos (ClinicalTrials.gov), plataformas de protocolos (protocols.io), bases de referência e fontes secundárias (STRING, UniProt, Ensembl, Gene Ontology, estatísticas oficiais, estudos de coorte);
- o termo "BioProject" é usado tanto pelo NCBI quanto pelo NGDC chinês, o que exige separar por prefixo de número de acesso.

O dicionário foi então fechado por curadoria, com as regras abaixo. As hipóteses, os desfechos e as análises do protocolo não mudam.

## 3. Regras de curadoria

1. Entram apenas repositórios que recebem dados de terceiros (classe "depósito") e, em classe separada, plataformas de código. Bases de referência, fontes estatísticas, coortes, registros de ensaios e bancos de materiais ficam fora.
2. Cada entrada tem frases exatas (nome e domínio) e, quando existe, prefixo de número de acesso: PRJCA, CRA e HRA para o GSA chinês; PRJNA para o NCBI; PRJEB para o ENA; PRJDB para o DDBJ; CNP para o CNGBdb; OEP para o NODE.
3. Nomes que são palavras comuns não são usados como frase; nesses casos vale só o domínio.
4. A jurisdição é o país da instituição responsável. Organizações intergovernamentais e consórcios (CERN/Zenodo, EMBL-EBI, wwPDB, ProteomeXchange) recebem o código INT e não contam como domésticos para nenhum país na análise principal. Uma análise de sensibilidade atribui o EMBL-EBI ao Reino Unido e o Zenodo à Suíça.
5. Para que a comparação entre países seja simétrica, o núcleo inclui os arquivos nacionais dos 14 países de comparação (por exemplo DDBJ e jPOST no Japão, K-BDS na Coreia do Sul, IBDC na Índia, Borealis e FRDR no Canadá, Recherche Data Gouv na França).
6. GigaDB é atribuído à China (BGI e GigaScience, Shenzhen e Hong Kong).

## 4. O dicionário

Arquivo `dicionario_repositorios_v1.json`, SHA-256 314769649fe0e04dbcc1b564ae484f4a228961b82c43d5cffe653bb0330cb06b. São 61 entradas, 228 frases e 8 prefixos de número de acesso:

| Jurisdição | Entradas |
|---|---|
| China | 13 (12 de depósito e 1 de código) |
| Brasil | 2 |
| Estados Unidos | 19 (17 de depósito e 2 de código) |
| Internacional (INT) | 8 |
| Alemanha | 3 |
| Reino Unido, Países Baixos, Japão | 2 cada |
| Coreia do Sul, Índia, África do Sul, México, Argentina, Austrália, Canadá, França, Itália, Espanha | 1 cada |

A tabela dos 300 candidatos da triagem, com as contagens que embasaram a curadoria (`dicionario_candidatos_2024.csv`), será depositada com o pacote de replicação.

## 5. Definições operacionais da coleta

- País de afiliação: campo de afiliação da Europe PMC. China exclui Taiwan; México exclui "New Mexico"; Coreia exclui "North Korea"; Reino Unido inclui "UK", "United Kingdom", Scotland, Wales e England (exceto "New England"); Estados Unidos inclui "USA", "U.S.A." e "United States". Nas consultas em qualquer seção, exige-se texto completo disponível. A contagem é inteira: um artigo com autores de dois países conta para os dois.
- Para cada país e ano, em cada escopo (seção de dados, 2016 a 2026; qualquer seção, 2010 a 2026), são contados: artigos com texto completo; artigos com seção de dados; artigos com menção a qualquer repositório de depósito do núcleo; artigos com menção a repositório doméstico; artigos com menção a repositório não doméstico; e artigos por entrada do dicionário.
- Desfecho principal (H1, H2): artigos com menção a repositório doméstico divididos pelos artigos com menção a qualquer repositório do núcleo.
- H3: as mesmas contagens, na China, separadas por financiamento público nacional declarado (NSFC ou Programa Nacional de P&D) e sem essa declaração.
- Robustez: as mesmas contagens para artigos da China e do Brasil sem coautoria dos outros 15 países.

## 6. Segundo nível, para robustez

Depois da coleta principal, será montado um conjunto amplo e mecânico: todos os repositórios da re3data dos 16 países que recebem dados de terceiros e tiveram 10 ou mais menções na triagem, com consulta só por domínio. Ele serve para verificar se o resultado do núcleo curado se mantém.
