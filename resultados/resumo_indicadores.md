# Resumo dos indicadores morfométricos

Resultados das 10 bacias do Grupo 2, calculados com o MDT reamostrado a 5 m (EPSG:3763) e uma rede de drenagem com limiar de 10 000 células (0,25 km²). Os valores completos de cada bacia estão em `<Bacia>_indicadores.csv` e na tabela conjunta `indicadores_todas.csv`.

## Tabela comparativa

| Bacia | A (km²) | Lc (km) | Ordem | Rb | Re | Rc | Ff | Dd (km/km²) | Declive (%) | H (m) | Rh | Sc (%) | Sinuos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Monforte | 139.8 | 18.34 | 4 | 2.86 | 0.9 | 0.42 | 0.64 | 1.44 | 7.4 | 174.4 | 0.0118 | 0.63 | 1.39 |
| Amieira | 1476.2 | 62.3 | 5 | 2.39 | 0.79 | 0.33 | 0.5 | 1.54 | 8.2 | 420 | 0.0077 | 0.29 | 1.18 |
| Nelas | 1124.4 | 115.7 | 4 | 4.43 | 0.7 | 0.31 | 0.39 | 1.35 | 20.7 | 1426 | 0.0265 | 1.01 | 5.24 |
| Cidadelhe | 1741.7 | 129.3 | 5 | 4.21 | 0.63 | 0.25 | 0.31 | 1.37 | 12.7 | 1019.7 | 0.0135 | 0.68 | 1.76 |
| Albernoa | 170.2 | 35.6 | 4 | 2.07 | 0.62 | 0.35 | 0.3 | 1.49 | 5.3 | 145.0 | 0.0061 | 0.33 | 1.54 |
| Monte_dos_fortes | 283.8 | 75.9 | 4 | 1.78 | 0.58 | 0.25 | 0.26 | 1.68 | 39.8 | 481.5 | 0.0147 | 0.54 | 2.35 |
| Vascao | 408.1 | 101.2 | 4 | 2.04 | 0.44 | 0.13 | 0.15 | 1.68 | 24.7 | 553.6 | 0.0106 | 0.46 | 2.44 |
| Ponte_Pomar | 121.0 | 31.4 | 3 | 2.09 | 0.53 | 0.29 | 0.22 | 1.59 | 12.4 | 292.4 | 0.0124 | 0.75 | 1.64 |
| Ponte_Agueda | 409.3 | 57.1 | 4 | 2.15 | 0.72 | 0.37 | 0.41 | 1.52 | 29.3 | 1066.2 | 0.0337 | 1.59 | 2.06 |
| Torrao_Alentejo | 468.6 | 69.1 | 4 | 2.92 | 0.52 | 0.19 | 0.21 | 1.6 | 5.2 | 340.5 | 0.0072 | 0.39 | 1.55 |

Legenda: A área, Lc comprimento do canal principal, Ordem máxima de Strahler, Rb razão de bifurcação, Re razão de elongação, Rc razão de circularidade, Ff fator de forma, Dd densidade de drenagem, H desnível (Hmax − Hmin), Rh razão de relevo, Sc declive do canal principal. As fórmulas estão em `docs/indicadores.md`.

## Validação

**Área da bacia.** Compara-se a área obtida a partir do MDT com a área de referência da tabela do projeto.

| Bacia | Área calculada (km²) | Área de referência (km²) | Diferença (%) |
|---|---|---|---|
| Monforte | 139.8 | 141.46 | -1.2 |
| Amieira | 1476.2 | 1477.15 | -0.1 |
| Nelas | 1124.4 | 1125.54 | -0.1 |
| Cidadelhe | 1741.66 | 1743.1 | -0.1 |
| Albernoa | 170.2 | 169.84 | +0.2 |
| Monte_dos_fortes | 283.81 | 284.29 | -0.2 |
| Vascao | 408.09 | 409.89 | -0.4 |
| Ponte_Pomar | 120.96 | 134.86 | -10.3 |
| Ponte_Agueda | 409.31 | 404.28 | +1.2 |
| Torrao_Alentejo | 468.61 | 468.35 | +0.1 |

Nove bacias ficam a menos de 1,3 % da área de referência. A **Ponte Pomar** fica 10,3 % abaixo: o polígono oficial que se usou para recortar o MDT tem 134,87 km², mas a bacia derivada do MDT com a saída ajustada tem 120,96 km². Manteve-se o método igual ao das restantes bacias, e a diferença está registada aqui.

**Aritmética.** Re, Rc, Ff, Dd, Fs, Rh, Rn, HI, Cc, Lo, If e Rb foram recalculados à mão para cada bacia a partir dos valores de base (A, P, Lb, Ltotal, N, H, Nu), com resultado igual ao do script. O número de troços N é igual à soma dos troços por ordem em todas as bacias.

**Perímetro.** O perímetro usado é o do polígono simplificado, entre 0,76 e 0,79 do perímetro em escada do raster.

## Leitura por bacia

- **Monforte:** a mais compacta (Re 0,90, Rc 0,42), de relevo suave (declive 7,4 %) e canal sinuoso (1,39). Resposta intermédia a lenta.
- **Amieira:** grande (1476 km²), alongada e plana (declive 8,2 %, HI 0,22). Resposta lenta.
- **Nelas:** alongada mas íngreme (declive 20,7 %, desnível 1426 m, Rh 0,027). Caso misto. A sinuosidade de 5,24 reflete o curso em U do Mondego (Lc muito superior à distância em linha reta).
- **Cidadelhe:** a maior (1742 km²), alongada (Rc 0,25) e de relevo moderado (declive 12,7 %, desnível 1020 m).
- **Albernoa:** pequena e muito plana (desnível 145 m, Rh 0,006, Sc 0,33 %). Escoamento lento apesar da área reduzida.
- **Monte dos Fortes:** alongada e densa (Dd 1,68), com declive médio de 39,8 %, o mais alto das dez. O MDT foi verificado (56,99 a 548,84 m, sem valores inválidos).
- **Vascão:** a mais alongada e menos compacta (Rc 0,13, Cc 2,73), mas íngreme (declive 24,7 %, desnível 554 m). Caso misto.
- **Ponte Pomar:** a mais pequena (121 km²), de forma e relevo intermédios (Rc 0,29, declive 12,4 %, desnível 292 m). Ordem máxima 3.
- **Ponte Águeda:** compacta (Re 0,72, Rc 0,37, Ff 0,41) e com a maior razão de relevo das dez (Rh 0,034, desnível 1066 m, declive médio 29,3 %). A combinação de forma compacta e relevo íngreme sugere uma das respostas mais rápidas do conjunto.
- **Torrão Alentejo:** alongada e pouco compacta (Rc 0,19, Cc 2,28) e muito plana (declive 5,2 %, o mais baixo das dez, e Sc 0,39 %). Resposta lenta.

Esta leitura é morfométrica e preliminar. A relação com o tempo de resposta observado depende da fase seguinte do projeto.

## Próximo passo

Cruzar os indicadores com o tempo de resposta observado (diferença entre os centros de gravidade dos hietogramas e dos hidrogramas) e aplicar regressão múltipla, análise fatorial ou análise de componentes principais para construir o indicador composto. A tabela `indicadores_todas.csv` está pronta para essa análise (uma bacia por linha).
