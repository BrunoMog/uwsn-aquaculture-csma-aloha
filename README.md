# UWSN para Monitoramento da Qualidade da Água em Piscicultura — CSMA vs. Pure ALOHA (IF747)

Projeto desenvolvido para a disciplina **IF747 — Tópicos Avançados de Redes de Computadores** (Centro de Informática — CIn/UFPE).

- **Autor:** Bruno Antonio dos Santos Bezerra (`basb@cin.ufpe.br`)
- **Plataforma emulada:** Zolertia Z1 (MSP430F2617 + CC2420) no **Contiki OS 3.0** (commit base `32b5b17`) / **Cooja MRM**
- **Drivers ALOHA auditados:** derivados de [`KilnerJhow/contiki-aloha`](https://github.com/KilnerJhow/contiki-aloha) (commit `8519888`), corrigidos para `MAC_TX_COLLISION` e `RADIO_TX_MODE_SEND_ON_CCA=0` (`STXON`)
- **Modem acústico modelado:** **LinkQuest SoundLink UWM1000** (*Shallow Water, Super Low Power*, 2,0 W TX / 0,75 W RX / 8 mW Sleep, 7 kbps útil)
- **Escala experimental:** **120 simulações multi-semente validadas estritamente** ($n = 5$ sementes independentes propagadas ao PRNG do firmware via `SIM_SEED`, com *snapshots* finais `[SENSOR FINAL]`/`[SINK FINAL]` sem truncamento do último pacote) + avaliação **pareada exata** da referência **A** sobre os mesmos traços de **B**.

---

## Visão Geral e Principais Resultados

Todos os cinco nós sensores (`N1..N5`) geram leituras sintéticas de 5 variáveis de qualidade da água para tilápia-do-Nilo (temperatura, pH, turbidez, clorofila-*a* e fDOM/CDOM) em um pacote unificado de **24 bytes**, encaminhado até o *Sink* em topologia *multi-hop* de até 3 saltos no modelo **Cooja MRM** ($f_{\text{eq}} = 7135{,}0\text{ MHz} \leftrightarrow \lambda = 4{,}20\text{ cm}$ com 4 paredes refletoras).

### Matriz Experimental Controlada ($n = 5$ sementes, intervalos de 1 s, 2 s, 4 s, 8 s e 30 s)

| Cód. | Configuração | Perfil Energético | MAC / RDC | CCA | $E_{\text{rede}}$ 6 Nós em 8 s (J) | $E_{\text{rede}}$ 7 kbps 43 B (J) | PDR em 8 s (%) | $J_{\text{PDR}}$ (8 s) | Autonomia DoD 80% (N4) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A*** | Ref. Nativa Z1 (Pareada) | Z1/CC2420 (62,6 / 67,7 mW) | CSMA / ContikiMAC 8 Hz | Sim | **2,60 ± 0,18** | — | 100,00 ± 0,00 | 1,000 | — |
| **B** | UWM1000 + CSMA | LinkQuest UWM1000 (2,0 / 0,75 W) | CSMA / ContikiMAC 8 Hz | Sim | **60,38 ± 3,86** | **68,85** | **100,00 ± 0,00** | **1,000** | **487–498 d** *(Sleep 8 mW)* |
| **B\_ON** | Controle CSMA-On | LinkQuest UWM1000 (2,0 / 0,75 W) | CSMA / NullRDC AutoACK | Sim | **549,34 ± 0,04** | 569,09 | 100,00 ± 0,00 | 1,000 | 5,3 d |
| **C1** | ALOHA-RDC 10% | LinkQuest UWM1000 (2,0 / 0,75 W) | Pure ALOHA / AlohaRDC | Não | **67,55 ± 1,64** | **115,16** | **10,13 ± 3,21** | **0,505** | 44,5 d *(inoperante)* |
| **C2** | ALOHA Always-On | LinkQuest UWM1000 (2,0 / 0,75 W) | Pure ALOHA / Always-On | Não | **551,12 ± 0,32** | 572,14 | 98,13 ± 3,48 | 0,996 | **5,3 d** |
| **REF** | Superfície RF | Z1/CC2420 (1 salto, 2,4 GHz) | CSMA / ContikiMAC 8 Hz | Sim | **1,31 ± 0,09** | — | 100,00 ± 0,00 | 1,000 | — |

*\*A é avaliada semente a semente diretamente sobre os mesmos traços `energest` e registros de pacotes de B (pareamento exato sem deriva MSP430).*

### Destaques
- **Impacto do Hardware (`A × B` pareado):** modelar o modem acústico UWM1000 eleva $E_{\text{rede}}$ em **22,3× a 25,3×** (**22,4× a 25,8×** em $E_{\text{5sens}}$) frente ao Z1/CC2420 nativo com PDR e saltos estritamente idênticos e $\text{Lat}(B) = \text{Lat}(A) + \bar{h} \cdot 43{,}50\text{ ms}$.
- **Dilema do Pure ALOHA (`B × C1 × C2`):** `ALOHA-RDC 10%` colapsa por surdez do receptor sem *strobe* (`10,1%` PDR em 8 s, `68,5` tentativas L2/pkt entregue) gastando **mais** energia total que `CSMA/ContikiMAC` (`67,55 J` vs. `60,38 J`; `115,16 J` vs. `68,85 J` sob ajuste 7 kbps); já `ALOHA Always-On` explode $E_{\text{rede}}$ para **551,12 J em 8 s (9,1× B)** e **1496,37 J em 30 s (24,0× B)**, reduzindo a autonomia útil (LiFePO₄ 12 V / 10 Ah, DoD 80%) para **5,3 dias**.
- **Verificação física de CCA e modelo canônico $2T$ a 7 kbps:** a instrumentação física de RDC comprova `cca_busy = 0` em todos os cenários ALOHA; no modelo canônico $P_{\text{col}} = 1 - e^{-2\lambda T}$ com mesmo tamanho de quadro (43 B) em `1 s`, $P_{\text{col}}$ salta de **2,45%** (250 kbps) para **58,7%** sob carga inicial $\lambda_0$ (**68,1%** sob carga efetiva $\lambda_{\text{eff}}$; para 24 B: `1,37%` → `39,0%`).
- **Comparativo com Guilherme (2024) e autonomia sem dupla contagem:** em `30 s`, o LinkQuest UWM1000 reduz contrafactualmente $E_{\text{5sens}}$ em **38,2%–55,4%** vs. EvoLogics S2C R 42/65 (*Standby*) e **68,1%–84,9%** (*Listen*). Na projeção horária sem dupla contagem ($P_{\text{bg,RDC}} = 12{,}50\text{ mW/nó}$, $e_{\text{marg}} = 465{,}1\text{ mJ/pkt}$), `CSMA ContikiMAC 24 h` atinge **315–320 dias** e `CSMA + Sleep 8 mW` alcança **487–499 dias**.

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
│       ├── nullrdc.c                        # NullRDC com contadores físicos RDC
│       ├── mac-stats.c / mac-stats.h        # Contadores MAC + físicos RDC separados
│       └── contikimac/
│           ├── contikimac.c                 # ContikiMAC com contadores físicos RDC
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
    │   ├── analisar_metricas.py             # Parser [FINAL]/RDC, ajuste 7 kbps, 2T, autonomia
    │   └── gerar_graficos_e_tabelas.py      # Gera tabelas MD/CSV/JSON e 8 gráficos IEEE
    └── resultados/
        ├── TABELAS_RESULTADOS_MRM.md        # 10 tabelas consolidadas (média ± DP, n = 5)
        ├── metricas_consolidadas.csv        # Base tabular completa (39 colunas)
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
# 1. Aplicar os 11 arquivos MAC/RDC (Pure ALOHA + mac-stats + contadores RDC) no Contiki 3.0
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
