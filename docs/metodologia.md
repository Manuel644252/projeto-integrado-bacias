# Metodologia (passos 1 a 9 do enunciado)

SRC: ETRS89 / Portugal TM06 (EPSG:3763). MDT da DGT (2 m), reamostrado para 5 m.

| Passo | Operacao | Ferramenta |
|---|---|---|
| 1-2 | CRS EPSG:3763, mosaico e recorte com buffer de 1000 m | QGIS |
| 3 | Reamostragem 2 m -> 5 m (bilinear) | GDAL Warp |
| 4 | Preenchimento de depressoes (Wang & Liu) | SAGA Fill Sinks |
| 5 | Direcao de escoamento D8 | GRASS `r.watershed` (-s -a) |
| 6 | Acumulacao e rede (limiar 10 000 celulas = 0,25 km2) | `r.watershed`, `r.stream.extract` |
| 7 | Ordem de Strahler | SAGA Strahler Order (informativo) + topologia da rede no script |
| 8 | Canal principal (subir pela maior area contribuinte) | `scripts/canal_principal.py` |
| 9 | Indicadores geomorfologicos | `scripts/indicadores.py` |

## Decisoes a confirmar com os professores
- **Lb**: distancia maxima da saida a qualquer celula da bacia (alternativa: comprimento do canal).
- **Nu**: troços entre confluencias vs rios completos (afeta Rb nas ordens altas).
- **Perimetro**: poligono simplificado (tolerancia 2 celulas) vs perimetro em escada.
- **Strahler**: calculado sobre a rede extraida; o raster do SAGA ordena todas as celulas e da ordens altas.
- **Sinuosidade**: Lc / distancia em linha reta saida-cabeceira.
- **Limiar**: 10 000 celulas (enunciado) vs 5 000 (exemplo do professor).

## Indicadores
Re, Rc, Ff, Dd, Fs, Rb, T, Rh, Rn, declive medio, HI, Sc, Cc, Lo, C, If.
