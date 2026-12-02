# UWSN para Monitoramento da Qualidade da Água em Piscicultura — CSMA vs. Pure ALOHA (IF747)

Projeto desenvolvido para a disciplina **IF747 — Tópicos Avançados de Redes de Computadores** (Centro de Informática — CIn/UFPE).

- **Autor:** Bruno Antonio dos Santos Bezerra (`basb@cin.ufpe.br`)
- **Plataforma emulada:** Zolertia Z1 (MSP430F2617 + CC2420) no **Contiki OS 3.0 / Cooja MRM**
- **Modem acústico modelado:** **LinkQuest SoundLink UWM1000** (*Shallow Water, Super Low Power*, 2,0 W TX / 0,75 W RX / 8 mW Sleep, 7 kbps útil)
- **Escala experimental:** **145 simulações multi-semente** ($n = 5$ sementes independentes) separando de forma controlada o efeito do **perfil energético do hardware**, do **protocolo MAC (CSMA vs. Pure ALOHA)** e do **ciclo de trabalho do rádio (RDC vs. Always-On)**.

---

## Visão Geral e Principais Resultados

Todos os cinco nós sensores (`N1..N5`) geram leituras sintéticas de 5 variáveis de qualidade da água para tilápia-do-Nilo (temperatura, pH, turbidez, clorofila-*a* e fDOM/CDOM) em um pacote unificado de **24 bytes**, encaminhado até o *Sink* em topologia *multi-hop* de até 3 saltos no modelo **Cooja MRM** ($f_{\text{eq}} = 7135{,}0\text{ MHz} \leftrightarrow \lambda = 4{,}20\text{ cm}$ com 4 paredes refletoras).

### Matriz Experimental Controlada ($n = 5$ sementes, intervalos de 1 s, 2 s, 4 s, 8 s e 30 s)

| Cód. | Configuração | Perfil Energético | MAC / RDC | CCA | E. Total 6 Nós em 8 s (J) | PDR em 8 s (%) | $J_{\text{PDR}}$ (8 s) | Autonomia DoD 80% (N4) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **A** | Ref. Nativa Z1 | Z1/CC2420 (62,6 / 67,7 mW) | CSMA / ContikiMAC 8 Hz | Sim | **2,58 ± 0,14** | 98,75 ± 1,53 | 1,000 | — |
| **B** | UWM1000 + CSMA | LinkQuest UWM1000 (2,0 / 0,75 W) | CSMA / ContikiMAC 8 Hz | Sim | **60,88 ± 5,03** | **99,50 ± 1,12** | **1,000** | **481–497 d** *(Sleep 8 mW)* |
| **B\_ON** | Controle CSMA-On | LinkQuest UWM1000 (2,0 / 0,75 W) | CSMA / NullRDC AutoACK | Sim | **541,90 ± 0,25** | 100,00 ± 0,00 | 1,000 | 5,3 d |
| **C1** | ALOHA-RDC 10% | LinkQuest UWM1000 (2,0 / 0,75 W) | Pure ALOHA / AlohaRDC | Não | **67,24 ± 1,26** | **12,00 ± 1,90** | **0,466** | 43,6 d *(inoperante)* |
| **C2** | ALOHA Always-On | LinkQuest UWM1000 (2,0 / 0,75 W) | Pure ALOHA / Always-On | Não | **543,55 ± 0,20** | 100,00 ± 0,00 | 1,000 | **5,3 d** |
| **REF** | Superfície RF | Z1/CC2420 (1 salto, 2,4 GHz) | CSMA / ContikiMAC 8 Hz | Sim | **1,30 ± 0,11** | 100,00 ± 0,00 | 1,000 | — |

### Destaques
- **Impacto do Hardware (`A × B`):** modelar o modem acústico UWM1000 eleva a energia total dos 6 nós em **22,1× a 25,8×** frente ao Z1/CC2420 nativo sem alterar a PDR.
- **Dilema do Pure ALOHA (`B × C1 × C2`):** `ALOHA-RDC 10%` colapsa por surdez do receptor sem *strobe* (`12,0%` PDR em 8 s, `52,5` tentativas L2 por pacote entregue) gastando **mais** energia total que `CSMA/ContikiMAC`; já `ALOHA Always-On` explode a energia total para **543,6 J em 8 s (8,9× B)** e **1490,1 J em 30 s (22,6× B)**, reduzindo a autonomia útil (LiFePO₄ 12 V / 10 Ah, DoD 80%) para **5,3 dias**.
- **Vulnerabilidade em 7 kbps:** o modelo analítico Pure ALOHA ($1 - e^{-2G}$) demonstra que, na taxa real de 7 kbps do UWM1000 + propagação acústica, a probabilidade de colisão por tentativa em `1 s` salta de **2,45%** (250 kbps emulados) para **54,3%**.
- **Comparativo com Guilherme (2024):** em `30 s`, o perfil do LinkQuest UWM1000 reduz contrafactualmente o consumo em **40,1%–55,5%** vs. EvoLogics S2C R 42/65 (*Standby*) e **68,0%–84,3%** (*Listen*).

---

## Estrutura do Repositório

```text
.
├── doc.tex / doc.pdf                        # Artigo final em padrão IEEE (10 páginas)
├── apresentacao.tex / apresentacao.pdf      # Apresentação Beamer Metropolis 16:9 (12 slides)
├── iniciar_cooja.sh                         # Auxiliar para abrir a GUI do Cooja
├── contiki_patches/core/net/mac/            # Drivers Pure ALOHA corrigidos + mac-stats L2
│   ├── aloha.c / aloha.h                    # Pure ALOHA (correção MAC_TX_COLLISION + stats)
│   ├── csma.c                               # CSMA original com contadores simétricos L2
│   ├── mac-stats.c / mac-stats.h            # Contadores L2 (req/att/ok/noack/col/rex/drop)
│   └── contikimac/
│       ├── contikimac-for-aloha-rdc.c/.h    # AlohaRDC 10% com CCA de hardware desativado
│       └── contikimac-for-aloha-radio-always-on.c/.h  # AlohaAlwaysOn sem CCA de hardware
└── simulacao/
    ├── water_packet.h                       # Estrutura compactada de 24 bytes
    ├── projeto_sensor.c / projeto_sink.c    # Firmwares Zolertia Z1 (Rime collect + energest)
    ├── Makefile                             # Builds isolados (MAC_MODE / MODEM_MODE)
    ├── LinkQuest_UWM1000_Datasheet.pdf      # Datasheet oficial do modem acústico
    ├── tanque_piscicultura.csc              # Cenário Cooja MRM subaquático (150 s)
    ├── tanque_piscicultura_30s.csc          # Cenário Cooja MRM subaquático (360 s)
    ├── tanque_piscicultura_superficie.csc   # Cenário referência aérea RF 2,4 GHz (150 s)
    ├── scripts/
    │   ├── aplicar_patches_contiki.sh       # Aplica contiki_patches/ sobre o Contiki 3.0
    │   ├── executar_multiseed.sh            # Automação paralela das 145 simulações + auditoria
    │   ├── analisar_metricas.py             # Parser Energest/MAC, Jain, modelo 7 kbps, autonomia
    │   └── gerar_graficos_e_tabelas.py      # Gera tabelas MD/CSV/JSON e 8 gráficos IEEE
    └── resultados/
        ├── TABELAS_RESULTADOS_MRM.md        # 8 tabelas consolidadas (média ± DP, n = 5)
        ├── metricas_consolidadas.csv        # Base tabular completa
        ├── metricas_multiseed_*.json        # Resumos estatísticos por cenário e intervalo
        ├── graficos/                        # 8 figuras vetoriais (PDF + PNG 300 DPI)
        └── seeds/                           # 145 logs brutos auditados do Cooja MRM
```

---

## Como Reproduzir

### Pré-requisitos
- **Contiki OS 3.0** clonado em `./contiki` (com `tools/cooja/dist/cooja.jar` compilado via `ant jar`).
- **Toolchain `msp430-gcc`** no `PATH` (para compilação `TARGET=z1`).
- **Java JDK** (para o Cooja) e **Python 3 + `matplotlib`** (ou `uv`).
- **TeX Live (`pdflatex`)** para compilar `doc.tex` e `apresentacao.tex`.

### Passo a passo

```bash
# 1. Aplicar os drivers Pure ALOHA corrigidos e contadores L2 no Contiki 3.0
./simulacao/scripts/aplicar_patches_contiki.sh ./contiki/core/net/mac

# 2. Executar a bateria completa de 145 simulações multi-semente (12 workers)
./simulacao/scripts/executar_multiseed.sh

# 3. Processar os 145 logs e regenerar tabelas e os 8 gráficos IEEE
python3 ./simulacao/scripts/gerar_graficos_e_tabelas.py

# 4. Compilar o artigo IEEE e os slides (2 passagens)
pdflatex doc.tex && pdflatex doc.tex
pdflatex apresentacao.tex && pdflatex apresentacao.tex
```

### Compilação individual de um firmware específico

```bash
cd simulacao
# Exemplo: LinkQuest UWM1000 + Pure ALOHA Always-On em 8 s
make MAC_MODE=ALOHA_ON MODEM_MODE=UWM1000 SEND_INTERVAL_SEC=8 TARGET=z1 projeto_sensor.z1
```

Valores aceitos em `MAC_MODE`: `CSMA` (padrão), `CSMA_ON`, `ALOHA_RDC`, `ALOHA_ON`.  
Valores aceitos em `MODEM_MODE`: `UWM1000` (padrão), `AIR`.
