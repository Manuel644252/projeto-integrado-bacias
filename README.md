# Projeto Integrado: indicador morfometrico de resposta de bacias a cheias

ESTIG, Instituto Politecnico de Beja. Licenciatura em Engenharia Informatica, 2026/27.
Tutores: Prof. Isabel Brito e Prof. Joao Santos.

Objetivo: construir um indicador morfometrico composto que explique o tempo de resposta
(diferenca entre centros de gravidade do hietograma e do hidrograma) de bacias hidrograficas portuguesas.

## Estrutura
- `scripts/`: canal principal e indicadores morfometricos (Python, corre na consola do QGIS)
- `data/exutorios.csv`: coordenadas dos exutorios e areas de referencia
- `docs/metodologia.md`: passos, ferramentas e decisoes em aberto
- `docs/ordens_strahler.md`: porque as ordens de Strahler do script diferem das do SAGA
- `resultados/`: `resumo_indicadores.md` (tabela e leitura por bacia), `indicadores_resumo.csv`, resumo de validacao e CSVs de indicadores por bacia

Os rasters (MDT, flowacc, etc.) nao estao no repositorio por serem pesados (ver `.gitignore`).

## Como correr (QGIS 3.44, GRASS 8.5, SAGA)
1. Preparar o MDT (passos 1-4) e correr `r.watershed`, `r.stream.extract` e o Strahler do SAGA.
2. Na consola Python do QGIS: `exec(open(r"scripts/canal_principal.py").read())` e `run_in_qgis(...)`.
3. `r.water.outlet` com a saida ajustada para obter `<Bacia>_bacia.tif`.
4. `exec(open(r"scripts/indicadores.py").read())` e `run_in_qgis(...)` para gerar `<Bacia>_indicadores.csv`.

## Estado
Ver `resultados/resumo_validacao.csv`.

## Proximos passos
Dados de precipitacao e caudal, calculo do tempo de resposta, modelacao estatistica (regressao, PCA/fatorial) e validacao.
