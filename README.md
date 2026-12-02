# UWSN para Monitoramento da Qualidade da Água em Piscicultura — CSMA vs. Pure ALOHA (IF747)

Projeto desenvolvido para a disciplina **IF747 — Tópicos Avançados de Redes de Computadores** (Centro de Informática — CIn/UFPE).

- **Autor:** Bruno Antonio dos Santos Bezerra (`basb@cin.ufpe.br`)
- **Plataforma emulada:** Zolertia Z1 (MSP430F2617 + CC2420) no **Contiki OS 3.0** (commit base `32b5b17`) / **Cooja MRM**
- **Drivers ALOHA auditados:** derivados de [`KilnerJhow/contiki-aloha`](https://github.com/KilnerJhow/contiki-aloha) (commit `8519888`), corrigidos para `MAC_TX_COLLISION`, `RADIO_TX_MODE_SEND_ON_CCA=0` (`STXON`) e contadores físicos harmonizados
- **Modem acústico modelado:** **LinkQuest SoundLink UWM1000** (*Shallow Water, Super Low Power*, 2,0 W TX / 0,75 W RX / 8 mW Sleep, 7 kbps útil)
- **Escala experimental:** **120 simulações multi-semente validadas estritamente** (*n* = 5 sementes independentes propagadas ao PRNG do firmware via `SIM_SEED`, com *snapshots* finais `[SENSOR FINAL]`/`[SINK FINAL]` sem truncamento e invariantes físicos `phy_calls = phy_ok + phy_err` e `phy_rx >= mac_rx` verificados em 120/120 logs) + transformação **pareada exata** da referência **A** sobre os traços de **B**.

---

## Visão Geral e Principais Resultados

Todos os cinco nós sensores (`N1..N5`) geram leituras sintéticas de 5 variáveis de qualidade da água para tilápia-do-Nilo (temperatura, pH, turbidez, clorofila-*a* e fDOM/CDOM) em um pacote unificado de **24 bytes**, encaminhado até o *Sink* em topologia *multi-hop* de até 3 saltos no modelo **Cooja MRM** (*f*<sub>eq</sub> = 7135,0 MHz ↔ λ = 4,20 cm, com 4 paredes refletoras).

### Matriz Experimental Controlada (*n* = 5 sementes; intervalos de 1 s, 2 s, 4 s, 8 s e 30 s)

| Cód. | Configuração | Perfil Energético | MAC / RDC | CCA | E<sub>rede</sub> 6 Nós em 8 s (J) | Sensib. 7 kbps 43 B (J) | PDR em 8 s (%) | J<sub>PDR</sub> (8 s) | Autonomia DoD 80% N4 (En. / 7 kbps) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A¹** | Ref. Nativa Z1 (Pareada) | Z1/CC2420 (62,6 / 67,7 mW) | CSMA / ContikiMAC 8 Hz | Sim | **2,51 ± 0,21** | — | 100,00 ± 0,00 | 1,000 | — |
| **B** | UWM1000 + CSMA | LinkQuest UWM1000 (2,0 / 0,75 W) | CSMA / ContikiMAC 8 Hz | Sim | **58,17 ± 4,51** | **67,40** | **100,00 ± 0,00** | **1,000** | **488–498 / 487–498 d** *(Sleep²)* |
| **B_ON** | Controle CSMA-On | LinkQuest UWM1000 (2,0 / 0,75 W) | CSMA / NullRDC AutoACK | Sim | **549,47 ± 0,04** | 569,26 | 100,00 ± 0,00 | 1,000 | 5,3 / 5,3 d |
| **C1** | ALOHA-RDC 10% | LinkQuest UWM1000 (2,0 / 0,75 W) | Pure ALOHA / AlohaRDC | Não | **67,74 ± 1,64** | **116,35** | **12,27 ± 3,70** | **0,421** | 44,6 / 27,6 d *(inoperante)* |
| **C2** | ALOHA Always-On | LinkQuest UWM1000 (2,0 / 0,75 W) | Pure ALOHA / Always-On | Não | **551,09 ± 0,75** | 570,48 | 99,73 ± 0,60 | 1,000 | **5,3 / 5,3 d** |
| **REF** | Superfície RF | Z1/CC2420 (1 salto, 2,4 GHz) | CSMA / ContikiMAC 8 Hz | Sim | **1,37 ± 0,14** | — | 100,00 ± 0,00 | 1,000 | — |

> **A¹:** avaliada semente a semente diretamente sobre os mesmos traços `energest` e registros de pacotes de **B** (pareamento exato sem deriva MSP430).  
> **Sleep²:** janela ativa de 10 s/ciclo em *Sleep Mode* de 8 mW (hipótese projetada de implementação futura; em `ContikiMAC 24 h` contínuo: **269–271 d** sob `Energest` e **278–281 d** no ajuste a 7 kbps).

### Destaques
- **Impacto do Hardware (`A × B` pareado):** modelar o modem acústico UWM1000 eleva *E*<sub>rede</sub> em **22,3× a 25,1×** (**22,3× a 25,6×** em *E*<sub>5sens</sub>) frente ao Z1/CC2420 nativo sobre exatamente os mesmos traços de rede, com Lat(*B*) = Lat(*A*) + *h*<sub>méd</sub> · 43,50 ms.
- **Dilema do Pure ALOHA (`B × C1 × C2`):** `ALOHA-RDC 10%` colapsa por surdez do receptor sem *strobe* (`12,3%` PDR em 8 s, `56,4` tentativas L2/pkt entregue) gastando **mais** energia total que `CSMA/ContikiMAC` (`67,74 J` vs. `58,17 J`; `116,35 J` vs. `67,40 J` na aproximação de sensibilidade a 7 kbps); já `ALOHA Always-On` eleva *E*<sub>rede</sub> para **551,09 J em 8 s (9,5× B)** e **1496,78 J em 30 s (23,2× B)**, limitando a autonomia útil (LiFePO₄ 12 V / 10 Ah, DoD 80%) a **5,3 dias**.
- **Contadores físicos harmonizados e modelo canônico 2*T* a 7 kbps:** os 4 drivers RDC registram uniformemente `phy_calls`, `phy_ok` (transmissões efetivamente irradiadas pelo rádio — `RADIO_TX_OK`, incluindo `RADIO_TX_NOACK` em alvos com `RDC_CONF_HARDWARE_ACK`, desativado no Z1), `phy_err`, `rdc_sent`, `rdc_blk`, `cca_busy`, `air_noack`, `phy_rx` e `mac_rx`, confirmando `cca_busy = 0` e `phy_err = 0` nos modos ALOHA. No modelo canônico *P*<sub>col</sub> = 1 − *e*<sup>−2λ<i>T</i></sup> em `1 s`, *P*<sub>col</sub> sobe de `1,37%` (250 kbps) para **39,0%** (7 kbps) para 24 B de *payload* puro, e de **2,45%** para **58,7%** sob carga inicial de dados λ<sub>0</sub> (**67,6%** sob carga total irradiada pelos sensores λ<sub>ar</sub> via `rdc_sent`, que inclui dados, encaminhamentos, retransmissões e *beacons* do `collect`, excluindo `rdc_blk` e ACKs) para a hipótese de enquadramento de 43 B.
- **Comparativo com Guilherme (2024) e autonomia dupla sem dupla contagem:** entre `1 s` e `30 s`, o LinkQuest UWM1000 reduz contrafactualmente *E*<sub>5sens</sub> em **39,1%–55,4%** vs. EvoLogics S2C R 42/65 (*Standby*) e **68,0%–84,6%** (*Listen*). Na projeção horária integrada aos dois modelos (*P*<sub>bg,RDC</sub> = 14,73 mW/nó sob `Energest` e 14,22 mW/nó em 7 kbps), a hipótese de `CSMA + Sleep 8 mW` projeta **488–499 dias** (`Energest`) e **487–499 dias** (7 kbps).

---

## Estrutura do Repositório

```text
.
├── doc.tex / doc.pdf                        # Artigo final em padrão IEEE (11 páginas)
├── apresentacao.tex / apresentacao.pdf      # Apresentação Beamer Metropolis 16:9 (12 slides)
├── iniciar_cooja.sh                         # Auxiliar para abrir a GUI do Cooja
├── contiki_patches/                         # Patches auditados sobre Contiki OS 3.0 (32b5b17)
│   ├── contiki_mac_instrumentation.patch    # Diff unificado (git diff core/net/mac/)
│   └── core/net/mac/                        # 11 arquivos MAC/RDC completos
│       ├── aloha.c / aloha.h                # Pure ALOHA (correção MAC_TX_COLLISION + stats)
│       ├── csma.c                           # CSMA com contadores simétricos L2
│       ├── nullrdc.c                        # NullRDC com contadores físicos harmonizados
│       ├── mac-stats.c / mac-stats.h        # 7 contadores MAC + 9 físicos RDC/rádio
│       └── contikimac/
│           ├── contikimac.c                 # ContikiMAC com contadores físicos harmonizados
│           ├── contikimac-for-aloha-rdc.c/.h
│           └── contikimac-for-aloha-radio-always-on.c/.h
└── simulacao/
    ├── water_packet.h                       # Estrutura compactada de 24 bytes
    ├── projeto_sensor.c / projeto_sink.c    # Firmwares Z1 (SIM_SEED, xorshift32, [FINAL])
    ├── Makefile                             # Builds isolados (MAC_MODE / MODEM_MODE / SIM_SEED)
    ├── LinkQuest_UWM1000_Datasheet.pdf      # Datasheet oficial do modem acústico
    ├── tanque_piscicultura.csc              # Cenário Cooja MRM subaquático (150 s)
    ├── tanque_piscicultura_30s.csc          # Cenário Cooja MRM subaquático (360 s)
    ├── tanque_piscicultura_superficie.csc   # Cenário referência aérea RF 2,4 GHz (150 s)
    ├── scripts/
    │   ├── aplicar_patches_contiki.sh       # Aplica os 11 arquivos em contiki/core/net/mac/
    │   ├── executar_multiseed.sh            # Automação das 120 simulações + validação estrita
    │   ├── analisar_metricas.py             # Parser [FINAL]/RDC, sensib. 7 kbps, 2T, autonomia dupla
    │   └── gerar_graficos_e_tabelas.py      # Gera tabelas MD/CSV/JSON e 8 gráficos IEEE
    └── resultados/
        ├── TABELAS_RESULTADOS_MRM.md        # 10 tabelas consolidadas (média ± DP, n = 5)
        ├── metricas_consolidadas.csv        # Base tabular completa (43 colunas)
        ├── metricas_multiseed_*.json        # Resumos estatísticos por cenário e intervalo
        ├── graficos/                        # 8 figuras vetoriais (PDF + PNG 300 DPI)
        └── seeds/                           # 120 logs brutos auditados do Cooja MRM
```

---

## Como Reproduzir

### Pré-requisitos
- **Contiki OS 3.0** (commit `32b5b17`) clonado em `./contiki` (com `tools/cooja/dist/cooja.jar` compilado via `ant jar`).
- **Toolchain `msp430-gcc`** no `PATH` (para compilação `TARGET=z1`).
- **Java JDK** (para o Cooja) e **Python 3 + `matplotlib`** (ou `uv`).
- **TeX Live (`pdflatex`)** para compilar `doc.tex` e `apresentacao.tex`.

### Passo a passo

```bash
# 1. Aplicar os 11 arquivos MAC/RDC (Pure ALOHA + mac-stats + contadores físicos) no Contiki 3.0
./simulacao/scripts/aplicar_patches_contiki.sh ./contiki/core/net/mac

# 2. Executar a bateria completa de 120 simulações multi-semente (12 workers + verificação estrita)
./simulacao/scripts/executar_multiseed.sh

# 3. Processar os 120 logs (com A pareada a B) e regenerar tabelas e os 8 gráficos IEEE
python3 ./simulacao/scripts/gerar_graficos_e_tabelas.py

# 4. Compilar o artigo IEEE e os slides (2 passagens)
pdflatex doc.tex && pdflatex doc.tex
pdflatex apresentacao.tex && pdflatex apresentacao.tex
```

### Compilação individual de um firmware específico

```bash
cd simulacao
# Exemplo: LinkQuest UWM1000 + Pure ALOHA Always-On em 8 s, semente 123456, 150 s
make MAC_MODE=ALOHA_ON MODEM_MODE=UWM1000 SEND_INTERVAL_SEC=8 SIM_SEED=123456 SIM_DURATION_SEC=150 TARGET=z1 projeto_sensor.z1
```

Valores aceitos em `MAC_MODE`: `CSMA` (padrão), `CSMA_ON`, `ALOHA_RDC`, `ALOHA_ON`.  
Valores aceitos em `MODEM_MODE`: `UWM1000` (padrão), `AIR`.
