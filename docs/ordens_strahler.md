# Porque é que as ordens de Strahler do script diferem das do SAGA

## Resumo
O raster **Strahler Order** do SAGA e a ordem de Strahler usada nos indicadores (Nu, Rb, ordem máxima) **não são a mesma coisa**, e por isso dão números muito diferentes. Os indicadores usam a ordem calculada pelo script sobre a rede de drenagem extraída (limiar de 10 000 células, 0,25 km²). O raster do SAGA fica apenas como informação.

## Regra de Strahler
- Um troço que nasce numa cabeceira tem ordem 1.
- Quando dois troços da **mesma ordem** se juntam, o troço a jusante sobe uma ordem (1+1 = 2, 2+2 = 3, ...).
- Quando se juntam troços de ordens **diferentes**, o troço a jusante mantém a ordem mais alta.

## O que faz o SAGA
A ferramenta *Strahler Order* (SAGA, Terrain Analysis, Channels) é aplicada ao **MDT inteiro** e ordena **todas as células**, a partir do preenchimento de depressões, sem saber qual é a rede de drenagem que definimos. O resultado é que, **dentro** da nossa rede de 10 000 células, as ordens aparecem muito altas (de 5 a 12), porque o SAGA conta como cabeceiras todos os pequenos sulcos do terreno que ficam fora da rede. Assim, a ordem 1 do SAGA não corresponde às cabeceiras da nossa rede.

Não serve, por isso, para contar troços por ordem (Nu) nem para calcular a razão de bifurcação (Rb): o Rb saía por volta de 1,7 e perdia sentido físico.

## O que faz o script (`scripts/indicadores.py`)
1. Parte da rede extraída com `r.stream.extract` (limiar de 10 000 células), em que cada troço entre confluências tem um identificador único.
2. Usa o raster de direção de escoamento (D8) para ligar cada troço ao troço a jusante, formando um grafo.
3. Calcula a ordem de Strahler sobre esse grafo, das cabeceiras para a saída.
4. Conta Nu, ou seja, o número de troços de cada ordem, e calcula o Rb como a média das razões Nu/Nu+1.

O método foi testado contra uma referência calculada célula a célula em dados sintéticos, com 0 diferenças.

## Comparação (ordem máxima dentro da rede)
| Bacia | Ordem máx. SAGA | Ordem máx. do script |
|---|---|---|
| Monforte | 11 | 4 |
| Albernoa | 10 | 4 |
| Monte dos Fortes | 10 | 4 |
| Vascão | 10 | 4 |
| Ponte Pomar | 10 | 3 |
| Cidadelhe | 12 | 5 |

A ordem do script depende do limiar usado para definir a rede: com um limiar mais baixo entram mais cabeceiras e a ordem máxima pode subir. Por isso só é comparável entre bacias calculadas com o mesmo limiar.

## Limitação conhecida: Nu conta troços e não rios
O Nu contado é o de **troços entre confluências**. Um rio de ordem alta com muitos afluentes fica dividido em vários troços, e isso afeta as razões nas ordens mais altas. Exemplos:
- **Ponte Pomar:** 158 troços de ordem 1, 47 de ordem 2 e 58 de ordem 3. A razão N2/N3 dá 0,81, que não é uma razão de bifurcação real.
- **Cidadelhe:** N3/N4 = 1,12 e N4/N5 = 10,9, o que inflaciona o Rb para 4,21.

Se os professores preferirem contar **rios completos** de cada ordem, o cálculo pode ser alterado, e os indicadores são recalculados para todas as bacias.