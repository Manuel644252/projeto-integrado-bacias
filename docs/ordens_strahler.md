# Ordem de Strahler: método usado e diferença face ao raster do SAGA

## Resumo
Os indicadores (Nu, Rb, ordem máxima) usam a ordem de Strahler calculada pelo script sobre a rede de drenagem extraída (limiar de 10 000 células, 0,25 km²). O raster *Strahler Order* do SAGA é guardado como informação, mas não entra nos indicadores, porque os valores dele não são comparáveis com a rede definida.

## Regra de Strahler
- Um troço que nasce numa cabeceira tem ordem 1.
- Quando dois troços da mesma ordem se juntam, o troço a jusante sobe uma ordem.
- Quando se juntam troços de ordens diferentes, o troço a jusante mantém a ordem mais alta.

## SAGA
A ferramenta *Strahler Order* do SAGA ordena todas as células do MDT, sem conhecer a rede extraída. Por isso, dentro da rede de 10 000 células as ordens aparecem muito altas (10 a 12), porque todos os pequenos sulcos fora da rede contam como cabeceiras. Esses valores não permitem contar troços por ordem nem calcular a razão de bifurcação.

## Script (`scripts/indicadores.py`)
1. Parte da rede extraída com `r.stream.extract`, em que cada troço entre confluências tem um identificador único.
2. Usa a direção de escoamento D8 para ligar cada troço ao troço a jusante.
3. Calcula a ordem de Strahler sobre esse grafo, das cabeceiras para a saída.
4. Conta Nu (troços de cada ordem) e calcula Rb como média das razões Nu/Nu+1.

O método foi validado contra uma referência calculada célula a célula em dados sintéticos, com 0 diferenças.

## Comparação (ordem máxima dentro da rede)

| Bacia | Ordem máx. SAGA | Ordem máx. do script |
|---|---|---|
| Monforte | 11 | 4 |
| Albernoa | 10 | 4 |
| Monte dos Fortes | 10 | 4 |
| Vascão | 10 | 4 |
| Ponte Pomar | 10 | 3 |
| Ponte Águeda | 11 | 4 |
| Torrão Alentejo | 11 | 4 |
| Cidadelhe | 12 | 5 |

A ordem do script depende do limiar usado para definir a rede, e por isso só é comparável entre bacias calculadas com o mesmo limiar.

## Nota sobre a contagem de troços
Nu conta troços entre confluências. Num rio de ordem alta com muitos afluentes, o troço fica dividido em várias partes, o que se nota nas razões das ordens mais altas (por exemplo, na Ponte Pomar N3 > N2, e na Cidadelhe N4/N5 = 10,9). Esta contagem é igual para todas as bacias.
