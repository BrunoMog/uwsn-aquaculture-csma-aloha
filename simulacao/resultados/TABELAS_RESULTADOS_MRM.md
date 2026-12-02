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
| **A: Z1/CC2420 + CSMA** | 1 s | 3.93 ± 0.21 | 2.30 ± 0.27 | **6.22 ± 0.10** | 0.032 | 0.051 | 5.19 / 4.39 / 90.42 |
| **A: Z1/CC2420 + CSMA** | 2 s | 3.95 ± 0.22 | 2.16 ± 0.25 | **6.11 ± 0.33** | 0.032 | 0.050 | 5.26 / 4.42 / 90.33 |
| **A: Z1/CC2420 + CSMA** | 4 s | 3.47 ± 0.21 | 1.56 ± 0.16 | **5.03 ± 0.25** | 0.028 | 0.041 | 4.65 / 3.87 / 91.49 |
| **A: Z1/CC2420 + CSMA** | 8 s | 1.74 ± 0.12 | 0.77 ± 0.11 | **2.51 ± 0.21** | 0.014 | 0.021 | 2.18 / 2.09 / 95.72 |
| **A: Z1/CC2420 + CSMA** | 30 s | 1.87 ± 0.13 | 0.70 ± 0.10 | **2.56 ± 0.23** | 0.006 | 0.008 | 0.67 / 1.00 / 98.33 |
| **B: UWM1000 + CSMA** | 1 s | 87.64 ± 4.81 | 50.99 ± 6.30 | **138.63 ± 2.25** | 0.721 | 1.139 | 5.19 / 4.39 / 90.42 |
| **B: UWM1000 + CSMA** | 2 s | 88.69 ± 4.88 | 48.11 ± 5.96 | **136.80 ± 7.27** | 0.729 | 1.124 | 5.26 / 4.42 / 90.33 |
| **B: UWM1000 + CSMA** | 4 s | 78.79 ± 4.86 | 34.82 ± 3.65 | **113.61 ± 5.87** | 0.647 | 0.934 | 4.65 / 3.87 / 91.49 |
| **B: UWM1000 + CSMA** | 8 s | 40.83 ± 2.62 | 17.34 ± 2.43 | **58.17 ± 4.51** | 0.336 | 0.478 | 2.18 / 2.09 / 95.72 |
| **B: UWM1000 + CSMA** | 30 s | 47.79 ± 2.98 | 16.60 ± 2.38 | **64.39 ± 5.09** | 0.144 | 0.194 | 0.67 / 1.00 / 98.33 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 459.78 ± 0.22 | 92.35 ± 0.06 | **552.13 ± 0.26** | 3.769 | 4.527 | 0.29 / 99.71 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | 459.33 ± 0.07 | 92.01 ± 0.02 | **551.34 ± 0.08** | 3.765 | 4.521 | 0.24 / 99.76 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 458.43 ± 0.02 | 91.66 ± 0.01 | **550.09 ± 0.02** | 3.758 | 4.510 | 0.12 / 99.88 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 457.98 ± 0.03 | 91.49 ± 0.01 | **549.47 ± 0.04** | 3.754 | 4.505 | 0.06 / 99.94 / 0.00 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 1245.37 ± 0.01 | 249.11 ± 0.02 | **1494.48 ± 0.02** | 3.751 | 4.502 | 0.02 / 99.98 / 0.00 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 57.04 ± 1.86 | 10.50 ± 0.13 | **67.54 ± 1.98** | 0.469 | 0.555 | 0.64 / 9.83 / 89.53 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | 57.99 ± 2.26 | 10.46 ± 0.15 | **68.46 ± 2.34** | 0.476 | 0.562 | 0.73 / 9.79 / 89.48 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 58.07 ± 1.50 | 10.43 ± 0.09 | **68.50 ± 1.50** | 0.477 | 0.563 | 0.74 / 9.78 / 89.48 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 57.29 ± 1.67 | 10.45 ± 0.14 | **67.74 ± 1.64** | 0.470 | 0.556 | 0.66 / 9.81 / 89.53 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 150.61 ± 1.83 | 28.05 ± 0.15 | **178.66 ± 1.81** | 0.454 | 0.539 | 0.48 / 9.87 / 89.65 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 461.60 ± 0.57 | 92.66 ± 0.12 | **554.26 ± 0.62** | 3.792 | 4.552 | 0.66 / 99.34 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 2 s | 460.57 ± 0.33 | 92.26 ± 0.10 | **552.83 ± 0.30** | 3.780 | 4.538 | 0.48 / 99.51 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 459.88 ± 0.56 | 91.95 ± 0.05 | **551.83 ± 0.52** | 3.771 | 4.526 | 0.33 / 99.67 / 0.00 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 459.36 ± 0.77 | 91.74 ± 0.08 | **551.09 ± 0.75** | 3.764 | 4.518 | 0.26 / 99.67 / 0.07 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 1247.25 ± 0.57 | 249.53 ± 0.06 | **1496.78 ± 0.55** | 3.758 | 4.509 | 0.13 / 99.87 / 0.00 |
| **Ref: RF 2,4 GHz (1 salto)** | 1 s | 4.11 ± 0.21 | 2.98 ± 0.30 | **7.09 ± 0.27** | 0.034 | 0.058 | 4.44 / 5.54 / 90.02 |
| **Ref: RF 2,4 GHz (1 salto)** | 2 s | 2.42 ± 0.13 | 1.70 ± 0.25 | **4.13 ± 0.38** | 0.020 | 0.034 | 2.56 / 3.33 / 94.11 |
| **Ref: RF 2,4 GHz (1 salto)** | 4 s | 1.46 ± 0.19 | 0.89 ± 0.13 | **2.35 ± 0.28** | 0.012 | 0.019 | 1.48 / 2.07 / 96.45 |
| **Ref: RF 2,4 GHz (1 salto)** | 8 s | 0.90 ± 0.09 | 0.48 ± 0.07 | **1.37 ± 0.14** | 0.007 | 0.011 | 0.83 / 1.35 / 97.82 |

## Tabela 2 — Decomposição Absoluta do Custo Energético de Comunicação e Operação (5 Sensores, em Joules)

| Config. | Int. | $E_{\text{TX}}$ (J) | $E_{\text{RX/Listen}}$ (J) | $E_{\text{Sleep}}$ (J) | $E_{\text{MCU}}$ (J) | **Total 5 Sens. (J)** | Razão vs. A (Z1) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: Z1/CC2420 + CSMA** | 1 s | 1.98 | 1.81 | 0.00 | 0.144 | **3.93** | 1.0× |
| **B: UWM1000 + CSMA** | 1 s | 63.09 | 20.01 | 4.40 | 0.144 | **87.64** | 22.3× |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 3.56 | 456.16 | 0.00 | 0.056 | **459.78** | 117.1× |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 7.79 | 44.83 | 4.36 | 0.061 | **57.04** | 14.5× |
| **C2: UWM1000 + ALOHA-On** | 1 s | 8.06 | 453.48 | 0.00 | 0.067 | **461.60** | 117.6× |
| **A: Z1/CC2420 + CSMA** | 8 s | 0.83 | 0.86 | 0.00 | 0.050 | **1.74** | 1.0× |
| **B: UWM1000 + CSMA** | 8 s | 26.57 | 9.55 | 4.66 | 0.050 | **40.83** | 23.4× |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 0.74 | 457.23 | 0.00 | 0.009 | **457.98** | 262.7× |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 8.04 | 44.86 | 4.37 | 0.021 | **57.29** | 32.9× |
| **C2: UWM1000 + ALOHA-On** | 8 s | 3.22 | 456.12 | 0.00 | 0.015 | **459.36** | 263.5× |
| **A: Z1/CC2420 + CSMA** | 30 s | 0.70 | 1.12 | 0.00 | 0.044 | **1.87** | 1.0× |
| **B: UWM1000 + CSMA** | 30 s | 22.24 | 12.46 | 13.04 | 0.044 | **47.79** | 25.6× |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 0.57 | 1244.78 | 0.00 | 0.010 | **1245.37** | 667.5× |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 15.88 | 122.80 | 11.90 | 0.037 | **150.61** | 80.7× |
| **C2: UWM1000 + ALOHA-On** | 30 s | 4.17 | 1243.06 | 0.00 | 0.019 | **1247.25** | 668.5× |

## Tabela 3 — Confiabilidade (PDR), Latência, Justiça de Jain ($J_{\text{PDR}}$) e $E_{\text{sucesso}}$ (Média ± DP, n = 5)

| Config. | Int. | PDR (%) | $J_{\text{PDR}}$ (5 sens.) | Latência (ms) | Saltos méd. | $E_{\text{suc}}$ Total (mJ/pkt) | $E_{\text{suc}}$/Salto (mJ/salto) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: Z1/CC2420 + CSMA** | 1 s | **40.99 ± 2.88** | 0.535 | 6088.1 ± 527.5 | 1.18 | 16.3 | 13.3 |
| **B: UWM1000 + CSMA** | 1 s | **40.99 ± 2.88** | 0.535 | 6139.4 ± 527.7 | 1.18 | 363.0 | 291.7 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | **68.03 ± 4.53** | 0.828 | 3375.6 ± 347.5 | 1.48 | 1139.7 | 773.6 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | **1.65 ± 0.30** | 0.370 | 57639.6 ± 9000.7 | 1.04 | 6003.9 | 5378.1 |
| **C2: UWM1000 + ALOHA-On** | 1 s | **76.52 ± 6.60** | 0.869 | 2742.5 ± 802.1 | 1.68 | 1022.3 | 613.4 |
| **A: Z1/CC2420 + CSMA** | 2 s | **67.54 ± 2.80** | 0.799 | 6804.5 ± 751.3 | 1.44 | 19.6 | 13.2 |
| **B: UWM1000 + CSMA** | 2 s | **67.54 ± 2.80** | 0.799 | 6867.2 ± 750.9 | 1.44 | 440.5 | 290.0 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | **94.73 ± 2.65** | 0.986 | 2100.9 ± 991.6 | 1.74 | 1617.2 | 932.7 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | **3.08 ± 0.45** | 0.390 | 64477.5 ± 6077.8 | 1.00 | 6419.2 | 5933.6 |
| **C2: UWM1000 + ALOHA-On** | 2 s | **94.67 ± 7.38** | 0.969 | 1350.4 ± 522.5 | 1.78 | 1630.2 | 913.8 |
| **A: Z1/CC2420 + CSMA** | 4 s | **98.67 ± 0.82** | 0.999 | 2782.9 ± 879.7 | 1.79 | 23.4 | 12.7 |
| **B: UWM1000 + CSMA** | 4 s | **98.67 ± 0.82** | 0.999 | 2860.5 ± 879.4 | 1.79 | 532.5 | 281.1 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | **100.00 ± 0.00** | 1.000 | 261.1 ± 85.5 | 1.80 | 3056.2 | 1697.8 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | **5.33 ± 1.83** | 0.452 | 58810.8 ± 6778.1 | 1.10 | 7964.9 | 6772.5 |
| **C2: UWM1000 + ALOHA-On** | 4 s | **98.80 ± 1.79** | 0.998 | 752.9 ± 437.6 | 1.80 | 3104.0 | 1726.7 |
| **A: Z1/CC2420 + CSMA** | 8 s | **100.00 ± 0.00** | 1.000 | 1228.3 ± 157.2 | 1.80 | 23.2 | 12.5 |
| **B: UWM1000 + CSMA** | 8 s | **100.00 ± 0.00** | 1.000 | 1306.6 ± 157.2 | 1.80 | 544.4 | 267.5 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | **100.00 ± 0.00** | 1.000 | 346.1 ± 136.7 | 1.80 | 6106.4 | 3392.4 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | **12.27 ± 3.70** | 0.421 | 43247.8 ± 10061.2 | 1.13 | 6757.2 | 5583.9 |
| **C2: UWM1000 + ALOHA-On** | 8 s | **99.73 ± 0.60** | 1.000 | 746.2 ± 647.7 | 1.80 | 6141.3 | 3412.9 |
| **A: Z1/CC2420 + CSMA** | 30 s | **99.64 ± 0.81** | 1.000 | 1196.5 ± 220.9 | 1.80 | 34.0 | 18.5 |
| **B: UWM1000 + CSMA** | 30 s | **99.64 ± 0.81** | 1.000 | 1274.7 ± 220.9 | 1.80 | 871.9 | 351.9 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | **100.00 ± 0.00** | 1.000 | 299.6 ± 139.7 | 1.80 | 22643.1 | 12579.4 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | **37.45 ± 6.75** | 0.691 | 37534.1 ± 5032.3 | 1.39 | 7473.9 | 5019.9 |
| **C2: UWM1000 + ALOHA-On** | 30 s | **99.27 ± 1.00** | 0.999 | 576.9 ± 186.7 | 1.80 | 22845.3 | 12677.0 |

## Tabela 4 — Diagnóstico Simétrico de Camada MAC (L2) e Estabilidade de Roteamento (5 Sensores, Média n = 5)

| Config. | Int. | Req. L2 | Tent. L2 | OK L2 | NoACK | Colisões | Retransm. | Quedas | Tent. L2 / Pkt RX | Trocas Pai (`#L`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B: UWM1000 + CSMA** | 1 s | 469 | 888 | 421 | 142 | 325 | 420 | 48 | **3.67** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 929 | 1202 | 855 | 228 | 119 | 273 | 74 | **2.96** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 260 | 486 | 69 | 417 | 0 | 226 | 191 | **50.81** | 3.6 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 1190 | 1425 | 1116 | 294 | 16 | 236 | 74 | **3.13** | 2.8 |
| **B: UWM1000 + CSMA** | 4 s | 449 | 767 | 417 | 109 | 241 | 318 | 32 | **5.18** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 408 | 486 | 396 | 51 | 40 | 78 | 12 | **3.24** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 264 | 499 | 81 | 418 | 0 | 235 | 183 | **68.51** | 2.8 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 419 | 479 | 396 | 82 | 1 | 60 | 23 | **3.23** | 3.0 |
| **B: UWM1000 + CSMA** | 8 s | 220 | 373 | 206 | 47 | 120 | 154 | 13 | **4.98** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 212 | 250 | 204 | 26 | 20 | 39 | 7 | **3.34** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 256 | 488 | 73 | 416 | 0 | 232 | 184 | **56.36** | 2.4 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 226 | 260 | 211 | 50 | 0 | 34 | 15 | **3.48** | 3.0 |
| **B: UWM1000 + CSMA** | 30 s | 174 | 319 | 161 | 40 | 117 | 145 | 12 | **5.81** | 0.0 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 166 | 194 | 162 | 17 | 15 | 28 | 4 | **3.52** | 0.0 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 586 | 1114 | 150 | 964 | 0 | 527 | 437 | **55.04** | 3.8 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 189 | 222 | 170 | 52 | 0 | 34 | 19 | **4.07** | 1.8 |

## Tabela 4b — Eventos Físicos Harmonizados do RDC/Rádio (5 Sensores, Média n = 5)

- Semântica uniforme nos 4 drivers RDC: `phy_calls` = chamadas a `NETSTACK_RADIO.transmit()`; `phy_ok` = transmissões efetivamente irradiadas pelo rádio (`RADIO_TX_OK`, incluindo `RADIO_TX_NOACK` em alvos com `RDC_CONF_HARDWARE_ACK`, desativado no Z1); `phy_err` = chamadas abortadas com `RADIO_TX_COLLISION`/erro (`phy_calls = phy_ok + phy_err`); `rdc_sent` = envios de pacote RDC com $\ge 1$ quadro efetivamente irradiado no ar; `rdc_blk` = bloqueios locais antes de acionar o rádio (`receiving`/`pending`/`burst`/`broadcast_rate_drop`); `cca_busy` = canal ocupado no CCA; `air_noack` = envios unicast irradiados sem ACK válido; `phy_rx` = quadros não-ACK entregues pelo rádio ao RDC (pós-filtro de endereço em hardware `ADR_DECODE` do CC2420); `mac_rx` = quadros aceitos e entregues a `NETSTACK_MAC.input()` (`phy_rx >= mac_rx`).

| Config. | Int. | phy_calls | phy_ok | phy_err | rdc_sent | rdc_blk | cca_busy | air_noack | phy_rx | mac_rx |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B: UWM1000 + CSMA** | 1 s | 19083 | 19058 | 26 | 605 | 3 | 276 | 142 | 467 | 438 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 1132 | 1085 | 48 | 1085 | 69 | 48 | 230 | 944 | 889 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 2690 | 2690 | 0 | 483 | 3 | 0 | 414 | 97 | 97 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 2650 | 2650 | 0 | 1362 | 63 | 0 | 247 | 3057 | 3057 |
| **B: UWM1000 + CSMA** | 2 s | 19536 | 19516 | 20 | 629 | 4 | 232 | 133 | 511 | 482 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | 930 | 882 | 48 | 882 | 31 | 48 | 167 | 789 | 742 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | 3088 | 3088 | 0 | 467 | 7 | 0 | 391 | 105 | 105 |
| **C2: UWM1000 + ALOHA-On** | 2 s | 1960 | 1960 | 0 | 896 | 39 | 0 | 149 | 2484 | 2484 |
| **B: UWM1000 + CSMA** | 4 s | 17475 | 17448 | 27 | 562 | 2 | 199 | 109 | 450 | 429 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 474 | 447 | 28 | 447 | 12 | 28 | 51 | 434 | 411 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 3128 | 3128 | 0 | 496 | 3 | 0 | 415 | 113 | 113 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 1369 | 1369 | 0 | 462 | 17 | 0 | 66 | 1968 | 1968 |
| **B: UWM1000 + CSMA** | 8 s | 8206 | 8195 | 12 | 269 | 0 | 102 | 47 | 226 | 215 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 245 | 230 | 14 | 230 | 6 | 14 | 26 | 231 | 218 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 2781 | 2781 | 0 | 485 | 3 | 0 | 413 | 104 | 104 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 1112 | 1112 | 0 | 250 | 11 | 0 | 39 | 1693 | 1693 |
| **B: UWM1000 + CSMA** | 30 s | 6960 | 6952 | 8 | 213 | 10 | 93 | 40 | 181 | 174 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 190 | 179 | 11 | 179 | 4 | 11 | 17 | 186 | 180 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 5465 | 5465 | 0 | 1097 | 17 | 0 | 947 | 203 | 203 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 1459 | 1459 | 0 | 216 | 7 | 0 | 46 | 2293 | 2293 |

## Tabela 4c — Abstração Primária Energest (250 kbps) vs. Aproximação Analítica Ajustada a 7 kbps

- **Escopo e ressalvas explícitas:** não constitui simulação física nativa do UWM1000, mas uma análise complementar de sensibilidade que substitui a duração dos quadros medidos em `rdc_sent` e `phy_rx` por $T_{\text{ac}} = 27{,}43$ ms (24 B de *payload* puro) ou $49{,}14$ ms (hipótese de enquadramento de 43 B herdada do quadro Contiki/802.15.4). Nos modos *Always-On* (B_ON, C2), o tempo ligado total é conservado; nos modos com *duty cycling* (B, C1), o tempo extra sai do *sleep*. Como `ADR_DECODE` filtra quadros unicast de terceiros em hardware no CC2420 e o trem de *strobes* de 250 kbps não é replicado em B (`1` quadro acústico por `rdc_sent`), os valores de B e C1 representam limites inferiores conservadores frente a *overhearing*/*strobing* acústico.

| Config. | Int. | E. 5 Sens. Energest (J) | E. 5 Sens. Ac. 24 B (J) | E. 5 Sens. Ac. 43 B (J) | $E_{\text{TX}}$ Energest (J) | $E_{\text{TX}}$ Ac. 43 B (J) | E. Rede Energest (J) | E. Rede Ac. 43 B (J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B: UWM1000 + CSMA** | 1 s | 87.64 | 66.89 | 100.58 | 63.09 | 59.48 | 138.63 | 156.43 |
| **B_ON: UWM1000 + CSMA-On** | 1 s | 459.78 | 494.75 | 524.19 | 3.56 | 106.62 | 552.13 | 650.82 |
| **C1: UWM1000 + ALOHA-RDC** | 1 s | 57.04 | 77.55 | 100.01 | 7.79 | 47.49 | 67.54 | 115.96 |
| **C2: UWM1000 + ALOHA-On** | 1 s | 461.60 | 503.28 | 540.26 | 8.06 | 133.90 | 554.26 | 669.23 |
| **B: UWM1000 + CSMA** | 2 s | 88.69 | 69.20 | 104.66 | 64.01 | 61.84 | 136.80 | 155.34 |
| **B_ON: UWM1000 + CSMA-On** | 2 s | 459.33 | 487.77 | 511.70 | 2.87 | 86.67 | 551.34 | 627.21 |
| **C1: UWM1000 + ALOHA-RDC** | 2 s | 57.99 | 76.68 | 98.58 | 8.90 | 45.90 | 68.46 | 115.68 |
| **C2: UWM1000 + ALOHA-On** | 2 s | 460.57 | 487.61 | 511.94 | 5.89 | 88.08 | 552.83 | 627.96 |
| **B: UWM1000 + CSMA** | 4 s | 78.79 | 61.83 | 93.38 | 56.59 | 55.24 | 113.61 | 130.31 |
| **B_ON: UWM1000 + CSMA-On** | 4 s | 458.43 | 472.83 | 484.96 | 1.45 | 43.89 | 550.09 | 588.46 |
| **C1: UWM1000 + ALOHA-RDC** | 4 s | 58.07 | 78.35 | 101.60 | 9.01 | 48.71 | 68.50 | 117.49 |
| **C2: UWM1000 + ALOHA-On** | 4 s | 459.88 | 473.20 | 485.75 | 4.04 | 45.43 | 551.83 | 589.54 |
| **B: UWM1000 + CSMA** | 8 s | 40.83 | 33.42 | 48.68 | 26.57 | 26.42 | 58.17 | 67.40 |
| **B_ON: UWM1000 + CSMA-On** | 8 s | 457.98 | 465.41 | 471.66 | 0.74 | 22.63 | 549.47 | 569.26 |
| **C1: UWM1000 + ALOHA-RDC** | 8 s | 57.29 | 77.80 | 100.45 | 8.04 | 47.69 | 67.74 | 116.35 |
| **C2: UWM1000 + ALOHA-On** | 8 s | 459.36 | 465.90 | 472.68 | 3.22 | 24.53 | 551.09 | 570.48 |
| **B: UWM1000 + CSMA** | 30 s | 47.79 | 40.79 | 52.94 | 22.24 | 20.97 | 64.39 | 70.47 |
| **B_ON: UWM1000 + CSMA-On** | 30 s | 1245.37 | 1251.15 | 1256.02 | 0.57 | 17.61 | 1494.48 | 1509.47 |
| **C1: UWM1000 + ALOHA-RDC** | 30 s | 150.61 | 198.63 | 249.33 | 15.88 | 107.78 | 178.66 | 292.19 |
| **C2: UWM1000 + ALOHA-On** | 30 s | 1247.25 | 1252.03 | 1257.88 | 4.17 | 21.19 | 1496.78 | 1511.63 |

## Tabela 5 — Monitoramento por Nó (`Sink, N5, N4, N3, N2, N1`) em 8 s: Energia Total (J), Potência (mW) e PDR (%)

| Nó | Papel | A: Z1 E (J) | B: CSMA E (J) / PDR | B_ON: CSMA-On E (J) / PDR | C1: ALOHA-RDC E (J) / PDR | C2: ALOHA-On E (J) / PDR |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nó 1** | Sink (Borda do Tanque) | 0.766 | 17.34 / — | 91.49 / — | 10.45 / — | 91.74 / — |
| **Nó 6** | N5 (1 salto - Relay) | 0.491 | 11.08 / 100.0% | 91.67 / 100.0% | 10.66 / 36.0% | 91.98 / 100.0% |
| **Nó 5** | N4 (1 salto - Relay) | 0.490 | 11.41 / 100.0% | 91.63 / 100.0% | 10.93 / 17.3% | 91.75 / 100.0% |
| **Nó 4** | N3 (2 saltos) | 0.405 | 9.49 / 100.0% | 91.60 / 100.0% | 12.38 / 2.7% | 91.87 / 100.0% |
| **Nó 3** | N2 (2 saltos) | 0.187 | 4.55 / 100.0% | 91.54 / 100.0% | 11.17 / 5.3% | 92.02 / 100.0% |
| **Nó 2** | N1 (3 saltos) | 0.170 | 4.29 / 100.0% | 91.54 / 100.0% | 12.15 / 0.0% | 91.74 / 98.7% |

## Tabela 6 — Modelo Analítico Canônico do Pure ALOHA ($P_{\text{col}} = 1 - e^{-2G}$, $G = \lambda T$): 250 kbps vs. 7 kbps, Mesmo Tamanho de Quadro

- $\lambda_0 = (5/I) \cdot \bar h$ com $\bar h = 1.80$ (carga inicial ofertada de dados, excluindo retransmissões, *beacons* e ACKs); $\lambda_{\text{ar}} = (5/I) \cdot (N_{\text{rdc\_sent}}/N_{\text{TX}})$ medido nos 5 sensores em C2, capturando **todos os envios L2 efetivamente irradiados no ar** (dados, encaminhamentos, retransmissões e *beacons* de roteamento do Collect, excluindo bloqueios locais `rdc_blk`, falhas `phy_err`, ACKs e *beacons* do Sink).
- Hipóteses: (i) domínio de colisão único, sem captura; (ii) chegadas aproximadas por Poisson; (iii) ACKs fora de $\lambda$ (e *beacons* fora de $\lambda_0$, mas refletidos em $\lambda_{\text{ar}}$ via `rdc_sent`); (iv) 43 B representa hipótese analítica de enquadramento (ao lado do *payload* puro de 24 B). Forma canônica $2T$ (sem somar $\tau_p$).

| Int. | $\lambda_0$ (quadros/s) | $P_{\text{col}}$ 24 B @ 250 kbps (0,768 ms) | $P_{\text{col}}$ 24 B @ 7 kbps (27,43 ms) | $P_{\text{col}}$ 43 B @ 250 kbps (1,376 ms) | $P_{\text{col}}$ 43 B @ 7 kbps (49,14 ms) | $\lambda_{\text{ar}}$ (quadros/s) | **$P_{\text{col}}$ 43 B @ 7 kbps c/ $\lambda_{\text{ar}}$** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1 s** | 9.00 | 1.37% | 39.0% | 2.45% | 58.7% | 11.47 | **67.6%** |
| **2 s** | 4.50 | 0.69% | 21.9% | 1.23% | 35.7% | 7.47 | **52.0%** |
| **4 s** | 2.25 | 0.35% | 11.6% | 0.62% | 19.8% | 3.85 | **31.5%** |
| **8 s** | 1.12 | 0.17% | 6.0% | 0.31% | 10.5% | 2.08 | **18.5%** |
| **30 s** | 0.30 | 0.05% | 1.6% | 0.08% | 2.9% | 0.65 | **6.2%** |

## Tabela 7 — Comparativo Nó a Nó em 30 s: UWM1000 (CSMA) vs. EvoLogics S2C R 42/65 (Contrafactual e Guilherme 2024)

| Nó | Papel | UWM1000 (W) | S2C Contraf. Standby (W) | S2C Contraf. Listen (W) | Guilherme (2024) Publicado (W) | Econ. vs. Standby / Listen |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nó 1** | Sink / Clusterhead | **0.050 ± 0.007** | 0.098 | 0.236 | 0.82 ± 0.51 | **49.0% / 78.8%** |
| **Nó 2** | N1 (3 saltos) | **0.020 ± 0.001** | 0.025 | 0.166 | 0.32 ± 0.25 | **23.0% / 88.2%** |
| **Nó 3** | N2 (2 saltos) | **0.021 ± 0.001** | 0.028 | 0.169 | 0.34 ± 0.27 | **25.3% / 87.8%** |
| **Nó 4** | N3 (2 saltos) | **0.030 ± 0.003** | 0.051 | 0.191 | 0.30 ± 0.23 | **40.8% / 84.1%** |
| **Nó 5** | N4 (1 salto - Relay) | **0.038 ± 0.004** | 0.069 | 0.208 | 0.29 ± 0.22 | **45.4% / 82.0%** |
| **Nó 6** | N5 (1 salto - Relay) | **0.036 ± 0.005** | 0.064 | 0.203 | 0.34 ± 0.25 | **43.7% / 82.3%** |

## Tabela 8 — Projeção Teórica em Escala de Horas (LiFePO4 12 V / 10 Ah, DoD 80% = 345,6 kJ/nó): Modelo Primário Energest vs. Ajustado 7 kbps (43 B)

- **Sem dupla contagem em ambos os modelos:** $E_{\text{dia}} = P_{\text{sleep}}(86400 - t_{\text{ativo}}) + P_{\text{bg,RDC}}\, t_{\text{ativo}} + N_{\text{pkt/dia}}\, e_{\text{marg}}$, calibrados entre 30 s e 8 s ($P(I) = P_{\text{bg}} + r(I)\, e_{\text{marg}}$).
- **Modelo Primário Energest (Config. B):** $P_{\text{bg,RDC}} = 14.73$ mW/nó, $e_{\text{marg}} = 424.8$ mJ/pkt (rede) e $e_{\text{marg,N4}} = 125.1$ mJ/pkt.
- **Modelo Ajustado Acústico 7 kbps / 43 B (Config. B):** $P_{\text{bg,RDC,ac}} = 14.22$ mW/nó, $e_{\text{marg,ac}} = 533.7$ mJ/pkt (rede) e $e_{\text{marg,N4,ac}} = 142.2$ mJ/pkt. A janela ativa de 10 s/ciclo no modo *Sleep* programado é uma **hipótese projetada de implementação futura** (não validada experimentalmente).

| Int. | Pkts/Dia | CSMA Sleep Energest (Méd. / N4) | CSMA Sleep Ac. 7 kbps (Méd. / N4) | CSMA RDC 24 h (Energest / Ac. 7 kbps) | ALOHA-RDC (Energest / Ac. 7 kbps) | ALOHA Always-On (Energest / Ac.) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1h** | 120 | **491 / 488 d** | **490 / 487 d** | 269 / 278 d | 44.6 / 27.6 d | **5.3 / 5.3 d** |
| **2h** | 60 | **496 / 494 d** | **495 / 493 d** | 270 / 280 d | 44.6 / 27.6 d | **5.3 / 5.3 d** |
| **4h** | 30 | **498 / 497 d** | **497 / 497 d** | 271 / 280 d | 44.6 / 27.6 d | **5.3 / 5.3 d** |
| **8h** | 15 | **499 / 498 d** | **499 / 498 d** | 271 / 281 d | 44.6 / 27.6 d | **5.3 / 5.3 d** |

