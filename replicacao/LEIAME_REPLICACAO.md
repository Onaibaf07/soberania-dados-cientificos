# Pacote de replicação, versão 1.2

Estudo registrado: Onde moram os dados científicos? Jurisdição, nuvem e soberania no Brasil e na China, 2010 a 2026.
Protocolo v1.0: DOI 10.5281/zenodo.25758680. Adendo 1 (v1.1): DOI 10.5281/zenodo.25760506. Este pacote acompanha o Adendo 2.

## Conteúdo

- `codigo_analise.py`: código executado na coleta e na análise, na ordem de execução. As consultas à Europe PMC são reconstruídas a partir do dicionário; cada contagem traz o SHA-1 da consulta que a gerou.
- `dicionario_repositorios_v1.json`: dicionário registrado (61 entradas). A correção da entrada `us_massive` (apenas o domínio `massive.ucsd.edu`) é aplicada no código, como descreve o Adendo 2.
- `dicionario_repositorios_v1_2_sensibilidade.json`: dicionário ampliado, usado só na análise de sensibilidade.
- `dicionario_candidatos_2024.csv`, `re3data_triagem_2024.csv`, `re3data_registros.csv`: triagem que embasou a curadoria e os 3.553 registros da re3data.
- `dicionario_nivel2_dominios.csv`: 442 domínios do segundo nível, para robustez.
- `coleta_contagens.csv`: coleta principal, 30.130 consultas (país, ano, escopo, medida, estrato, contagem, SHA-1 da consulta).
- `coleta_complementar_contagens.csv`: 3.230 consultas complementares (correção, pares de repositórios, repositórios brasileiros, segundo nível).
- `coleta_sensibilidade_dicionario_ampliado.csv`: 209 consultas com o dicionário ampliado.
- `painel_pais_ano.csv`, `painel_pais_ano_corrigido.csv`, `painel_pais_ano_dicionario_ampliado.csv`: painéis de país e ano (original, corrigido e de sensibilidade).
- `contagens_por_entrada_corrigidas.csv`: contagens por entrada do dicionário.
- `atributos_entradas_re3data.csv`: jurisdição, acesso, licenças e tipo de mantenedor de cada entrada.
- `infra_entradas_hosts_resumo.csv`: país do operador da rede que responde por cada domínio, de três pontos de vista.
- `indices_pais_periodo.csv`: índices J, I, P, S e A por país e período, com a classificação na tipologia.
- `custodia_quatro_tipos_2018_2026.csv`: menções por tipo de custódia.
- `controle_sintetico_serie.csv`, `h2_resumo.json`: séries e resumo de H2.
- `validacao_codificada_publica.csv`: 600 artigos da amostra de validação, com PMCID, entradas casadas e código atribuído. O texto das declarações não é distribuído e pode ser recuperado na Europe PMC pelo PMCID.
- `dados_figuras.json`, `figura1_trajetorias.png`, `figura2_plano.png`: dados e figuras do artigo.
- `SHA256SUMS.txt`: somas de verificação.

## Fontes e data

Europe PMC (API REST), re3data (API), DNS e RIPEstat para a camada de infraestrutura. Consultas feitas em 29/12/2026. As contagens da Europe PMC mudam com a indexação de novos artigos; repetir as consultas em outra data dá valores próximos, não idênticos.

## Uso de inteligência artificial

A programação da coleta e da análise e a codificação da amostra de validação tiveram apoio de ferramenta de inteligência artificial generativa (Claude, Anthropic), sob direção do autor.

## Licença

Dados e código: CC BY 4.0. Os registros da re3data são redistribuídos sob a licença de origem (CC0).
