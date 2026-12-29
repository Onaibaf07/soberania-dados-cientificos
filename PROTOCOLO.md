# Onde moram os dados científicos? Jurisdição, nuvem e soberania no Brasil e na China, 2010 a 2026

**Protocolo de pesquisa, versão 1.0, congelada em 29/12/2026 antes da coleta principal**

Autor: Fabiano Couto Corrêa da Silva, Centro de Ciências Jurídicas e Econômicas (CCJE), Ufes. ORCID 0000-0001-5014-8853.
Destino: Liinc em Revista, dossiê "Novos regimes de informação: perspectivas e desafios no desenvolvimento científico e tecnológico em favor da soberania digital no Brasil e na China" (submissão até 28/02/2027).
Financiamento: CNPq, Bolsa de Produtividade em Pesquisa (PQ), processo nº 305515/2024-1.
Congelado em 29/12/2026, 14:50 UTC.

## 1. Pergunta e marco

O livro *Quem controla seus dados?* (Silva, 2025) afirma que os servidores dos principais repositórios científicos se concentram nos países desenvolvidos (p. 263) e inclui, na agenda de pesquisa, investigar "a localização e o controle das infraestruturas de dados" (p. 261). A seção 8.4 propõe uma tipologia: soberania fechada, abertura colonizada e soberania cooperativa. Este estudo mede o que o livro afirma e classifica Brasil e China nessa tipologia.

Perguntas:

1. Em que jurisdição, em que rede e sob qual tipo de mantenedor ficam os dados científicos que sustentam artigos de autores afiliados a instituições brasileiras e chinesas?
2. As Medidas de Gestão de Dados Científicos da China (Conselho de Estado, 17/03/2018) e a designação de 20 centros nacionais de dados científicos (05/06/2019) deslocaram o depósito chinês para infraestrutura doméstica?
3. Esse deslocamento veio com mais ou com menos abertura?

## 2. Marco analítico

Quatro dimensões, cada uma com conceito de origem, indicador e valor observado (Quadro 1 do artigo):

| Dimensão | Conceito de origem (Silva, 2025) | Indicador | Valor observado |
|---|---|---|---|
| Jurisdição (J) | Soberania de dados e marcos regulatórios, seção 7.1 | País da instituição responsável pelo repositório (re3data) | Proporção de depósitos em repositório sob jurisdição doméstica |
| Infraestrutura (I) | Localização e controle das infraestruturas, seção 8.5 | País e operador da rede que hospeda o repositório (DNS, ASN) | Proporção de depósitos hospedados em rede doméstica |
| Controle institucional (P) | Dependência de plataformas, seção 2.4 | Tipo de mantenedor (re3data) | Proporção de depósitos em repositório público nacional |
| Abertura (A) | Paradoxo da abertura, seção 3.4 | Tipo de acesso e licença do repositório (re3data, DataCite) | Proporção de depósitos com acesso e licença abertos |

Soberania S = média simples de J, I e P. A classificação é feita no plano soberania e abertura (S no eixo horizontal, A no vertical), com limiar 0,5 em cada eixo:

- abertura colonizada: S < 0,5 e A ≥ 0,5;
- soberania fechada: S ≥ 0,5 e A < 0,5;
- soberania cooperativa: S ≥ 0,5 e A ≥ 0,5;
- S < 0,5 e A < 0,5: combinação não prevista no livro, relatada como tal se ocorrer.

Sensibilidade pré-definida: limiares 0,4 e 0,6; pesos alternativos (só J; J e I).

Figuras previstas: (1) o plano soberania e abertura, com a posição de cada país antes e depois de 2018 ligada por uma seta; (2) o estudo de evento da proporção doméstica, China frente ao grupo de comparação. O marco fica em quadro, sem figura conceitual à parte.

## 3. Fontes e unidade de análise

**Fluxo A (principal e confirmatório): Europe PMC.** Unidade: artigo com texto completo, 2010 a 2026, por país de afiliação. Mede-se a menção a repositórios de dados (a) na seção de disponibilidade de dados e (b) em qualquer seção. A afiliação do artigo é confiável; a do conjunto de dados, não (ver seção 4).

**Dicionário de repositórios.** Construído a partir da re3data (3.553 repositórios; 88 com instituição na China e 28 no Brasil), acrescido dos 20 centros nacionais chineses, do GSA/NGDC, do CNGBdb, do iProX, do ScienceDB, do SciELO Data e dos repositórios institucionais brasileiros. Cada entrada tem nome, domínio e padrões de número de acesso (por exemplo, PRJCA e CRA para o GSA). Regra de inclusão: os 100 repositórios mais mencionados em 2024 no conjunto de todos os países, mais todos os repositórios chineses e brasileiros da re3data com domínio próprio. O dicionário é congelado antes da coleta principal.

**Países.** Focais: Brasil e China. Comparação (14): Índia, África do Sul, México, Argentina, Coreia do Sul, Japão, Alemanha, Reino Unido, França, Itália, Espanha, Estados Unidos, Canadá e Austrália.

**Fluxo B (descritivo): OpenAlex e DataCite.** Conjuntos de dados com DOI por país de autoria, ano e repositório, em contagens agregadas.

**Camadas J, P e A:** re3data (país e tipo da instituição, tipo de acesso, licença). **Camada I:** resolução de DNS do domínio de cada repositório e consulta do sistema autônomo (ASN) do endereço obtido, com data de coleta registrada. Regras fixadas: (a) a resolução é repetida a partir de três pontos de vista (sub-redes de cliente dos Estados Unidos, do Brasil e da China), e o valor principal é o do país do autor; (b) redes de distribuição de conteúdo (Cloudflare, CDN77, Zenlayer, Akamai, Fastly e similares) são codificadas à parte, como intermediação por rede de terceiros, porque o endereço visível é o da borda e não o do armazenamento; (c) o país da rede é o do registro do operador do sistema autônomo.

## 4. Piloto (29/12/2026) e o que ele mudou

O piloto consultou apenas volumes e um único ano de nível (2024 na Europe PMC, 2025 na OpenAlex). Nenhuma série anterior a 2018 de desfecho foi vista, nem desfecho algum dos países de comparação.

| Medida do piloto | China | Brasil |
|---|---|---|
| Conjuntos de dados com país de autoria na OpenAlex (todos os anos) | 125.821 | 34.753 |
| Artigos com texto completo na Europe PMC, 2024 | 196.985 | 18.569 |
| Artigos com seção de disponibilidade de dados, 2024 | 68.388 | 4.513 |
| Idem, 2016 | 7.177 | 1.562 |
| Idem, 2013 | 150 | 28 |
| Menção a GSA/NGDC, qualquer seção, 2024 | 2.772 | 9 |
| Menção a SRA, ENA, GEO ou GenBank, qualquer seção, 2024 | 18.780 | 1.102 |
| Menção a ScienceDB, 2024 | 294 | 4 |
| Menção a Zenodo, 2024 | 2.346 | 380 |
| Menção a SciELO Data, 2024 | 3 | 7 |
| Menção a iProX, 2024 | 557 | 0 |
| Artigos com financiamento da NSFC no campo de agência, 2024 | 47.303 | não se aplica |

Consequências para o desenho:

1. **O censo por DOI não serve como fluxo principal.** A OpenAlex tem 13.781.912 registros do tipo conjunto de dados, mas só 125.821 com autoria chinesa e 34.753 com autoria brasileira, e em 2025 as fontes mais frequentes são catálogos taxonômicos (Catalogue of Life, GBIF, Sistema SALVE do ICMBio). O país de autoria depende de metadados de afiliação que a maioria dos repositórios não envia. O fluxo por DOI fica como descrição complementar.
2. **A seção de disponibilidade de dados só tem volume a partir de 2016.** Por isso há dois desfechos: seção de dados (2016 a 2026, mais limpo) e qualquer seção (2010 a 2026, pré-período mais longo, com mistura entre depósito e reúso).
3. **Números de acesso chineses são recuperáveis por curinga** (PRJCA* ou CRA0*: 1.849 artigos chineses em 2024), o que não ocorre pelo campo de número de acesso da Europe PMC.
4. **A camada de infraestrutura funciona, mas exige tratar as redes de distribuição.** No teste com 14 repositórios, Zenodo resolve para a rede do CERN; Figshare e Dryad, para a Amazon; o NCBI, para a nuvem do Google; ScienceDB, para rede do grupo Alibaba; GSA/NGDC e o centro de dados do Planalto Tibetano, para a rede da Academia Chinesa de Ciências; Redape e REDU, para as redes da Embrapa e da Unicamp. SciELO Data, Mendeley Data e CNGBdb aparecem atrás de redes de distribuição (CDN77, Cloudflare e Zenlayer). Daí a regra (b) da seção 3.

Declaração do que o autor e o assistente já viram: os níveis de 2024 e 2025 da tabela acima, a série de volume (não de hospedagem) de conjuntos de dados chineses e brasileiros por ano na OpenAlex e a rede de hospedagem dos 14 repositórios do teste, o que antecipa parte da resposta descritiva de H5.

## 5. Hipóteses confirmatórias

**H1 (dependência brasileira).** Em todo ano de 2016 a 2026 com ao menos 100 menções de depósito, menos da metade das menções em artigos de afiliação brasileira aponta para repositórios sob jurisdição brasileira. Teste: proporção anual com intervalo de Wilson de 95%; H1 é sustentada se o limite superior ficar abaixo de 0,5 em todos os anos.

**H2 (deslocamento chinês).** A proporção de menções a repositórios sob jurisdição chinesa, em artigos de afiliação chinesa, cresce depois de 2018 mais do que no grupo de comparação. Estimativa: diferenças em diferenças em painel país-ano (logit da proporção), com estudo de evento e 2017 como ano de referência. Inferência por permutação: o efeito chinês é comparado à distribuição dos efeitos placebo atribuídos a cada país de comparação, e por controle sintético com os 14 países como doadores.

**H3 (gradiente de financiamento).** Dentro da China, o crescimento pós-2018 é maior em artigos com financiamento público nacional declarado (NSFC e programas nacionais) do que nos demais. Estimativa: tripla diferença.

**H4 (abertura).** Bilateral. Compara-se a proporção de menções chinesas a repositórios domésticos com acesso e licença abertos com a mesma proporção nos repositórios estrangeiros usados por autores chineses. Diferença inferior a 10 pontos percentuais em módulo é tratada como equivalência.

**H5 (soberania jurídica sem soberania de infraestrutura).** Entre os depósitos em repositórios sob jurisdição doméstica, uma parcela maior que zero está hospedada em rede de operador estrangeiro. Descritiva, com intervalo de 95%, para Brasil e China.

## 6. Análises de robustez pré-definidas

- Par genômico isolado (GSA/NGDC e CNGBdb frente a SRA, ENA, GEO e GenBank), em que os dois desfechos existem desde 2010.
- Par proteômico (iProX frente a PRIDE) como replicação em outro domínio.
- Artigos só com afiliações do país frente a artigos com coautoria internacional.
- Exclusão de um país de comparação por vez.
- Placebo temporal: tratamento fictício em 2015.
- Validação manual de 300 artigos por país focal, sorteados com semente fixa, para medir precisão e revocação das consultas de afiliação e de menção; a consulta de afiliação chinesa exclui Taiwan.
- Ponderação alternativa: cada artigo conta uma vez por repositório mencionado; alternativa com peso fracionado por artigo.

## 7. Limitações declaradas de antemão

- A Europe PMC cobre melhor ciências da vida e periódicos em inglês de acesso aberto. Periódicos chineses em chinês e parte dos periódicos SciELO em português ficam fora, de modo que a proporção doméstica é um limite inferior para os dois países.
- A camada de infraestrutura mede a hospedagem atual, não a histórica.
- Menção não é depósito: a seção de dados reduz esse ruído, mas não o elimina. A validação manual quantifica o erro.
- Há um único país tratado. A inferência se apoia em permutação e controle sintético, não em erros-padrão convencionais.

## 8. Volume e execução

Etapas, nesta ordem: (0) download dos registros da re3data, que é preparatório e não envolve desfecho; (1) triagem do dicionário pelas menções de 2024 no conjunto de todos os países, seguida do congelamento do dicionário, com registro do arquivo em adendo; (2) coleta por país, ano e repositório; (3) camada de infraestrutura; (4) validação manual; (5) análises.

Estimativa da coleta principal: cerca de 150 entradas do dicionário, 16 países, 11 anos na seção de dados e 17 anos em qualquer seção, o que dá em torno de 67 mil consultas de contagem à Europe PMC, de 4 a 9 horas. Código em Python, com todas as respostas brutas guardadas. Dados e código serão depositados no Zenodo (CC BY 4.0) e citados na seção de disponibilidade de dados do artigo.

## 9. Ética, desvios e uso de IA

O estudo usa apenas dados públicos agregados, sem participantes humanos. Qualquer desvio deste protocolo será datado e justificado em adendo. A coleta, a análise e a redação contam com apoio de assistente de inteligência artificial (Claude, Anthropic), sob direção e responsabilidade do autor.

## Referências

SILVA, Fabiano Couto Corrêa da. **Quem controla seus dados?**: ciência aberta, colonialismo de dados e soberania na era da inteligência artificial e do big data. São Paulo: Pimenta Cultural, 2025. DOI 10.31560/pimentacultural/978-85-7221-474-2.

CHINA. Conselho de Estado. Gabinete Geral. **Medidas de gestão de dados científicos** (Guobanfa [2018] n. 17). Pequim, 17 mar. 2018.

CHINA. Ministério da Ciência e Tecnologia; Ministério das Finanças. **Aviso sobre a lista de otimização e ajuste das plataformas nacionais de compartilhamento de recursos científicos e tecnológicos** (Guokefaji [2019] n. 194). Pequim, 5 jun. 2019.
