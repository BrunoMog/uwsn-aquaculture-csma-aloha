# Resultados Multi-Semente (n = 5, 120 Execuções Cooja MRM) — UWSN Piscicultura (IF747)

- **Replicações independentes:** `n = 5` sementes (`123456, 234567, 345678, 456789, 567890`), média $\pm$ desvio-padrão amostral.
- **Dimensões isoladas:** **A × B** isola o perfil energético do modem acústico UWM1000 frente ao CC2420 nativo; **B × C1** compara arquiteturas com *duty cycling* (ContikiMAC vs. ALOHA-RDC 10%); **B_ON × C2** isola puramente CCA/CSMA vs. Pure ALOHA sob rádio *Always-On*.
- **A pareada:** A (Referência Energética Z1/CC2420) é avaliada semente a semente sobre os **mesmos** traces Energest e registros de pacotes de B, trocando apenas o perfil de potência; PDR, saltos e latência de rádio são idênticos e $\text{Lat}(B) = \text{Lat}(A) + h \cdot 43{,}50$ ms.
- **Notação:** $E_{\text{rede}} = E_{\text{5sens}} + E_{\text{Sink}}$; $E_{\text{sucesso,5sens}} = E_{\text{5sens}}/N_{\text{RX}}$; $E_{\text{sucesso,6nós}} = E_{\text{rede}}/N_{\text{RX}}$.
- **Snapshots finais:** contadores de energia/MAC/RDC lidos de `[SENSOR FINAL]`/`[SINK FINAL]` em $t = T_{\text{sim}} - 3$ s (envios encerrados em $T_{\text{sim}} - 6$ s).
- **Atraso acústico analítico UWM1000:** `43.50 ms/salto` (`27,43 ms` serialização 7 kbps + `16,07 ms` propagação em 24,1 m).

## Tabela 1 — Energia Total da Rede (5 Sensores, Sink e Total 6 Nós) e Potência Média (Média ± DP, n = 5)

| Config. | Int. | E. 5 Sens. (J) | E. Sink (J) | **E. Total 6 Nós (J)** | Pot. 5 Sens. (W) | Pot. 6 Nós (W) | Duty TX / RX / Sleep (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: Z1/CC2420 + CSMA** | 1 s | 3.92 ± 0.29 | 2.37 ± 0.22 | **6.29 ± 0.36** | 0.032 | 0.052 | 5.20 / 4.36 / 90.44 |
| **A: Z1/CC2420 + CSMA** | 2 s | 3.80 ± 0.08 | 1.99 ± 0.28 | **5.79 ± 0.22** | 0.031 | 0.048 | 5.08 / 4.24 / 90.68 |
| **A: Z1/CC2420 + CSMA** | 4 s | 3.43 ± 0.13 | 1.51 ± 0.21 | **4.95 ± 0.24** | 0.028 | 0.041 | 4.61 / 3.83 / 91.56 |
| **A: Z1/CC2420 + CSMA** | 8 s | 1.81 ± 0.08 | 0.79 ± 0.10 | **2.60 ± 0.18** | 0.015 | 0.021 | 2.30 / 2.15 / 95.55 |
| **A: Z1/CC2420 + CSMA** | 30 s | 1.80 ± 0.06 | 0.67 ± 0.06 | **2.47 ± 0.09** | 0.005 | 0.007 | 0.64 / 0.98 / 98.39 |
| **B: UWM1000 + CSMA** | 1 s | 87.68 ± 6.46 | 52.73 ± 5.14 | **140.41 ± 8.22** | 0.721 | 1.156 | 5.20 / 4.36 / 90.44 |
| **B: UWM1000 + CSMA** | 2 s | 85.69 ± 2.08 | 44.23 ± 6.65 | **129.93 ± 4.91** | 0.704 | 1.068 | 5.08 / 4.24 / 90.68 |
| **B: UWM1000 + CSMA** | 4 s | 78.11 ± 2.96 | 33.70 ± 4.78 | **111.81 ± 5.37** | 0.642 | 0.919 | 4.61 / 3.83 / 91.56 |
| **B: UWM1000 + CSMA** | 8 s | 42.49 ± 1.57 | 17.88 ± 2.40 | **60.38 ± 3.86** | 0.349 | 0.496 | 2.30 / 2.15 / 95.55 |
| **B: UWM1000 + CSMA** | 30 s | 46.32 ± 1.34 | 16.12 ± 1.36 | **62.44 ± 2.09** | 0.140 | 0.188 | 0.64 / 0.98 / 98.39 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 459.92 ± 0.28 | 92.40 ± 0.06 | **552.31 ± 0.34** | 3.770 | 4.529 | 0.31 / 99.69 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | 459.36 ± 0.07 | 91.97 ± 0.02 | **551.33 ± 0.08** | 3.765 | 4.521 | 0.24 / 99.76 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 458.43 ± 0.03 | 91.59 ± 0.01 | **550.02 ± 0.03** | 3.758 | 4.510 | 0.12 / 99.88 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 457.98 ± 0.03 | 91.37 ± 0.01 | **549.34 ± 0.04** | 3.754 | 4.505 | 0.06 / 99.94 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 1245.37 ± 0.02 | 248.79 ± 0.01 | **1494.16 ± 0.02** | 3.751 | 4.502 | 0.02 / 99.98 / 0.00 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 57.49 ± 1.67 | 10.46 ± 0.12 | **67.95 ± 1.71** | 0.473 | 0.559 | 0.69 / 9.81 / 89.51 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | 57.93 ± 2.29 | 10.47 ± 0.13 | **68.40 ± 2.30** | 0.476 | 0.562 | 0.73 / 9.79 / 89.48 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 58.10 ± 1.38 | 10.45 ± 0.07 | **68.55 ± 1.40** | 0.477 | 0.563 | 0.74 / 9.78 / 89.48 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 57.08 ± 1.71 | 10.47 ± 0.13 | **67.55 ± 1.64** | 0.468 | 0.554 | 0.64 / 9.81 / 89.54 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 150.71 ± 2.41 | 28.18 ± 0.19 | **178.89 ± 2.25** | 0.454 | 0.539 | 0.48 / 9.87 / 89.65 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 462.01 ± 0.93 | 92.62 ± 0.10 | **554.63 ± 0.95** | 3.791 | 4.552 | 0.66 / 99.34 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 2 s | 460.81 ± 0.56 | 92.28 ± 0.07 | **553.08 ± 0.57** | 3.782 | 4.540 | 0.50 / 99.49 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 459.74 ± 0.44 | 91.88 ± 0.12 | **551.62 ± 0.52** | 3.769 | 4.524 | 0.30 / 99.69 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 459.41 ± 0.34 | 91.71 ± 0.02 | **551.12 ± 0.32** | 3.766 | 4.520 | 0.25 / 99.74 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 1247.14 ± 0.67 | 249.23 ± 0.08 | **1496.37 ± 0.61** | 3.758 | 4.510 | 0.12 / 99.87 / 0.00 |
| **Ref: RF 2,4 GHz (1 salto)** | 1 s | 4.07 ± 0.22 | 2.98 ± 0.33 | **7.05 ± 0.22** | 0.033 | 0.058 | 4.43 / 5.47 / 90.10 |
| **Ref: RF 2,4 GHz (1 salto)** | 2 s | 2.38 ± 0.04 | 1.71 ± 0.27 | **4.09 ± 0.30** | 0.020 | 0.034 | 2.51 / 3.27 / 94.22 |
| **Ref: RF 2,4 GHz (1 salto)** | 4 s | 1.34 ± 0.04 | 0.90 ± 0.13 | **2.24 ± 0.13** | 0.011 | 0.018 | 1.32 / 1.93 / 96.75 |
| **Ref: RF 2,4 GHz (1 salto)** | 8 s | 0.83 ± 0.03 | 0.48 ± 0.07 | **1.31 ± 0.09** | 0.007 | 0.011 | 0.75 / 1.28 / 97.97 |

## Tabela 2 — Decomposição Absoluta do Custo Energético de Comunicação e Operação (5 Sensores, em Joules)

| Config. | Int. | $E_{\text{TX}}$ (J) | $E_{\text{RX/Listen}}$ (J) | $E_{\text{Sleep}}$ (J) | $E_{\text{MCU}}$ (J) | **Total 5 Sens. (J)** | Razão vs. A (Z1) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: Z1/CC2420 + CSMA** | 1 s | 1.98 | 1.79 | 0.00 | 0.140 | **3.92** | 1.0× |
| **B: UWM1000 + CSMA** | 1 s | 63.26 | 19.88 | 4.40 | 0.140 | **87.68** | 22.4× |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 3.78 | 456.08 | 0.00 | 0.054 | **459.92** | 117.5× |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 8.35 | 44.72 | 4.35 | 0.058 | **57.49** | 14.7× |
| **C2: UWM1000 + ALOHA-On** | 1 s | 8.00 | 453.95 | 0.00 | 0.063 | **462.01** | 118.0× |
| **A: Z1/CC2420 + CSMA** | 8 s | 0.88 | 0.88 | 0.00 | 0.051 | **1.81** | 1.0× |
| **B: UWM1000 + CSMA** | 8 s | 27.99 | 9.80 | 4.65 | 0.051 | **42.49** | 23.4× |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 0.74 | 457.23 | 0.00 | 0.009 | **457.98** | 252.7× |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 7.86 | 44.84 | 4.37 | 0.021 | **57.08** | 31.5× |
| **C2: UWM1000 + ALOHA-On** | 8 s | 3.10 | 456.29 | 0.00 | 0.015 | **459.41** | 253.5× |
| **A: Z1/CC2420 + CSMA** | 30 s | 0.66 | 1.10 | 0.00 | 0.042 | **1.80** | 1.0× |
| **B: UWM1000 + CSMA** | 30 s | 21.08 | 12.14 | 13.05 | 0.042 | **46.32** | 25.8× |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 0.57 | 1244.79 | 0.00 | 0.010 | **1245.37** | 692.5× |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 16.04 | 122.73 | 11.90 | 0.036 | **150.71** | 83.8× |
| **C2: UWM1000 + ALOHA-On** | 30 s | 4.14 | 1242.98 | 0.00 | 0.018 | **1247.14** | 693.5× |

## Tabela 3 — Confiabilidade (PDR), Latência, Justiça de Jain ($J_{\text{PDR}}$) e $E_{\text{sucesso}}$ (Média ± DP, n = 5)

| Config. | Int. | PDR (%) | $J_{\text{PDR}}$ (5 sens.) | Latência (ms) | Saltos méd. | $E_{\text{suc}}$ Total (mJ/pkt) | $E_{\text{suc}}$/Salto (mJ/salto) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: Z1/CC2420 + CSMA** | 1 s | **41.44 ± 2.99** | 0.536 | 6212.9 ± 410.6 | 1.17 | 16.1 | 13.2 |
| **B: UWM1000 + CSMA** | 1 s | **41.44 ± 2.99** | 0.536 | 6264.0 ± 411.0 | 1.17 | 360.1 | 290.8 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | **71.80 ± 5.73** | 0.858 | 3122.2 ± 649.8 | 1.53 | 1081.7 | 713.4 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | **1.35 ± 0.32** | 0.392 | 64966.9 ± 10939.0 | 1.02 | 7577.2 | 6882.5 |
| **C2: UWM1000 + ALOHA-On** | 1 s | **74.38 ± 3.80** | 0.874 | 3046.8 ± 693.5 | 1.65 | 1047.8 | 634.7 |
| **A: Z1/CC2420 + CSMA** | 2 s | **65.54 ± 1.21** | 0.777 | 6593.6 ± 494.3 | 1.41 | 19.5 | 13.4 |
| **B: UWM1000 + CSMA** | 2 s | **65.54 ± 1.21** | 0.777 | 6655.0 ± 494.1 | 1.41 | 440.0 | 295.2 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | **94.00 ± 4.37** | 0.981 | 2058.5 ± 934.0 | 1.73 | 1631.8 | 945.9 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | **2.81 ± 0.77** | 0.366 | 63163.3 ± 3293.0 | 1.00 | 7469.5 | 6906.3 |
| **C2: UWM1000 + ALOHA-On** | 2 s | **96.33 ± 3.26** | 0.995 | 1648.3 ± 560.8 | 1.78 | 1599.3 | 897.5 |
| **A: Z1/CC2420 + CSMA** | 4 s | **98.53 ± 2.02** | 0.999 | 3095.8 ± 880.9 | 1.79 | 23.2 | 12.6 |
| **B: UWM1000 + CSMA** | 4 s | **98.53 ± 2.02** | 0.999 | 3173.6 ± 880.5 | 1.79 | 528.6 | 278.3 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | **100.00 ± 0.00** | 1.000 | 327.1 ± 137.2 | 1.80 | 3056.2 | 1697.8 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | **5.73 ± 1.53** | 0.443 | 59294.3 ± 5418.0 | 1.08 | 7158.2 | 6188.2 |
| **C2: UWM1000 + ALOHA-On** | 4 s | **96.00 ± 8.58** | 0.983 | 2072.0 ± 3546.9 | 1.78 | 3215.9 | 1815.3 |
| **A: Z1/CC2420 + CSMA** | 8 s | **100.00 ± 0.00** | 1.000 | 1304.1 ± 308.9 | 1.80 | 24.2 | 13.0 |
| **B: UWM1000 + CSMA** | 8 s | **100.00 ± 0.00** | 1.000 | 1382.4 ± 308.9 | 1.80 | 566.6 | 279.9 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | **100.00 ± 0.00** | 1.000 | 284.5 ± 143.4 | 1.80 | 6106.3 | 3392.3 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | **10.13 ± 3.21** | 0.505 | 45039.4 ± 2201.4 | 1.16 | 8155.3 | 6467.2 |
| **C2: UWM1000 + ALOHA-On** | 8 s | **98.13 ± 3.48** | 0.996 | 2456.3 ± 4495.2 | 1.80 | 6248.6 | 3467.6 |
| **A: Z1/CC2420 + CSMA** | 30 s | **100.00 ± 0.00** | 1.000 | 1171.1 ± 141.3 | 1.80 | 32.7 | 17.7 |
| **B: UWM1000 + CSMA** | 30 s | **100.00 ± 0.00** | 1.000 | 1249.4 ± 141.3 | 1.80 | 842.1 | 335.6 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | **100.00 ± 0.00** | 1.000 | 316.7 ± 203.8 | 1.80 | 22643.1 | 12579.4 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | **39.64 ± 4.88** | 0.690 | 35127.4 ± 7681.2 | 1.38 | 6998.4 | 4702.7 |
| **C2: UWM1000 + ALOHA-On** | 30 s | **99.64 ± 0.81** | 1.000 | 409.9 ± 268.8 | 1.81 | 22759.4 | 12547.3 |

## Tabela 4 — Diagnóstico Simétrico de Camada MAC (L2) e Estabilidade de Roteamento (5 Sensores, Média n = 5)

| Config. | Int. | Req. L2 | Tent. L2 | OK L2 | NoACK | Colisões | Retransm. | Quedas | Tent. L2 / Pkt RX | Trocas Pai (`#L`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B: UWM1000 + CSMA** | 1 s | 470 | 867 | 420 | 144 | 303 | 398 | 49 | **3.55** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 999 | 1267 | 927 | 227 | 114 | 268 | 73 | **2.96** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 255 | 472 | 70 | 401 | 0 | 216 | 185 | **61.03** | 2.0 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 1138 | 1380 | 1061 | 310 | 9 | 242 | 77 | **3.12** | 3.4 |
| **B: UWM1000 + CSMA** | 4 s | 451 | 779 | 413 | 116 | 250 | 329 | 37 | **5.27** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 411 | 486 | 396 | 53 | 37 | 75 | 15 | **3.24** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 262 | 491 | 80 | 411 | 0 | 229 | 182 | **60.23** | 2.2 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 409 | 483 | 381 | 101 | 0 | 73 | 28 | **3.39** | 1.6 |
| **B: UWM1000 + CSMA** | 8 s | 223 | 382 | 205 | 54 | 123 | 160 | 17 | **5.10** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 212 | 251 | 205 | 23 | 22 | 39 | 7 | **3.35** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 255 | 484 | 71 | 413 | 0 | 229 | 184 | **68.46** | 1.8 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 230 | 280 | 211 | 69 | 0 | 50 | 19 | **3.83** | 1.4 |
| **B: UWM1000 + CSMA** | 30 s | 172 | 282 | 162 | 33 | 87 | 110 | 10 | **5.12** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 166 | 193 | 161 | 18 | 13 | 27 | 5 | **3.51** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 574 | 1095 | 145 | 950 | 0 | 521 | 429 | **50.65** | 3.0 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 190 | 224 | 173 | 51 | 0 | 34 | 18 | **4.09** | 1.6 |

## Tabela 4b — Eventos Físicos do RDC (5 Sensores, Média n = 5), Separados dos Status de Callback MAC

- `phy_tx`: quadros físicos irradiados (inclui cada strobe do ContikiMAC); `rdc_sent`: envios RDC que chegaram ao ar (1 por quadro de dados/broadcast); `rdc_blk`: envios recusados localmente por rádio ocupado/recepção em curso (não chegam ao ar); `cca_busy`: CCA ocupado antes do envio; `air_noack`: quadros irradiados sem ACK; `phy_rx`: quadros recebidos e entregues ao MAC.

| Config. | Int. | phy_tx | rdc_sent | rdc_blk | cca_busy | air_noack | phy_rx | MAC col | MAC noack |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B: UWM1000 + CSMA** | 1 s | 19115 | 601 | 4 | 261 | 144 | 470 | 303 | 144 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 1153 | 1153 | 57 | 56 | 227 | 1024 | 114 | 227 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 2894 | 464 | 8 | 0 | 393 | 97 | 0 | 401 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 2637 | 1326 | 54 | 0 | 264 | 3044 | 9 | 310 |
| **B: UWM1000 + CSMA** | 2 s | 18893 | 614 | 2 | 240 | 130 | 485 | 287 | 130 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | 889 | 889 | 30 | 46 | 178 | 783 | 78 | 178 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | 3078 | 469 | 4 | 0 | 393 | 106 | 0 | 396 |
| **C2: UWM1000 + ALOHA-On** | 2 s | 2046 | 929 | 36 | 0 | 160 | 2521 | 7 | 190 |
| **B: UWM1000 + CSMA** | 4 s | 17275 | 566 | 1 | 212 | 116 | 447 | 250 | 116 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 449 | 449 | 9 | 28 | 53 | 435 | 37 | 53 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 3143 | 488 | 3 | 0 | 408 | 110 | 0 | 411 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 1254 | 467 | 16 | 0 | 86 | 1826 | 0 | 101 |
| **B: UWM1000 + CSMA** | 8 s | 8654 | 273 | 0 | 109 | 54 | 228 | 123 | 54 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 229 | 229 | 6 | 16 | 23 | 233 | 22 | 23 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 2718 | 478 | 6 | 0 | 407 | 100 | 0 | 413 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 1067 | 269 | 11 | 0 | 59 | 1670 | 0 | 69 |
| **B: UWM1000 + CSMA** | 30 s | 6583 | 207 | 0 | 75 | 33 | 182 | 87 | 33 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 180 | 180 | 2 | 11 | 18 | 186 | 13 | 18 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 5529 | 1082 | 13 | 0 | 937 | 210 | 0 | 950 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 1449 | 218 | 7 | 0 | 45 | 2337 | 0 | 51 |

## Tabela 4c — Abstração Energest (250 kbps, primária) vs. Modelo Ajustado à Duração Acústica do Quadro (7 kbps)

- Modelo complementar: $t_{\text{TX,ac}} = N_{\text{rdc\_sent}} \cdot T_{\text{ac}}$ ($T_{\text{ac}} = 27{,}43$ ms p/ 24 B ou $49{,}14$ ms p/ 43 B); cada quadro recebido ($N_{\text{phy\_rx}}$) passa a durar $T_{\text{ac}}$. Em modos sempre ligados (B_ON, C2) o tempo ligado total é conservado (o TX adicional sai da escuta ociosa); em modos com *duty cycling* (B, C1) o tempo adicional sai do *sleep*. No ContikiMAC o trem de *strobes* de 250 kbps não é replicado (1 quadro acústico por envio), logo o ajuste é um limite inferior para B.

| Config. | Int. | E. 5 Sens. Energest (J) | E. 5 Sens. Ac. 24 B (J) | E. 5 Sens. Ac. 43 B (J) | $E_{\text{TX}}$ Energest (J) | $E_{\text{TX}}$ Ac. 43 B (J) | E. Rede Energest (J) | E. Rede Ac. 43 B (J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B: UWM1000 + CSMA** | 1 s | 87.68 | 66.61 | 100.20 | 63.26 | 59.11 | 140.41 | 157.95 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 459.92 | 497.10 | 528.40 | 3.78 | 113.36 | 552.31 | 657.22 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 57.49 | 76.38 | 98.00 | 8.35 | 45.57 | 67.95 | 113.10 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 462.01 | 502.46 | 538.44 | 8.00 | 130.29 | 554.63 | 666.47 |
| **B: UWM1000 + CSMA** | 2 s | 85.69 | 66.99 | 101.34 | 61.84 | 60.31 | 129.93 | 148.52 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | 459.36 | 488.02 | 512.15 | 2.89 | 87.36 | 551.33 | 627.40 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | 57.93 | 76.77 | 98.76 | 8.87 | 46.08 | 68.40 | 115.10 |
| **C2: UWM1000 + ALOHA-On** | 2 s | 460.81 | 488.81 | 514.03 | 6.15 | 91.31 | 553.08 | 631.01 |
| **B: UWM1000 + CSMA** | 4 s | 78.11 | 61.83 | 93.51 | 56.07 | 55.63 | 111.81 | 129.72 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 458.43 | 472.90 | 485.08 | 1.46 | 44.09 | 550.02 | 588.62 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 58.10 | 77.89 | 100.79 | 9.05 | 48.00 | 68.55 | 117.25 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 459.74 | 473.42 | 486.10 | 3.72 | 45.90 | 551.62 | 590.00 |
| **B: UWM1000 + CSMA** | 8 s | 42.49 | 33.92 | 49.39 | 27.99 | 26.81 | 60.38 | 68.85 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 457.98 | 465.37 | 471.58 | 0.74 | 22.51 | 549.34 | 569.09 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 57.08 | 77.33 | 99.63 | 7.86 | 47.02 | 67.55 | 115.16 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 459.41 | 466.71 | 474.02 | 3.10 | 26.48 | 551.12 | 572.14 |
| **B: UWM1000 + CSMA** | 30 s | 46.32 | 40.15 | 52.03 | 21.08 | 20.33 | 62.44 | 69.46 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 1245.37 | 1251.17 | 1256.04 | 0.57 | 17.65 | 1494.16 | 1509.54 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 150.71 | 197.92 | 248.12 | 16.04 | 106.38 | 178.89 | 289.85 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 1247.14 | 1252.01 | 1257.92 | 4.14 | 21.39 | 1496.37 | 1511.56 |

## Tabela 5 — Monitoramento por Nó (`Sink, N5, N4, N3, N2, N1`) em 8 s: Energia Total (J), Potência (mW) e PDR (%)

| Nó | Papel | A: Z1 E (J) | B: CSMA E (J) / PDR | B_ON: CSMA-On E (J) / PDR | C1: ALOHA-RDC E (J) / PDR | C2: ALOHA-On E (J) / PDR |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nó 1** | Sink (Borda do Tanque) | 0.791 | 17.88 / — | 91.37 / — | 10.47 / — | 91.71 / — |
| **Nó 6** | N5 (1 salto - Relay) | 0.514 | 11.64 / 100.0% | 91.67 / 100.0% | 10.66 / 24.0% | 91.88 / 100.0% |
| **Nó 5** | N4 (1 salto - Relay) | 0.507 | 11.79 / 100.0% | 91.63 / 100.0% | 10.89 / 18.7% | 91.91 / 100.0% |
| **Nó 4** | N3 (2 saltos) | 0.412 | 9.70 / 100.0% | 91.60 / 100.0% | 12.49 / 2.7% | 91.87 / 98.7% |
| **Nó 3** | N2 (2 saltos) | 0.208 | 5.04 / 100.0% | 91.54 / 100.0% | 10.93 / 5.3% | 92.02 / 98.7% |
| **Nó 2** | N1 (3 saltos) | 0.171 | 4.32 / 100.0% | 91.54 / 100.0% | 12.11 / 0.0% | 91.74 / 93.3% |

## Tabela 6 — Modelo Analítico Canônico do Pure ALOHA ($P_{\text{col}} = 1 - e^{-2G}$, $G = \lambda T$): 250 kbps vs. 7 kbps, Mesmo Tamanho de Quadro

- $\lambda_0 = (5/I) \cdot \bar h$ com $\bar h = 1.80$ (carga inicial ofertada, sem retransmissões); $\lambda_{\text{eff}} = (5/I) \cdot$ (tentativas L2 medidas por pacote originado em C2), que inclui saltos e retransmissões.
- Hipóteses: (i) domínio de colisão único, sem captura; (ii) chegadas aproximadas por Poisson; (iii) *beacons* do Collect e ACKs fora de $\lambda$. Forma canônica $2T$ (sem somar $\tau_p$).

| Int. | $\lambda_0$ (quadros/s) | $P_{\text{col}}$ 24 B @ 250 kbps (0,768 ms) | $P_{\text{col}}$ 24 B @ 7 kbps (27,43 ms) | $P_{\text{col}}$ 43 B @ 250 kbps (1,376 ms) | $P_{\text{col}}$ 43 B @ 7 kbps (49,14 ms) | $\lambda_{\text{eff}}$ (quadros/s) | **$P_{\text{col}}$ 43 B @ 7 kbps c/ $\lambda_{\text{eff}}$** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1 s** | 9.00 | 1.37% | 39.0% | 2.45% | 58.7% | 11.61 | **68.1%** |
| **2 s** | 4.50 | 0.69% | 21.9% | 1.23% | 35.7% | 8.06 | **54.7%** |
| **4 s** | 2.25 | 0.35% | 11.6% | 0.62% | 19.8% | 4.03 | **32.7%** |
| **8 s** | 1.12 | 0.17% | 6.0% | 0.31% | 10.5% | 2.33 | **20.5%** |
| **30 s** | 0.30 | 0.05% | 1.6% | 0.08% | 2.9% | 0.68 | **6.5%** |

## Tabela 7 — Comparativo Nó a Nó em 30 s: UWM1000 (CSMA) vs. EvoLogics S2C R 42/65 (Contrafactual e Guilherme 2024)

| Nó | Papel | UWM1000 (W) | S2C Contraf. Standby (W) | S2C Contraf. Listen (W) | Guilherme (2024) Publicado (W) | Econ. vs. Standby / Listen |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nó 1** | Sink / Clusterhead | **0.049 ± 0.004** | 0.095 | 0.233 | 0.82 ± 0.51 | **48.8% / 79.1%** |
| **Nó 2** | N1 (3 saltos) | **0.020 ± 0.002** | 0.025 | 0.166 | 0.32 ± 0.25 | **23.0% / 88.3%** |
| **Nó 3** | N2 (2 saltos) | **0.020 ± 0.001** | 0.026 | 0.167 | 0.34 ± 0.27 | **22.6% / 88.1%** |
| **Nó 4** | N3 (2 saltos) | **0.031 ± 0.004** | 0.052 | 0.192 | 0.30 ± 0.23 | **41.2% / 84.0%** |
| **Nó 5** | N4 (1 salto - Relay) | **0.035 ± 0.002** | 0.062 | 0.202 | 0.29 ± 0.22 | **43.9% / 82.7%** |
| **Nó 6** | N5 (1 salto - Relay) | **0.035 ± 0.006** | 0.061 | 0.200 | 0.34 ± 0.25 | **43.0% / 82.7%** |

## Tabela 8 — Projeção Teórica em Escala de Horas (LiFePO4 12 V / 10 Ah, DoD 80% = 345,6 kJ/nó)

- Decomposição sem dupla contagem: $E_{\text{dia}} = P_{\text{sleep}}(86400 - t_{\text{ativo}}) + P_{\text{bg,RDC}}\, t_{\text{ativo}} + N_{\text{pkt/dia}}\, e_{\text{marg}}$, com $P_{\text{bg,RDC}}$ e $e_{\text{marg}}$ obtidos de $P(I) = P_{\text{bg}} + r(I)\, e_{\text{marg}}$ entre os dois regimes sem congestão (30 s e 8 s, ambos com PDR = 100%). Config. B: $P_{\text{bg,RDC}} = 12.50$ mW/nó, $e_{\text{marg}} = 465.1$ mJ/pacote originado (rede); N4: $e_{\text{marg,N4}} = 137.4$ mJ/pacote. Hipótese: janela ativa de 10 s por ciclo.

| Int. | Pkts/Dia | E/Dia CSMA Sleep (kJ) | E. Comunic./Dia (kJ) | Autonomia CSMA Sleep (Méd. / N4) | Autonomia CSMA RDC 24 h (Méd. / N4) | Autonomia ALOHA-RDC | Autonomia ALOHA Always-On |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1h** | 120 | 3.52 | 0.056 | **491 d (16.1 m) / 487 d** | 317 d / 315 d | 44.5 d | **5.3 d** |
| **2h** | 60 | 3.49 | 0.028 | **495 d (16.3 m) / 494 d** | 318 d / 317 d | 44.5 d | **5.3 d** |
| **4h** | 30 | 3.47 | 0.014 | **498 d (16.3 m) / 497 d** | 319 d / 319 d | 44.5 d | **5.3 d** |
| **8h** | 15 | 3.46 | 0.007 | **499 d (16.4 m) / 498 d** | 320 d / 319 d | 44.5 d | **5.3 d** |

