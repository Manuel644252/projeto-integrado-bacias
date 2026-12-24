# Indicador morfométrico de resposta de bacias hidrográficas a cheias

Projeto Integrado 2026/27, Licenciatura em Engenharia Informática, ESTIG, Instituto Politécnico de Beja.
Docentes: Profª Isabel Sofia Brito e Prof. João Filipe Fragoso dos Santos.

Objetivo do projeto: construir um indicador morfométrico composto que explique o tempo de resposta (diferença entre os centros de gravidade do hietograma e do hidrograma) de bacias hidrográficas portuguesas em regime natural.

## Estado atual

Fase de extração de variáveis morfométricas **concluída para as 10 bacias do Grupo 2**: Albernoa, Amieira, Cidadelhe, Monforte, Monte dos Fortes, Nelas, Ponte Águeda, Ponte Pomar, Torrão Alentejo e Vascão. Para cada bacia foram executados os passos 1 a 9 do enunciado (MDT a 5 m, rede de drenagem, ordem de Strahler, canal principal e 16 indicadores geomorfológicos).

Resultados: [`resultados/resumo_indicadores.md`](resultados/resumo_indicadores.md) (tabela comparativa, validação e leitura por bacia) e `resultados/indicadores_todas.csv` (todos os indicadores, uma bacia por linha, pronto para análise estatística).

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `scripts/` | `canal_principal.py` (passo 8), `indicadores.py` (passo 9), `juntar_indicadores.py` (junta os CSV das bacias), `bacias_helpers.py` (atalhos opcionais para o QGIS) |
| `data/` | `exutorios.csv`: coordenadas dos exutórios (originais e ajustadas) e áreas de referência |
| `docs/` | `metodologia.md` (passos e opções de cálculo), `indicadores.md` (fórmulas), `ordens_strahler.md` (ordem de Strahler: método e comparação com o SAGA) |
| `resultados/` | indicadores por bacia (`<Bacia>_indicadores.csv`), tabelas de resumo e de validação |

Os rasters (MDT, direção e acumulação de fluxo, rede, Strahler) e as camadas vetoriais não estão no repositório por serem muito pesados (ver `.gitignore`).

## Método em resumo

1. MDT da DGT (2 m) recortado com buffer de 1000 m e reamostrado para 5 m (EPSG:3763), com preenchimento de depressões (Wang & Liu).
2. Direção de escoamento D8 e acumulação de fluxo (GRASS `r.watershed`); rede de drenagem com limiar de 10 000 células, ou seja, 0,25 km² (`r.stream.extract`).
3. Exutório ajustado à célula de maior acumulação, bacia delimitada com `r.water.outlet`.
4. Canal principal: a partir do exutório, sobe a montante pelo caminho de maior área contribuinte até à cabeceira.
5. Ordem de Strahler calculada sobre a rede extraída e 16 indicadores: Re, Rc, Ff, Dd, Fs, Rb, T, Rh, Rn, declive médio, HI, Sc, Cc, Lo, C e If.

Detalhes em [`docs/metodologia.md`](docs/metodologia.md).

## Como reproduzir (QGIS 3.44)

1. Preparar o MDT (passos 1 a 4) e correr `r.watershed`, `r.stream.extract` e o Strahler do SAGA para a bacia.
2. Na consola Python do QGIS:
   ```python
   exec(open(r"scripts/canal_principal.py").read())
   run_in_qgis(flowdir, flowacc, x, y, saida_gpkg, dem_path=mdt, min_acc=10000, snap_radius_m=150)
   ```
3. Delimitar a bacia com `r.water.outlet` na saída ajustada.
4. Calcular os indicadores:
   ```python
   exec(open(r"scripts/indicadores.py").read())
   run_in_qgis(bacia, mdt, streams, strahler, flowdir, canal_gpkg, saida_csv, nome="Bacia")
   ```
5. Juntar os resultados: `python scripts/juntar_indicadores.py`.

## Próxima fase

Relacionar os indicadores com o tempo de resposta observado em eventos reais de precipitação e cheia, e construir o indicador composto por regressão múltipla, análise fatorial ou análise de componentes principais.
