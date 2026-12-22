# Resumo dos indicadores morfométricos

Bacias concluídas (passos 1 a 9): 7 de 10. Pendentes: Ponte Pomar, Ponte Águeda e Torrão Alentejo.
MDT a 5 m, EPSG:3763, rede com limiar de 10 000 células (0,25 km²). Valores completos em `indicadores_resumo.csv` e nos `<Bacia>_indicadores.csv`.

## Tabela comparativa

| Bacia | A (km²) | Lc (km) | Ordem | Rb | Re | Rc | Ff | Dd | Declive (%) | H (m) | Sc (%) | Sinuos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Monforte | 139.8 | 18.34 | 4 | 2.86 | 0.9 | 0.42 | 0.64 | 1.44 | 7.4 | 174.4 | 0.63 | 1.39 |
| Amieira | 1476.2 | 62.3 | 5 | 2.39 | 0.79 | 0.33 | 0.5 | 1.54 | 8.2 | 420 | 0.29 | 1.18 |
| Nelas | 1124.4 | 115.7 | 4 | 4.43 | 0.7 | 0.31 | 0.39 | 1.35 | 20.7 | 1426 | 1.01 | 5.24 |
| Cidadelhe | 1741.7 | 129.3 | 5 | 4.21 | 0.63 | 0.25 | 0.31 | 1.37 | 12.7 | 1019.7 | 0.68 | 1.76 |
| Albernoa | 170.2 | 35.6 | 4 | 2.07 | 0.62 | 0.35 | 0.3 | 1.49 | 5.3 | 145.0 | 0.33 | 1.54 |
| Monte_dos_fortes | 283.8 | 75.9 | 4 | 1.78 | 0.58 | 0.25 | 0.26 | 1.68 | 39.8 | 481.5 | 0.54 | 2.35 |
| Vascao | 408.1 | 101.2 | 4 | 2.04 | 0.44 | 0.13 | 0.15 | 1.68 | 24.7 | 553.6 | 0.46 | 2.44 |

## Validação
- A área calculada fica a menos de 0,5 % da área da tabela do enunciado em todas as bacias.
- Fórmulas verificadas à mão (Re, Rc, Ff, Dd, Fs, Rh, Rn, HI, Cc, Lo, If, Rb).
- N (nº de troços) = soma dos troços por ordem.
- O perímetro usado é o do polígono simplificado, cerca de 0,76 a 0,79 do perímetro em escada.

## Leitura por bacia

- **Monforte:** compacta (Re 0,90) mas de relevo suave e canal sinuoso; resposta intermédia a lenta.
- **Amieira:** grande, alongada e plana (declive 8,2 %, HI 0,22); resposta lenta.
- **Nelas:** alongada mas íngreme (declive 20,7 %, desnível 1426 m); caso misto. Sinuosidade 5,24 devida ao curso em U do Mondego.
- **Cidadelhe:** alongada (Rc 0,25), relevo moderado; Rb 4,21 inflacionado pela razão N4/N5 = 10,9.
- **Albernoa:** pequena e muito plana (desnível 145 m, Sc 0,33 %); escoamento lento apesar da área.
- **Monte dos Fortes:** alongada, densa (Dd 1,68) e com declive médio de 39,8 %; MDT verificado (56,99 a 548,84 m), valor considerado real.
- **Vascão:** a mais alongada e menos compacta (Rc 0,13, Cc 2,73), mas íngreme (declive 24,7 %, desnível 554 m); caso misto.

## Pontos em aberto (a confirmar com os professores)
- Lb: distância máxima da saída a qualquer célula vs comprimento do canal.
- Nu: troços entre confluências vs rios completos (afeta o Rb nas ordens altas).
- Perímetro: polígono simplificado vs perímetro em escada.
- Strahler calculado sobre a rede extraída (o raster do SAGA ordena todas as células).
- Sinuosidade: Lc / distância em linha reta saída-cabeceira.
- Limiar: 10 000 células (enunciado) vs 5 000 (exemplo do professor).

## Próximo passo
Cruzar estes indicadores com o tempo de resposta observado (centros de gravidade de hietogramas e hidrogramas) e aplicar regressão múltipla, análise fatorial ou PCA.