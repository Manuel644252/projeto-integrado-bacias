# Metodologia

Sistema de referência: ETRS89 / Portugal TM06 (EPSG:3763). Modelo digital de terreno (MDT) da DGT com 2 m de resolução, reamostrado para 5 m. Software: QGIS 3.44, GRASS 8.5, SAGA Next Gen, GDAL 3.13, Python 3.12.

## Passos (1 a 9 do enunciado)

| Passo | Operação | Ferramenta |
|---|---|---|
| 1 | Definição do CRS (EPSG:3763) | QGIS |
| 2 | Mosaico e recorte do MDT com buffer de 1000 m em torno do polígono da bacia | QGIS, GDAL |
| 3 | Reamostragem de 2 m para 5 m (bilinear) | GDAL Warp |
| 4 | Preenchimento de depressões (Wang & Liu, declive mínimo 0,1°) | SAGA Fill Sinks |
| 5 | Direção de escoamento D8 | GRASS `r.watershed` (D8, acumulação positiva) |
| 6 | Acumulação de fluxo e rede de drenagem (limiar de 10 000 células = 0,25 km²) | `r.watershed`, `r.stream.extract` |
| 7 | Ordem de Strahler | calculada sobre a rede extraída (`scripts/indicadores.py`); o raster do SAGA é guardado como informação |
| 8 | Canal principal | `scripts/canal_principal.py` |
| 9 | Indicadores geomorfológicos | `scripts/indicadores.py` |

## Saída da bacia (exutório)

A coordenada do exutório vem da tabela do projeto. Como esta coordenada nem sempre cai sobre a linha de água do MDT, o script desloca-a para a célula de maior acumulação de fluxo dentro de um raio de ajuste (150 m na maioria das bacias, 500 m na Ponte Águeda e no Torrão Alentejo). A bacia é depois delimitada com `r.water.outlet` a partir da direção de escoamento e da saída ajustada. As coordenadas originais e as ajustadas estão em `data/exutorios.csv`.

## Canal principal

Parte da saída ajustada e sobe a montante, em cada célula escolhendo, entre as vizinhas que drenam para ela, a de maior área contribuinte, até à cabeceira (acumulação inferior ao limiar da rede). O resultado é uma linha (centros das células) com comprimento, desnível e declive.

## Opções adotadas no cálculo

- **Comprimento da bacia (Lb):** distância máxima da saída a qualquer célula da bacia.
- **Número de troços e ordem (Nu):** a ordem de Strahler é calculada sobre o grafo de troços da rede extraída, e Nu conta os troços entre confluências de cada ordem. Ver `docs/ordens_strahler.md`.
- **Perímetro (P):** polígono da bacia simplificado (tolerância de 2 células, 10 m), por o perímetro do raster em escada sobrestimar o valor.
- **Sinuosidade:** comprimento do canal principal a dividir pela distância em linha reta entre a saída e a cabeceira.
- **Razão de bifurcação (Rb):** média das razões Nu/Nu+1.
- **Limiar da rede:** 10 000 células (0,25 km²), igual para todas as bacias para garantir comparabilidade.

## Controlo de qualidade

- A área da bacia derivada do MDT é comparada com a área de referência do projeto (`resultados/resumo_validacao.csv`).
- O número de troços N é igual à soma dos troços por ordem.
- Os indicadores foram recalculados à mão a partir dos valores de base.
- Nas bacias em que a resolução do MDT ou o ajuste da saída davam área incoerente, o passo foi repetido até a área coincidir com a referência.
