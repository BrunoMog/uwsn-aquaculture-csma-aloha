#!/usr/bin/env python3
# /// script
# dependencies = ["matplotlib"]
# ///
"""
Gerador de Tabelas e Graficos Multi-Semente (Padrao IEEE) - UWSN Piscicultura (IF747)
Matriz Experimental (n = 5 sementes = 120 execucoes Cooja MRM; A avaliada pareada sobre os traces de B):
  - A    (AIR_CSMA):          MRM Subaquatico | Ref. Energetica Z1/CC2420 | CSMA + ContikiMAC 8 Hz
  - B    (UWM1000_CSMA):      MRM Subaquatico | LinkQuest UWM1000         | CSMA + ContikiMAC 8 Hz
  - B_ON (UWM1000_CSMA_ON):   MRM Subaquatico | LinkQuest UWM1000         | CSMA + NullRDC Always-On
  - C1   (UWM1000_ALOHA_RDC): MRM Subaquatico | LinkQuest UWM1000         | Pure ALOHA + AlohaRDC 10%
  - C2   (UWM1000_ALOHA_ON):  MRM Subaquatico | LinkQuest UWM1000         | Pure ALOHA + AlohaAlwaysOn
  - REF  (SUP_AIR_CSMA):      MRM RF 2.4 GHz  | Z1/CC2420 (Superficie)    | CSMA + ContikiMAC 8 Hz

Ordem analitica (conforme revisao metodologica):
  1. Energia total da rede (J) e potencia media (W)
  2. Consumo energetico por no (incluindo Sink) e evolucao temporal E(t)
  3. Decomposicao absoluta em Joules (TX, RX/Listen, Sleep, MCU)
  4. PDR, latencia e Indice de Justica de Jain
  5. Estatisticas simetricas L2 MAC/Roteamento e escala analitica 7 kbps vs 250 kbps
  6. E_sucesso (Total, Dinamico, Por Salto)
  7. Referencia de canal (Superficie RF 2,4 GHz), Guilherme (2024) e autonomia 12 V (DoD 80%)
"""

import os
import sys
import json
import csv
import math

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    uv_bin = "/home/bruno/.local/bin/uv"
    if not os.path.exists(uv_bin):
        uv_bin = "uv"
    os.execvp(uv_bin, [uv_bin, "run", "--offline", "--with", "matplotlib", "python3", __file__] + sys.argv[1:])

from analisar_metricas import (
    parse_log,
    aggregate_runs,
    extract_time_series,
    compute_pure_aloha_7kbps_model,
    compute_hours_projection,
    NODE_LABELS,
    GUILHERME_PUBLISHED,
    UWM1000_ACOUSTIC_DELAY_PER_HOP_MS,
)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SIM_DIR = os.path.dirname(SCRIPT_DIR)
RESULTS_DIR = os.path.join(SIM_DIR, "resultados")
SEEDS_DIR = os.path.join(RESULTS_DIR, "seeds")
PLOTS_DIR = os.path.join(RESULTS_DIR, "graficos")

INTERVALS_SUB = [1, 2, 4, 8, 30]
INTERVALS_CORE = [1, 2, 4, 8]
SEEDS = [123456, 234567, 345678, 456789, 567890]

CONFIG_META = {
    "AIR_CSMA": {
        "code": "A",
        "short": "A: Z1/CC2420 + CSMA",
        "label": "A: Ref. Z1/CC2420 + CSMA/ContikiMAC",
        "color": "#7f7f7f",
        "marker": "s",
        "ls": "--",
        "intervals": INTERVALS_SUB,
        "is_underwater": True,
        "profile": "AIR",
        "src": "UWM1000_CSMA",  # A pareada: mesmos traces Energest/pacotes de B
    },
    "UWM1000_CSMA": {
        "code": "B",
        "short": "B: UWM1000 + CSMA",
        "label": "B: UWM1000 + CSMA/ContikiMAC (8 Hz)",
        "color": "#1f5a99",
        "marker": "o",
        "ls": "-",
        "intervals": INTERVALS_SUB,
        "is_underwater": True,
        "profile": "UWM1000",
    },
    "UWM1000_CSMA_ON": {
        "code": "B_ON",
        "short": "B_ON: UWM1000 + CSMA-On",
        "label": "B_ON: UWM1000 + CSMA Always-On (NullRDC)",
        "color": "#2ca02c",
        "marker": "^",
        "ls": "-.",
        "intervals": INTERVALS_SUB,
        "is_underwater": True,
        "profile": "UWM1000",
    },
    "UWM1000_ALOHA_RDC": {
        "code": "C1",
        "short": "C1: UWM1000 + ALOHA-RDC",
        "label": "C1: UWM1000 + Pure ALOHA-RDC (10%)",
        "color": "#d62728",
        "marker": "D",
        "ls": ":",
        "intervals": INTERVALS_SUB,
        "is_underwater": True,
        "profile": "UWM1000",
    },
    "UWM1000_ALOHA_ON": {
        "code": "C2",
        "short": "C2: UWM1000 + ALOHA-On",
        "label": "C2: UWM1000 + Pure ALOHA Always-On",
        "color": "#ff7f0e",
        "marker": "v",
        "ls": "-",
        "intervals": INTERVALS_SUB,
        "is_underwater": True,
        "profile": "UWM1000",
    },
    "SUP_AIR_CSMA": {
        "code": "REF",
        "short": "Ref: RF 2,4 GHz (1 salto)",
        "label": "Ref. Canal: Superfície RF 2,4 GHz (1 salto)",
        "color": "#9467bd",
        "marker": "P",
        "ls": "--",
        "intervals": INTERVALS_CORE,
        "is_underwater": False,
        "profile": "AIR",
    },
}

SUB_ORDER = ["AIR_CSMA", "UWM1000_CSMA", "UWM1000_CSMA_ON", "UWM1000_ALOHA_RDC", "UWM1000_ALOHA_ON"]
UWM_ORDER = ["UWM1000_CSMA", "UWM1000_CSMA_ON", "UWM1000_ALOHA_RDC", "UWM1000_ALOHA_ON"]


def load_all_multiseed():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(PLOTS_DIR, exist_ok=True)

    all_metrics = {}
    for tag, meta in CONFIG_META.items():
        all_metrics[tag] = {}
        for sec in meta["intervals"]:
            runs = []
            for seed in SEEDS:
                src = meta.get("src", tag)
                lp = os.path.join(SEEDS_DIR, f"sim_{src}_{sec}s_seed{seed}.log")
                if os.path.exists(lp):
                    runs.append(
                        parse_log(
                            lp,
                            is_underwater=meta["is_underwater"],
                            profile_override=meta["profile"],
                            quiet=True,
                        )
                    )
            if runs:
                agg = aggregate_runs(runs)
                all_metrics[tag][sec] = agg
                out_j = os.path.join(RESULTS_DIR, f"metricas_multiseed_{tag}_{sec}s.json")
                with open(out_j, "w") as jf:
                    json.dump(agg, jf, indent=2)

    return all_metrics


def fmt_pm(m, sd, dec=2):
    return f"{m:.{dec}f} ± {sd:.{dec}f}"


def generate_tables(all_metrics, aloha_7k, hours_data):
    md_path = os.path.join(RESULTS_DIR, "TABELAS_RESULTADOS_MRM.md")
    csv_path = os.path.join(RESULTS_DIR, "metricas_consolidadas.csv")
    csv_rows = []
    lines = []

    lines.append("# Resultados Multi-Semente (n = 5, 120 Execuções Cooja MRM) — UWSN Piscicultura (IF747)")
    lines.append("")
    lines.append("- **Replicações independentes:** `n = 5` sementes (`123456, 234567, 345678, 456789, 567890`), média $\\pm$ desvio-padrão amostral.")
    lines.append("- **Dimensões isoladas:** **A × B** isola o perfil energético do modem acústico UWM1000 frente ao CC2420 nativo; **B × C1** compara arquiteturas com *duty cycling* (ContikiMAC vs. ALOHA-RDC 10%); **B_ON × C2** isola puramente CCA/CSMA vs. Pure ALOHA sob rádio *Always-On*.")
    lines.append("- **A pareada:** A (Referência Energética Z1/CC2420) é avaliada semente a semente sobre os **mesmos** traces Energest e registros de pacotes de B, trocando apenas o perfil de potência; PDR, saltos e latência de rádio são idênticos e $\\text{Lat}(B) = \\text{Lat}(A) + h \\cdot 43{,}50$ ms.")
    lines.append("- **Notação:** $E_{\\text{rede}} = E_{\\text{5sens}} + E_{\\text{Sink}}$; $E_{\\text{sucesso,5sens}} = E_{\\text{5sens}}/N_{\\text{RX}}$; $E_{\\text{sucesso,6nós}} = E_{\\text{rede}}/N_{\\text{RX}}$.")
    lines.append("- **Snapshots finais:** contadores de energia/MAC/RDC lidos de `[SENSOR FINAL]`/`[SINK FINAL]` em $t = T_{\\text{sim}} - 3$ s (envios encerrados em $T_{\\text{sim}} - 6$ s).")
    lines.append(f"- **Atraso acústico analítico UWM1000:** `{UWM1000_ACOUSTIC_DELAY_PER_HOP_MS:.2f} ms/salto` (`27,43 ms` serialização 7 kbps + `16,07 ms` propagação em 24,1 m).")
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 1: Energia Total (5 Sensores, Sink e Rede 6 Nos) — Prof. Renato #3
    # -----------------------------------------------------------------------
    lines.append("## Tabela 1 — Energia Total da Rede (5 Sensores, Sink e Total 6 Nós) e Potência Média (Média ± DP, n = 5)")
    lines.append("")
    lines.append("| Config. | Int. | E. 5 Sens. (J) | E. Sink (J) | **E. Total 6 Nós (J)** | Pot. 5 Sens. (W) | Pot. 6 Nós (W) | Duty TX / RX / Sleep (%) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for tag in SUB_ORDER + ["SUP_AIR_CSMA"]:
        meta = CONFIG_META[tag]
        for sec in meta["intervals"]:
            if sec not in all_metrics[tag]:
                continue
            d = all_metrics[tag][sec]
            sd = d["sd"]
            sk = d["sink"]
            lines.append(
                f"| **{meta['short']}** | {sec} s | "
                f"{fmt_pm(d['total_network_energy_J'], sd['total_network_energy_J'], 2)} | "
                f"{fmt_pm(sk['energy_J'], sk['sd']['energy_J'], 2)} | "
                f"**{fmt_pm(d['total_6nodes_energy_J'], sd['total_6nodes_energy_J'], 2)}** | "
                f"{d['mean_network_power_W']:.3f} | {d['total_6nodes_power_W']:.3f} | "
                f"{d['duty_tx_pct']:.2f} / {d['duty_rx_pct']:.2f} / {d['duty_sleep_pct']:.2f} |"
            )
            csv_rows.append({
                "Tag": tag,
                "Codigo": meta["code"],
                "Intervalo": f"{sec}s",
                "n_runs": d["n_runs"],
                "MAC": d["mac"],
                "RDC": d["rdc"],
                "HW_CCA": d["hw_cca"],
                "E_5Sens_J": round(d["total_network_energy_J"], 3),
                "E_5Sens_sd_J": round(sd["total_network_energy_J"], 3),
                "E_Sink_J": round(sk["energy_J"], 3),
                "E_Sink_sd_J": round(sk["sd"]["energy_J"], 3),
                "E_6Nos_J": round(d["total_6nodes_energy_J"], 3),
                "E_6Nos_sd_J": round(sd["total_6nodes_energy_J"], 3),
                "Pot_5Sens_W": round(d["mean_network_power_W"], 4),
                "Pot_6Nos_W": round(d["total_6nodes_power_W"], 4),
                "E_TX_J": round(d["sensor_e_tx_J"], 3),
                "E_RX_J": round(d["sensor_e_rx_J"], 3),
                "E_Sleep_J": round(d["sensor_e_sleep_J"], 3),
                "E_MCU_J": round(d["sensor_e_mcu_J"], 4),
                "Duty_TX_pct": round(d["duty_tx_pct"], 2),
                "Duty_RX_pct": round(d["duty_rx_pct"], 2),
                "Duty_Sleep_pct": round(d["duty_sleep_pct"], 2),
                "Pkts_Orig": round(d["total_tx"], 1),
                "RX_Unicos": round(d["total_rx"], 1),
                "PDR_pct": round(d["pdr_percent"], 2),
                "PDR_sd_pct": round(sd["pdr_percent"], 2),
                "Jain_PDR": round(d["jain_pdr"], 4),
                "Jain_Energy": round(d["jain_energy"], 4),
                "Lat_ms": round(d["mean_latency_ms"], 1),
                "Lat_sd_ms": round(sd["mean_latency_ms"], 1),
                "Lat_Radio_ms": round(d["mean_radio_latency_ms"], 1),
                "Avg_Hops": round(d["avg_hops_delivered"], 2),
                "MAC_Req": round(d["mac_req"], 1),
                "MAC_Att": round(d["mac_att"], 1),
                "MAC_OK": round(d["mac_ok"], 1),
                "MAC_NoACK": round(d["mac_noack"], 1),
                "MAC_Col": round(d["mac_col"], 1),
                "MAC_Rex": round(d["mac_rex"], 1),
                "MAC_Drop": round(d["mac_drop"], 1),
                "L2_per_L7_TX": round(d["l2_per_l7_tx"], 2),
                "L2_per_L7_RX": round(d["l2_per_l7_rx"], 2) if d["total_rx"] > 0 else 0.0,
                "Parent_Changes": round(d["route_parent_changes"], 1),
                "Esuc_Tot_mJ": round(d["e_sucesso_total_mJ"], 1),
                "Esuc_Din_mJ": round(d["e_sucesso_dinamico_mJ"], 1),
                "Esuc_Salto_mJ": round(d["e_sucesso_por_salto_mJ"], 1),
                "Esuc_ComSink_mJ": round(d["e_sucesso_com_sink_mJ"], 1),
                "Esuc_5sens_mJ": round(d["e_sucesso_5sens_mJ"], 1),
                "Esuc_6nos_mJ": round(d["e_sucesso_6nos_mJ"], 1),
                "AirSent_per_L7_TX": round(d["air_sent_per_l7_tx"], 2),
                "RDC_PhyCalls": round(d["rdc_phy_calls"], 1),
                "RDC_PhyOK": round(d["rdc_phy_ok"], 1),
                "RDC_PhyErr": round(d["rdc_phy_err"], 1),
                "RDC_Sent": round(d["rdc_rdc_sent"], 1),
                "RDC_RxBlock": round(d["rdc_rdc_blk"], 1),
                "RDC_CCABusy": round(d["rdc_cca_busy"], 1),
                "RDC_AirNoACK": round(d["rdc_air_noack"], 1),
                "RDC_PhyRX": round(d["rdc_phy_rx"], 1),
                "RDC_MacRX": round(d["rdc_mac_rx"], 1),
                "E_Ac43B_5Sens_J": round(d["acoustic_43B_sensors_J"], 3),
                "E_Ac24B_5Sens_J": round(d["acoustic_24B_sensors_J"], 3),
                "E_Ac43B_6Nos_J": round(d["acoustic_43B_6nodes_J"], 3),
                "Final_Snapshots_Sens": round(d["final_snapshots_sensors"], 2),
                "Final_Snapshot_Sink": round(d["final_snapshot_sink"], 2),
            })
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 2: Decomposicao Absoluta em Joules (5 Sensores) em 1s, 8s e 30s
    # -----------------------------------------------------------------------
    lines.append("## Tabela 2 — Decomposição Absoluta do Custo Energético de Comunicação e Operação (5 Sensores, em Joules)")
    lines.append("")
    lines.append("| Config. | Int. | $E_{\\text{TX}}$ (J) | $E_{\\text{RX/Listen}}$ (J) | $E_{\\text{Sleep}}$ (J) | $E_{\\text{MCU}}$ (J) | **Total 5 Sens. (J)** | Razão vs. A (Z1) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for sec in [1, 8, 30]:
        e_ref_a = all_metrics["AIR_CSMA"][sec]["total_network_energy_J"]
        for tag in SUB_ORDER:
            d = all_metrics[tag][sec]
            ratio = d["total_network_energy_J"] / max(1e-9, e_ref_a)
            lines.append(
                f"| **{CONFIG_META[tag]['short']}** | {sec} s | "
                f"{d['sensor_e_tx_J']:.2f} | {d['sensor_e_rx_J']:.2f} | "
                f"{d['sensor_e_sleep_J']:.2f} | {d['sensor_e_mcu_J']:.3f} | "
                f"**{d['total_network_energy_J']:.2f}** | {ratio:.1f}× |"
            )
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 3: PDR, Latencia, Indice de Jain e E_sucesso (Comparativo Principal)
    # -----------------------------------------------------------------------
    lines.append("## Tabela 3 — Confiabilidade (PDR), Latência, Justiça de Jain ($J_{\\text{PDR}}$) e $E_{\\text{sucesso}}$ (Média ± DP, n = 5)")
    lines.append("")
    lines.append("| Config. | Int. | PDR (%) | $J_{\\text{PDR}}$ (5 sens.) | Latência (ms) | Saltos méd. | $E_{\\text{suc}}$ Total (mJ/pkt) | $E_{\\text{suc}}$/Salto (mJ/salto) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for sec in INTERVALS_SUB:
        for tag in SUB_ORDER:
            d = all_metrics[tag][sec]
            sd = d["sd"]
            es_t = f"{d['e_sucesso_total_mJ']:.1f}" if d["e_sucesso_total_mJ"] < 1e6 else "—"
            es_h = f"{d['e_sucesso_por_salto_mJ']:.1f}" if d["e_sucesso_por_salto_mJ"] < 1e6 else "—"
            lines.append(
                f"| **{CONFIG_META[tag]['short']}** | {sec} s | "
                f"**{fmt_pm(d['pdr_percent'], sd['pdr_percent'], 2)}** | "
                f"{d['jain_pdr']:.3f} | "
                f"{fmt_pm(d['mean_latency_ms'], sd['mean_latency_ms'], 1)} | "
                f"{d['avg_hops_delivered']:.2f} | {es_t} | {es_h} |"
            )
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 4: Diagnostico Simetrico L2 MAC e Roteamento (5 Sensores)
    # -----------------------------------------------------------------------
    lines.append("## Tabela 4 — Diagnóstico Simétrico de Camada MAC (L2) e Estabilidade de Roteamento (5 Sensores, Média n = 5)")
    lines.append("")
    lines.append("| Config. | Int. | Req. L2 | Tent. L2 | OK L2 | NoACK | Colisões | Retransm. | Quedas | Tent. L2 / Pkt RX | Trocas Pai (`#L`) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for sec in [1, 4, 8, 30]:
        for tag in UWM_ORDER:
            d = all_metrics[tag][sec]
            l2rx = f"{d['l2_per_l7_rx']:.2f}" if d["total_rx"] > 0 else "—"
            lines.append(
                f"| **{CONFIG_META[tag]['short']}** | {sec} s | "
                f"{d['mac_req']:.0f} | {d['mac_att']:.0f} | {d['mac_ok']:.0f} | "
                f"{d['mac_noack']:.0f} | {d['mac_col']:.0f} | {d['mac_rex']:.0f} | "
                f"{d['mac_drop']:.0f} | **{l2rx}** | {d['route_parent_changes']:.1f} |"
            )
    lines.append("")

    lines.append("## Tabela 4b — Eventos Físicos Harmonizados do RDC/Rádio (5 Sensores, Média n = 5)")
    lines.append("")
    lines.append("- Semântica uniforme nos 4 drivers RDC: `phy_calls` = chamadas a `NETSTACK_RADIO.transmit()`; `phy_ok` = transmissões efetivamente irradiadas pelo rádio (`RADIO_TX_OK`, incluindo `RADIO_TX_NOACK` em alvos com `RDC_CONF_HARDWARE_ACK`, desativado no Z1); `phy_err` = chamadas abortadas com `RADIO_TX_COLLISION`/erro (`phy_calls = phy_ok + phy_err`); `rdc_sent` = envios de pacote RDC com $\\ge 1$ quadro efetivamente irradiado no ar; `rdc_blk` = bloqueios locais antes de acionar o rádio (`receiving`/`pending`/`burst`/`broadcast_rate_drop`); `cca_busy` = canal ocupado no CCA; `air_noack` = envios unicast irradiados sem ACK válido; `phy_rx` = quadros não-ACK entregues pelo rádio ao RDC (pós-filtro de endereço em hardware `ADR_DECODE` do CC2420); `mac_rx` = quadros aceitos e entregues a `NETSTACK_MAC.input()` (`phy_rx >= mac_rx`).")
    lines.append("")
    lines.append("| Config. | Int. | phy_calls | phy_ok | phy_err | rdc_sent | rdc_blk | cca_busy | air_noack | phy_rx | mac_rx |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for sec in INTERVALS_SUB:
        for tag in UWM_ORDER:
            d = all_metrics[tag][sec]
            lines.append(
                f"| **{CONFIG_META[tag]['short']}** | {sec} s | {d['rdc_phy_calls']:.0f} | {d['rdc_phy_ok']:.0f} | "
                f"{d['rdc_phy_err']:.0f} | {d['rdc_rdc_sent']:.0f} | {d['rdc_rdc_blk']:.0f} | "
                f"{d['rdc_cca_busy']:.0f} | {d['rdc_air_noack']:.0f} | {d['rdc_phy_rx']:.0f} | {d['rdc_mac_rx']:.0f} |"
            )
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 4c: Energia ajustada a duracao acustica do quadro (7 kbps)
    # -----------------------------------------------------------------------
    lines.append("## Tabela 4c — Abstração Primária Energest (250 kbps) vs. Aproximação Analítica Ajustada a 7 kbps")
    lines.append("")
    lines.append("- **Escopo e ressalvas explícitas:** não constitui simulação física nativa do UWM1000, mas uma análise complementar de sensibilidade que substitui a duração dos quadros medidos em `rdc_sent` e `phy_rx` por $T_{\\text{ac}} = 27{,}43$ ms (24 B de *payload* puro) ou $49{,}14$ ms (hipótese de enquadramento de 43 B herdada do quadro Contiki/802.15.4). Nos modos *Always-On* (B_ON, C2), o tempo ligado total é conservado; nos modos com *duty cycling* (B, C1), o tempo extra sai do *sleep*. Como `ADR_DECODE` filtra quadros unicast de terceiros em hardware no CC2420 e o trem de *strobes* de 250 kbps não é replicado em B (`1` quadro acústico por `rdc_sent`), os valores de B e C1 representam limites inferiores conservadores frente a *overhearing*/*strobing* acústico.")
    lines.append("")
    lines.append("| Config. | Int. | E. 5 Sens. Energest (J) | E. 5 Sens. Ac. 24 B (J) | E. 5 Sens. Ac. 43 B (J) | $E_{\\text{TX}}$ Energest (J) | $E_{\\text{TX}}$ Ac. 43 B (J) | E. Rede Energest (J) | E. Rede Ac. 43 B (J) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for sec in INTERVALS_SUB:
        for tag in UWM_ORDER:
            d = all_metrics[tag][sec]
            lines.append(
                f"| **{CONFIG_META[tag]['short']}** | {sec} s | {d['total_network_energy_J']:.2f} | "
                f"{d['acoustic_24B_sensors_J']:.2f} | {d['acoustic_43B_sensors_J']:.2f} | "
                f"{d['sensor_e_tx_J']:.2f} | {d['acoustic_43B_tx_sensors_J']:.2f} | "
                f"{d['total_6nodes_energy_J']:.2f} | {d['acoustic_43B_6nodes_J']:.2f} |"
            )
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 5: Perfil Detalhado por No (N1..N5 + Sink) em 8 s e 1 s
    # -----------------------------------------------------------------------
    lines.append("## Tabela 5 — Monitoramento por Nó (`Sink, N5, N4, N3, N2, N1`) em 8 s: Energia Total (J), Potência (mW) e PDR (%)")
    lines.append("")
    lines.append("| Nó | Papel | A: Z1 E (J) | B: CSMA E (J) / PDR | B_ON: CSMA-On E (J) / PDR | C1: ALOHA-RDC E (J) / PDR | C2: ALOHA-On E (J) / PDR |")
    lines.append("| :---: | :--- | :---: | :---: | :---: | :---: | :---: |")
    for nid in ["1", "6", "5", "4", "3", "2"]:
        role = NODE_LABELS[int(nid)]
        if nid == "1":
            ea = f"{all_metrics['AIR_CSMA'][8]['sink']['energy_J']:.3f}"
            eb = f"{all_metrics['UWM1000_CSMA'][8]['sink']['energy_J']:.2f} / —"
            ebon = f"{all_metrics['UWM1000_CSMA_ON'][8]['sink']['energy_J']:.2f} / —"
            ec1 = f"{all_metrics['UWM1000_ALOHA_RDC'][8]['sink']['energy_J']:.2f} / —"
            ec2 = f"{all_metrics['UWM1000_ALOHA_ON'][8]['sink']['energy_J']:.2f} / —"
        else:
            ea = f"{all_metrics['AIR_CSMA'][8]['nodes'][nid]['energy_J']:.3f}"
            eb = f"{all_metrics['UWM1000_CSMA'][8]['nodes'][nid]['energy_J']:.2f} / {all_metrics['UWM1000_CSMA'][8]['nodes'][nid]['pdr']:.1f}%"
            ebon = f"{all_metrics['UWM1000_CSMA_ON'][8]['nodes'][nid]['energy_J']:.2f} / {all_metrics['UWM1000_CSMA_ON'][8]['nodes'][nid]['pdr']:.1f}%"
            ec1 = f"{all_metrics['UWM1000_ALOHA_RDC'][8]['nodes'][nid]['energy_J']:.2f} / {all_metrics['UWM1000_ALOHA_RDC'][8]['nodes'][nid]['pdr']:.1f}%"
            ec2 = f"{all_metrics['UWM1000_ALOHA_ON'][8]['nodes'][nid]['energy_J']:.2f} / {all_metrics['UWM1000_ALOHA_ON'][8]['nodes'][nid]['pdr']:.1f}%"
        lines.append(f"| **Nó {nid}** | {role} | {ea} | {eb} | {ebon} | {ec1} | {ec2} |")
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 6: Modelo Analitico Pure ALOHA 250 kbps vs 7 kbps Acustico
    # -----------------------------------------------------------------------
    lines.append("## Tabela 6 — Modelo Analítico Canônico do Pure ALOHA ($P_{\\text{col}} = 1 - e^{-2G}$, $G = \\lambda T$): 250 kbps vs. 7 kbps, Mesmo Tamanho de Quadro")
    lines.append("")
    lines.append(f"- $\\lambda_0 = (5/I) \\cdot \\bar h$ com $\\bar h = {aloha_7k['avg_hops']:.2f}$ (carga inicial ofertada de dados, excluindo retransmissões, *beacons* e ACKs); $\\lambda_{{\\text{{ar}}}} = (5/I) \\cdot (N_{{\\text{{rdc\\_sent}}}}/N_{{\\text{{TX}}}})$ medido nos 5 sensores em C2, capturando **todos os envios L2 efetivamente irradiados no ar** (dados, encaminhamentos, retransmissões e *beacons* de roteamento do Collect, excluindo bloqueios locais `rdc_blk`, falhas `phy_err`, ACKs e *beacons* do Sink).")
    lines.append("- Hipóteses: (i) domínio de colisão único, sem captura; (ii) chegadas aproximadas por Poisson; (iii) ACKs fora de $\\lambda$ (e *beacons* fora de $\\lambda_0$, mas refletidos em $\\lambda_{\\text{ar}}$ via `rdc_sent`); (iv) 43 B representa hipótese analítica de enquadramento (ao lado do *payload* puro de 24 B). Forma canônica $2T$ (sem somar $\\tau_p$).")
    lines.append("")
    lines.append("| Int. | $\\lambda_0$ (quadros/s) | $P_{\\text{col}}$ 24 B @ 250 kbps (0,768 ms) | $P_{\\text{col}}$ 24 B @ 7 kbps (27,43 ms) | $P_{\\text{col}}$ 43 B @ 250 kbps (1,376 ms) | $P_{\\text{col}}$ 43 B @ 7 kbps (49,14 ms) | $\\lambda_{\\text{ar}}$ (quadros/s) | **$P_{\\text{col}}$ 43 B @ 7 kbps c/ $\\lambda_{\\text{ar}}$** |")
    lines.append("| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for r in aloha_7k["intervals"]:
        le = f"{r['lam_air_hz']:.2f}" if "lam_air_hz" in r else "—"
        pe = f"**{r['Pcol_air_7k_43B_pct']:.1f}%**" if "lam_air_hz" in r else "—"
        lines.append(
            f"| **{r['sec']} s** | {r['lam0_hz']:.2f} | {r['Pcol0_250_24B_pct']:.2f}% | {r['Pcol0_7k_24B_pct']:.1f}% | "
            f"{r['Pcol0_250_43B_pct']:.2f}% | {r['Pcol0_7k_43B_pct']:.1f}% | {le} | {pe} |"
        )
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 7: Comparativo Guilherme (2024) em 30 s
    # -----------------------------------------------------------------------
    d30 = all_metrics["UWM1000_CSMA"][30]
    lines.append("## Tabela 7 — Comparativo Nó a Nó em 30 s: UWM1000 (CSMA) vs. EvoLogics S2C R 42/65 (Contrafactual e Guilherme 2024)")
    lines.append("")
    lines.append("| Nó | Papel | UWM1000 (W) | S2C Contraf. Standby (W) | S2C Contraf. Listen (W) | Guilherme (2024) Publicado (W) | Econ. vs. Standby / Listen |")
    lines.append("| :---: | :--- | :---: | :---: | :---: | :---: | :---: |")
    sk = d30["sink"]
    g1 = GUILHERME_PUBLISHED["nodes"]["1"]
    s1 = (1.0 - sk["power_W"] / sk["s2c_standby_power_W"]) * 100.0
    l1 = (1.0 - sk["power_W"] / sk["s2c_listen_power_W"]) * 100.0
    lines.append(
        f"| **Nó 1** | Sink / Clusterhead | **{fmt_pm(sk['power_W'], sk['sd']['power_W'], 3)}** | "
        f"{sk['s2c_standby_power_W']:.3f} | {sk['s2c_listen_power_W']:.3f} | "
        f"{g1['power_W']:.2f} ± {g1['power_sd_W']:.2f} | **{s1:.1f}% / {l1:.1f}%** |"
    )
    for nid in ["2", "3", "4", "5", "6"]:
        ns = d30["nodes"][nid]
        gn = GUILHERME_PUBLISHED["nodes"][nid]
        sb = (1.0 - ns["power_W"] / ns["s2c_standby_power_W"]) * 100.0
        ls = (1.0 - ns["power_W"] / ns["s2c_listen_power_W"]) * 100.0
        lines.append(
            f"| **Nó {nid}** | {ns['label']} | **{fmt_pm(ns['power_W'], ns['sd']['power_W'], 3)}** | "
            f"{ns['s2c_standby_power_W']:.3f} | {ns['s2c_listen_power_W']:.3f} | "
            f"{gn['power_W']:.2f} ± {gn['power_sd_W']:.2f} | **{sb:.1f}% / {ls:.1f}%** |"
        )
    lines.append("")

    # -----------------------------------------------------------------------
    # TABELA 8: Autonomia em Escala de Horas (LiFePO4 12 V 10 Ah, DoD 80%)
    # -----------------------------------------------------------------------
    h0 = hours_data[0]
    lines.append("## Tabela 8 — Projeção Teórica em Escala de Horas (LiFePO4 12 V / 10 Ah, DoD 80% = 345,6 kJ/nó): Modelo Primário Energest vs. Ajustado 7 kbps (43 B)")
    lines.append("")
    lines.append(f"- **Sem dupla contagem em ambos os modelos:** $E_{{\\text{{dia}}}} = P_{{\\text{{sleep}}}}(86400 - t_{{\\text{{ativo}}}}) + P_{{\\text{{bg,RDC}}}}\\, t_{{\\text{{ativo}}}} + N_{{\\text{{pkt/dia}}}}\\, e_{{\\text{{marg}}}}$, calibrados entre 30 s e 8 s ($P(I) = P_{{\\text{{bg}}}} + r(I)\\, e_{{\\text{{marg}}}}$).")
    lines.append(f"- **Modelo Primário Energest (Config. B):** $P_{{\\text{{bg,RDC}}}} = {h0['p_bg_5sens_mW']/5:.2f}$ mW/nó, $e_{{\\text{{marg}}}} = {h0['e_marg_pkt_mJ']:.1f}$ mJ/pkt (rede) e $e_{{\\text{{marg,N4}}}} = {h0['e_marg_n4_mJ']:.1f}$ mJ/pkt.")
    lines.append(f"- **Modelo Ajustado Acústico 7 kbps / 43 B (Config. B):** $P_{{\\text{{bg,RDC,ac}}}} = {h0['p_bg_5sens_ac_mW']/5:.2f}$ mW/nó, $e_{{\\text{{marg,ac}}}} = {h0['e_marg_pkt_ac_mJ']:.1f}$ mJ/pkt (rede) e $e_{{\\text{{marg,N4,ac}}}} = {h0['e_marg_n4_ac_mJ']:.1f}$ mJ/pkt. A janela ativa de 10 s/ciclo no modo *Sleep* programado é uma **hipótese projetada de implementação futura** (não validada experimentalmente).")
    lines.append("")
    lines.append("| Int. | Pkts/Dia | CSMA Sleep Energest (Méd. / N4) | CSMA Sleep Ac. 7 kbps (Méd. / N4) | CSMA RDC 24 h (Energest / Ac. 7 kbps) | ALOHA-RDC (Energest / Ac. 7 kbps) | ALOHA Always-On (Energest / Ac.) |")
    lines.append("| :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for r in hours_data:
        lines.append(
            f"| **{r['label']}** | {r['pkts_tx_day']} | "
            f"**{r['days_bat_sleep_dod80']:.0f} / {r['days_n4_sleep_dod80']:.0f} d** | "
            f"**{r['days_bat_sleep_ac_dod80']:.0f} / {r['days_n4_sleep_ac_dod80']:.0f} d** | "
            f"{r['days_bat_rdc_on_dod80']:.0f} / {r['days_bat_rdc_on_ac_dod80']:.0f} d | "
            f"{r['days_aloha_rdc_dod80']:.1f} / {r['days_aloha_rdc_ac_dod80']:.1f} d | "
            f"**{r['days_aloha_on_dod80']:.1f} / {r['days_aloha_on_ac_dod80']:.1f} d** |"
        )
    lines.append("")

    with open(md_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    if csv_rows:
        with open(csv_path, "w", newline="") as cf:
            writer = csv.DictWriter(cf, fieldnames=list(csv_rows[0].keys()))
            writer.writeheader()
            writer.writerows(csv_rows)

    return md_path, csv_path


def generate_plots(all_metrics, aloha_7k, hours_data):
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10.0,
        "axes.titlesize": 10.8,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.8,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "grid.linestyle": "--",
        "legend.framealpha": 0.92,
        "figure.autolayout": True,
    })

    # Limpa graficos antigos para evitar mistura de nomes obsoletos
    for old in os.listdir(PLOTS_DIR):
        if old.endswith(".png") or old.endswith(".pdf"):
            os.remove(os.path.join(PLOTS_DIR, old))

    saved_files = []

    def save_fig(fig, basename):
        png_path = os.path.join(PLOTS_DIR, f"{basename}.png")
        pdf_path = os.path.join(PLOTS_DIR, f"{basename}.pdf")
        fig.savefig(png_path, dpi=300, bbox_inches="tight")
        fig.savefig(pdf_path, bbox_inches="tight")
        plt.close(fig)
        saved_files.append(png_path)

    x_sub = list(range(len(INTERVALS_SUB)))
    lbl_sub = [f"{s}s" for s in INTERVALS_SUB]

    # =========================================================================
    # FIG 1: ENERGIA TOTAL DA REDE (6 NOS) + DECOMPOSICAO ABSOLUTA EM JOULES
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7))

    for tag in SUB_ORDER:
        m = CONFIG_META[tag]
        vals = [all_metrics[tag][s]["total_6nodes_energy_J"] for s in INTERVALS_SUB]
        sds = [all_metrics[tag][s]["sd"]["total_6nodes_energy_J"] for s in INTERVALS_SUB]
        ax1.errorbar(
            x_sub, vals, yerr=sds, capsize=3,
            color=m["color"], marker=m["marker"], linestyle=m["ls"],
            linewidth=2.0, markersize=6.0, label=m["short"]
        )
    ax1.set_yscale("log")
    ax1.set_title("(a) Energia Total da Rede (5 Sensores + Sink, Escala Log)")
    ax1.set_xlabel("Intervalo de Transmissão (1–8s: janela ~122 s; 30s: janela ~332 s)")
    ax1.set_ylabel("Energia Total Gasta — 6 Nós (J, log)")
    ax1.set_xticks(x_sub)
    ax1.set_xticklabels(lbl_sub)
    ax1.set_ylim(0.8, 22000)
    ax1.legend(fontsize=7.3, loc="upper left", ncol=2)

    # Anotacoes-chave em 8s (sem sobreposicao)
    e_a_8 = all_metrics["AIR_CSMA"][8]["total_6nodes_energy_J"]
    e_b_8 = all_metrics["UWM1000_CSMA"][8]["total_6nodes_energy_J"]
    e_c2_8 = all_metrics["UWM1000_ALOHA_ON"][8]["total_6nodes_energy_J"]
    ax1.annotate(f"{e_a_8:.2f} J", xy=(3, e_a_8), xytext=(0, -13), textcoords="offset points",
                 ha="center", fontsize=7.6, fontweight="bold", color="#444444")
    ax1.annotate(f"{e_b_8:.1f} J", xy=(3, e_b_8), xytext=(0, -14), textcoords="offset points",
                 ha="center", fontsize=7.6, fontweight="bold", color="#1f5a99")
    ax1.annotate(f"{e_c2_8:.0f} J (~{e_c2_8/e_b_8:.1f}× B)", xy=(3, e_c2_8), xytext=(-14, 10),
                 textcoords="offset points", ha="center", fontsize=7.6, fontweight="bold", color="#b85d00",
                 bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.85))

    # (b) Decomposicao Absoluta em Joules (5 Sensores em 8s)
    cfg_labels = ["A\nZ1/CC2420\nCSMA", "B\nUWM1000\nCSMA", "B_ON\nUWM1000\nCSMA-On", "C1\nUWM1000\nALOHA-RDC", "C2\nUWM1000\nALOHA-On"]
    cx = list(range(len(SUB_ORDER)))
    etx = [all_metrics[t][8]["sensor_e_tx_J"] for t in SUB_ORDER]
    erx = [all_metrics[t][8]["sensor_e_rx_J"] for t in SUB_ORDER]
    esl = [all_metrics[t][8]["sensor_e_sleep_J"] for t in SUB_ORDER]
    emcu = [all_metrics[t][8]["sensor_e_mcu_J"] for t in SUB_ORDER]
    etot = [all_metrics[t][8]["total_network_energy_J"] for t in SUB_ORDER]

    w_bar = 0.54
    ax2.bar(cx, etx, width=w_bar, color="#e15759", label="Transmissão — TX")
    ax2.bar(cx, erx, width=w_bar, bottom=etx, color="#f28e2b", label="Recepção / Escuta — RX")
    b2 = [a + b for a, b in zip(etx, erx)]
    ax2.bar(cx, esl, width=w_bar, bottom=b2, color="#4e79a7", label="Sleep do Transceptor")
    b3 = [a + b for a, b in zip(b2, esl)]
    ax2.bar(cx, emcu, width=w_bar, bottom=b3, color="#59a14f", label="MCU (MSP430F2617)")

    ax2.set_title("(b) Decomposição Absoluta da Energia (5 Sensores em 8 s)")
    ax2.set_ylabel("Energia Absoluta Gasta em ~122 s (J)")
    ax2.set_xticks(cx)
    ax2.set_xticklabels(cfg_labels, fontsize=8.3)
    ax2.set_ylim(0, max(etot) * 1.24)
    ax2.legend(fontsize=7.8, loc="upper left")

    for px, tv, rv in zip(cx, etot, erx):
        lbl = f"{tv:.2f} J" if tv < 10 else f"{tv:.1f} J"
        ax2.annotate(lbl, xy=(px, tv), xytext=(0, 4), textcoords="offset points",
                     ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#222222")
        if rv > 120:
            ax2.text(px, rv * 0.5, f"RX:\n{rv:.0f} J\n({100*rv/tv:.1f}%)",
                     ha="center", va="center", color="white", fontsize=7.6, fontweight="bold")

    save_fig(fig, "01_energia_total_comparativo_arquiteturas")

    # =========================================================================
    # FIG 2: MONITORAMENTO DETALHADO — SERIE TEMPORAL E(t) + CONSUMO POR NO
    # =========================================================================
    fig, (ax_t, ax_n) = plt.subplots(1, 2, figsize=(12.2, 4.7))

    # (a) Evolucao temporal E(t) da soma dos 6 nos (semente 123456, intervalo 8s)
    for tag in ["AIR_CSMA", "UWM1000_CSMA", "UWM1000_ALOHA_RDC", "UWM1000_ALOHA_ON"]:
        meta = CONFIG_META[tag]
        lp = os.path.join(SEEDS_DIR, f"sim_{meta.get('src', tag)}_8s_seed123456.log")
        if not os.path.exists(lp):
            continue
        ts_by_node = extract_time_series(lp, profile_key=meta["profile"])
        # Interpola/amostra energia total dos 6 nos ate o snapshot [SENSOR/SINK FINAL] (~148 s)
        grid = list(range(25, 146, 5)) + [149]
        totals = []
        for tg in grid:
            s_e = 0.0
            for nid in [1, 2, 3, 4, 5, 6]:
                pts = ts_by_node.get(nid, [])
                # ultimo ponto <= tg
                val = 0.0
                for pt_t, pt_e in pts:
                    if pt_t <= tg + 0.5:
                        val = pt_e
                    else:
                        break
                s_e += val
            totals.append(s_e)
        p_w = all_metrics[tag][8]["total_6nodes_power_W"]
        ax_t.plot(
            [g - 25 for g in grid], totals,
            color=meta["color"], marker=meta["marker"], linestyle=meta["ls"],
            linewidth=2.0, markersize=4.5, markevery=3,
            label=f"{meta['short']} ({p_w:.2f} W)"
        )
    ax_t.set_title("(a) Evolução Temporal da Energia Acumulada $E(t)$ (6 Nós, 8 s)")
    ax_t.set_xlabel("Tempo na Janela de Medição após Estabilização (s)")
    ax_t.set_ylabel("Energia Acumulada Total — 6 Nós (J)")
    ax_t.set_ylim(0, max(all_metrics["UWM1000_ALOHA_ON"][8]["total_6nodes_energy_J"] * 1.18, 600))
    ax_t.legend(fontsize=7.9, loc="upper left")

    # (b) Energia Total por No em 8s (Sink, N5, N4, N3, N2, N1) - Escala Log
    node_order = ["1", "6", "5", "4", "3", "2"]
    node_short = ["Sink\n(Nó 1)", "N5\n(1 salto)", "N4\n(1 salto)", "N3\n(2 saltos)", "N2\n(2 saltos)", "N1\n(3 saltos)"]
    nx = list(range(6))
    show_tags = ["AIR_CSMA", "UWM1000_CSMA", "UWM1000_ALOHA_RDC", "UWM1000_ALOHA_ON"]
    w4 = 0.19
    for idx, tag in enumerate(show_tags):
        meta = CONFIG_META[tag]
        vals, sds = [], []
        for nid in node_order:
            if nid == "1":
                vals.append(all_metrics[tag][8]["sink"]["energy_J"])
                sds.append(all_metrics[tag][8]["sink"]["sd"]["energy_J"])
            else:
                vals.append(all_metrics[tag][8]["nodes"][nid]["energy_J"])
                sds.append(all_metrics[tag][8]["nodes"][nid]["sd"]["energy_J"])
        off = (idx - (len(show_tags) - 1) / 2.0) * w4
        ax_n.bar(
            [p + off for p in nx], vals, yerr=sds, capsize=2,
            error_kw=dict(ecolor="#222", lw=0.8), width=w4,
            color=meta["color"], label=meta["short"]
        )
    ax_n.set_yscale("log")
    ax_n.set_title("(b) Energia Total por Nó em 8 s — Efeito Funil vs. Always-On")
    ax_n.set_ylabel("Energia Total por Nó em ~122 s (J, log)")
    ax_n.set_xticks(nx)
    ax_n.set_xticklabels(node_short, fontsize=8.4)
    ax_n.set_ylim(0.08, 950)
    ax_n.legend(fontsize=7.5, loc="upper center", ncol=2)

    save_fig(fig, "02_monitoramento_temporal_e_por_no")

    # =========================================================================
    # FIG 3: PDR, LATENCIA, INDICE DE JAIN E PERFIL ESPACIAL POR NO (2x2)
    # =========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 8.2))

    # (0,0) PDR (%)
    ax = axes[0, 0]
    for tag in UWM_ORDER:
        m = CONFIG_META[tag]
        vals = [all_metrics[tag][s]["pdr_percent"] for s in INTERVALS_SUB]
        sds = [all_metrics[tag][s]["sd"]["pdr_percent"] for s in INTERVALS_SUB]
        ax.errorbar(
            x_sub, vals, yerr=sds, capsize=3,
            color=m["color"], marker=m["marker"], linestyle=m["ls"],
            linewidth=2.0, markersize=6.0, label=m["short"]
        )
    ax.set_title("(a) Taxa de Entrega de Pacotes — PDR ($n = 5$ sementes)")
    ax.set_xlabel("Intervalo de Transmissão")
    ax.set_ylabel("PDR (%)")
    ax.set_xticks(x_sub)
    ax.set_xticklabels(lbl_sub)
    ax.set_ylim(-5, 114)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.legend(fontsize=7.8, loc="center right")

    # (0,1) Latencia (ms, log)
    ax = axes[0, 1]
    for tag in UWM_ORDER:
        m = CONFIG_META[tag]
        vals = [max(1.0, all_metrics[tag][s]["mean_latency_ms"]) for s in INTERVALS_SUB]
        sds = [all_metrics[tag][s]["sd"]["mean_latency_ms"] for s in INTERVALS_SUB]
        ax.errorbar(
            x_sub, vals, yerr=sds, capsize=3,
            color=m["color"], marker=m["marker"], linestyle=m["ls"],
            linewidth=2.0, markersize=6.0, label=m["short"]
        )
    ax.set_yscale("log")
    ax.set_title("(b) Latência Média Fim-a-Fim Estimada (Escala Log)")
    ax.set_xlabel("Intervalo de Transmissão")
    ax.set_ylabel("Latência Fim-a-Fim (ms, log)")
    ax.set_xticks(x_sub)
    ax.set_xticklabels(lbl_sub)
    ax.set_ylim(80, 750000)
    ax.legend(fontsize=7.4, loc="upper center", ncol=2)

    # (1,0) Indice de Justica de Jain (J_PDR dos 5 sensores)
    ax = axes[1, 0]
    for tag in UWM_ORDER:
        m = CONFIG_META[tag]
        vals = [all_metrics[tag][s]["jain_pdr"] for s in INTERVALS_SUB]
        sds = [all_metrics[tag][s]["sd"]["jain_pdr"] for s in INTERVALS_SUB]
        ax.errorbar(
            x_sub, vals, yerr=sds, capsize=3,
            color=m["color"], marker=m["marker"], linestyle=m["ls"],
            linewidth=2.0, markersize=6.0, label=m["short"]
        )
    ax.set_title("(c) Índice de Justiça de Jain na PDR dos 5 Sensores ($J_{\\text{PDR}}$)")
    ax.set_xlabel("Intervalo de Transmissão")
    ax.set_ylabel("Índice de Jain $J(x) \\in [0{,}2;\\, 1{,}0]$")
    ax.set_xticks(x_sub)
    ax.set_xticklabels(lbl_sub)
    ax.set_ylim(0.15, 1.12)
    ax.legend(fontsize=7.8, loc="lower right")

    # (1,1) PDR por No em 1s (Sob Contencao) — Evidencia desigualdade multi-hop
    ax = axes[1, 1]
    nids5 = ["6", "5", "4", "3", "2"]
    nshort5 = ["N5\n(1 salto)", "N4\n(1 salto)", "N3\n(2 saltos)", "N2\n(2 saltos)", "N1\n(3 saltos)"]
    nx5 = list(range(5))
    for idx, tag in enumerate(UWM_ORDER):
        m = CONFIG_META[tag]
        vals = [all_metrics[tag][1]["nodes"][nid]["pdr"] for nid in nids5]
        sds = [all_metrics[tag][1]["nodes"][nid]["sd"]["pdr"] for nid in nids5]
        off = (idx - (len(UWM_ORDER) - 1) / 2.0) * w4
        ax.bar(
            [p + off for p in nx5], vals, yerr=sds, capsize=2,
            error_kw=dict(ecolor="#222", lw=0.8), width=w4,
            color=m["color"], label=m["short"]
        )
    ax.set_title("(d) PDR Individual por Nó sob Carga Extrema (1 s, $n = 5$)")
    ax.set_ylabel("PDR Individual (%)")
    ax.set_xticks(nx5)
    ax.set_xticklabels(nshort5, fontsize=8.4)
    ax.set_ylim(0, 122)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.legend(fontsize=7.5, loc="upper right", ncol=2)

    fig.suptitle("Desempenho de Rede e Justiça Espacial — UWM1000: CSMA vs. Pure ALOHA ($n = 5$)",
                 fontsize=11.8, fontweight="bold", y=1.01)
    save_fig(fig, "03_pdr_latencia_jain_csma_vs_aloha")

    # =========================================================================
    # FIG 4: DIAGNOSTICO MAC (L2/L7) + MODELO ANALITICO PURE ALOHA 7 KBPS
    # =========================================================================
    fig, (ax_m, ax_a) = plt.subplots(1, 2, figsize=(12.2, 4.7))

    # (a) Tentativas L2 / Pacote Entregue (L7) em 1s, 4s, 8s, 30s (log)
    sel_sec = [1, 4, 8, 30]
    xs4 = list(range(len(sel_sec)))
    for idx, tag in enumerate(UWM_ORDER):
        m = CONFIG_META[tag]
        vals = [min(500.0, all_metrics[tag][s]["l2_per_l7_rx"]) for s in sel_sec]
        off = (idx - (len(UWM_ORDER) - 1) / 2.0) * w4
        bars = ax_m.bar(
            [p + off for p in xs4], vals, width=w4,
            color=m["color"], label=m["short"]
        )
        for bar, v in zip(bars, vals):
            lbl = f"{v:.0f}" if v >= 10 else f"{v:.1f}"
            ax_m.annotate(lbl, xy=(bar.get_x() + bar.get_width() / 2, v),
                          xytext=(0, 2), textcoords="offset points", ha="center",
                          fontsize=6.9, fontweight="bold", color="#222222")
    ax_m.set_yscale("log")
    ax_m.set_title("(a) Esforço de Enlace: Tentativas L2 por Pacote Entregue (L7)")
    ax_m.set_xlabel("Intervalo de Transmissão")
    ax_m.set_ylabel("Tentativas MAC L2 / Pacote Entregue (log)")
    ax_m.set_xticks(xs4)
    ax_m.set_xticklabels([f"{s}s" for s in sel_sec])
    ax_m.set_ylim(1.5, 900)
    ax_m.legend(fontsize=7.6, loc="upper right")

    # (b) Modelo Analitico Canonico Pure ALOHA (2T): 250 kbps vs 7 kbps (mesmo tamanho de quadro)
    a_rows = aloha_7k["intervals"]
    pcol_250_43 = [r["Pcol0_250_43B_pct"] for r in a_rows]
    pcol_7k_24 = [r["Pcol0_7k_24B_pct"] for r in a_rows]
    pcol_7k_43 = [r["Pcol0_7k_43B_pct"] for r in a_rows]
    pcol_air_43 = [r.get("Pcol_air_7k_43B_pct", r["Pcol0_7k_43B_pct"]) for r in a_rows]

    ax_a.plot(x_sub, pcol_250_43, color="#1f5a99", marker="o", linestyle="--", linewidth=2.0,
              label="CC2420 250 kbps (43 B, $T = 1{,}38$ ms, $\\lambda_0$)")
    ax_a.plot(x_sub, pcol_7k_24, color="#ff7f0e", marker="s", linestyle="-", linewidth=2.1,
              label="UWM1000 7 kbps (24 B, $T = 27{,}43$ ms, $\\lambda_0$)")
    ax_a.plot(x_sub, pcol_7k_43, color="#d62728", marker="^", linestyle="-", linewidth=2.2,
              label="UWM1000 7 kbps (43 B, $T = 49{,}14$ ms, $\\lambda_0$)")
    ax_a.plot(x_sub, pcol_air_43, color="#7a0019", marker="D", linestyle=":", linewidth=1.9,
              label="UWM1000 7 kbps (43 B, carga no ar $\\lambda_{\\mathrm{ar}}$)")

    for i in [0, 1, 2, 3, 4]:
        dx = 12 if i in (1, 2) else (0 if i == 4 else 8)
        dy = 7 if i != 0 else -14
        ax_a.annotate(f"{pcol_7k_43[i]:.1f}%", xy=(i, pcol_7k_43[i]), xytext=(dx, dy),
                      textcoords="offset points", ha="center", fontsize=7.3,
                      fontweight="bold", color="#a31616",
                      bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.85))
        if i == 0:
            ax_a.annotate(f"{pcol_air_43[0]:.1f}%", xy=(0, pcol_air_43[0]), xytext=(10, 4),
                          textcoords="offset points", ha="left", fontsize=7.3,
                          fontweight="bold", color="#7a0019")
            ax_a.annotate(f"{pcol_250_43[0]:.1f}%", xy=(0, pcol_250_43[0]), xytext=(8, 4),
                          textcoords="offset points", ha="left", fontsize=7.3,
                          fontweight="bold", color="#1f5a99")

    ax_a.set_title("(b) Colisão Analítica Pure ALOHA Canônico ($P_{\\mathrm{col}} = 1 - e^{-2\\lambda T}$)")
    ax_a.set_xlabel(f"Intervalo de Transmissão (5 Sensores, {aloha_7k['avg_hops']:.2f} Saltos Médios)")
    ax_a.set_ylabel("Probabilidade de Colisão por Tentativa (%)")
    ax_a.set_xticks(x_sub)
    ax_a.set_xticklabels(lbl_sub)
    ax_a.set_ylim(-2, 108)
    ax_a.legend(fontsize=7.1, loc="upper right")

    save_fig(fig, "04_camada_mac_retransmissoes_e_escala_7kbps")

    # =========================================================================
    # FIG 5: E_SUCESSO COMPARATIVO (TODAS ARQUITETURAS) + 3 VISOES DE B (CSMA)
    # =========================================================================
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12.2, 4.6))

    for tag in SUB_ORDER:
        m = CONFIG_META[tag]
        vals = [all_metrics[tag][s]["e_sucesso_total_mJ"] for s in INTERVALS_SUB]
        sds = [all_metrics[tag][s]["sd"]["e_sucesso_total_mJ"] for s in INTERVALS_SUB]
        ax_l.errorbar(
            x_sub, vals, yerr=sds, capsize=3,
            color=m["color"], marker=m["marker"], linestyle=m["ls"],
            linewidth=2.0, markersize=5.8, label=m["short"]
        )
    ax_l.set_yscale("log")
    ax_l.set_title("(a) $E_{sucesso}$ Total (5 Sensores / Pacote Entregue, Log)")
    ax_l.set_xlabel("Intervalo de Transmissão")
    ax_l.set_ylabel("$E_{sucesso}$ Total (mJ/pkt, log)")
    ax_l.set_xticks(x_sub)
    ax_l.set_xticklabels(lbl_sub)
    ax_l.set_ylim(8, 320000)
    ax_l.legend(fontsize=7.3, loc="upper center", ncol=2)

    # (b) 3 visoes de E_sucesso na arquitetura recomendada B (UWM1000 + CSMA/ContikiMAC)
    e_tot = [all_metrics["UWM1000_CSMA"][s]["e_sucesso_total_mJ"] for s in INTERVALS_SUB]
    e_tot_sd = [all_metrics["UWM1000_CSMA"][s]["sd"]["e_sucesso_total_mJ"] for s in INTERVALS_SUB]
    e_dyn = [all_metrics["UWM1000_CSMA"][s]["e_sucesso_dinamico_mJ"] for s in INTERVALS_SUB]
    e_dyn_sd = [all_metrics["UWM1000_CSMA"][s]["sd"]["e_sucesso_dinamico_mJ"] for s in INTERVALS_SUB]
    e_hop = [all_metrics["UWM1000_CSMA"][s]["e_sucesso_por_salto_mJ"] for s in INTERVALS_SUB]
    e_hop_sd = [all_metrics["UWM1000_CSMA"][s]["sd"]["e_sucesso_por_salto_mJ"] for s in INTERVALS_SUB]

    w3 = 0.26
    b1 = ax_r.bar([p - w3 for p in x_sub], e_tot, yerr=e_tot_sd, capsize=2.5,
                  error_kw=dict(ecolor="#222", lw=0.9), width=w3, color="#1f5a99", label="$E_{sucesso}$ Total (mJ/pkt)")
    b2 = ax_r.bar(x_sub, e_dyn, yerr=e_dyn_sd, capsize=2.5,
                  error_kw=dict(ecolor="#222", lw=0.9), width=w3, color="#59a14f", label="$E_{sucesso}$ Dinâmico TX+RX (mJ/pkt)")
    b3 = ax_r.bar([p + w3 for p in x_sub], e_hop, yerr=e_hop_sd, capsize=2.5,
                  error_kw=dict(ecolor="#222", lw=0.9), width=w3, color="#76b7b2", label="$E_{sucesso}$ por Salto (mJ/salto)")
    ax_r.set_title("(b) Decomposição de $E_{sucesso}$ — Config. B (UWM1000 + CSMA)")
    ax_r.set_xlabel("Intervalo de Transmissão")
    ax_r.set_ylabel("Energia por Entrega com Sucesso (mJ)")
    ax_r.set_xticks(x_sub)
    ax_r.set_xticklabels(lbl_sub)
    ax_r.set_ylim(0, max(v + s for v, s in zip(e_tot, e_tot_sd)) * 1.28)
    ax_r.legend(fontsize=7.8, loc="upper left")
    for grp, sds in ((b1, e_tot_sd), (b2, e_dyn_sd), (b3, e_hop_sd)):
        for bar, sd in zip(grp, sds):
            v = bar.get_height()
            ax_r.annotate(f"{v:.0f}", xy=(bar.get_x() + bar.get_width() / 2, v + sd),
                          xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.4)

    save_fig(fig, "05_esucesso_e_composicao_uwm1000")

    # =========================================================================
    # FIG 6: REFERENCIA DE CANAL — B (Subaquatico) vs A (Z1 Multi-Hop) vs Superficie RF
    # =========================================================================
    fig, (ax_c1, ax_c2) = plt.subplots(1, 2, figsize=(12.0, 4.5))
    cx4 = list(range(len(INTERVALS_CORE)))
    cl4 = [f"{s}s" for s in INTERVALS_CORE]
    ref_tags = ["UWM1000_CSMA", "AIR_CSMA", "SUP_AIR_CSMA"]
    ref_lbls = [
        "B: Subaquático UWM1000 (Multi-Hop)",
        "A: Subaquático Z1/CC2420 (Multi-Hop)",
        "Ref: Superfície RF 2,4 GHz (1 Salto)",
    ]
    ref_cols = ["#1f5a99", "#7f7f7f", "#9467bd"]

    for idx, (tag, lbl, col) in enumerate(zip(ref_tags, ref_lbls, ref_cols)):
        vals = [all_metrics[tag][s]["pdr_percent"] for s in INTERVALS_CORE]
        sds = [all_metrics[tag][s]["sd"]["pdr_percent"] for s in INTERVALS_CORE]
        off = (idx - 1) * 0.26
        ax_c1.bar([p + off for p in cx4], vals, yerr=sds, capsize=2.5,
                  error_kw=dict(ecolor="#222", lw=0.8), width=0.26, color=col, label=lbl)
    ax_c1.set_title("(a) Isolamento Canal vs. Hardware: PDR (%)")
    ax_c1.set_xlabel("Intervalo de Transmissão")
    ax_c1.set_ylabel("PDR (%)")
    ax_c1.set_xticks(cx4)
    ax_c1.set_xticklabels(cl4)
    ax_c1.set_ylim(0, 128)
    ax_c1.set_yticks([0, 20, 40, 60, 80, 100])
    ax_c1.legend(fontsize=7.7, loc="upper left")

    for idx, (tag, lbl, col) in enumerate(zip(ref_tags, ref_lbls, ref_cols)):
        vals = [all_metrics[tag][s]["total_6nodes_energy_J"] for s in INTERVALS_CORE]
        sds = [all_metrics[tag][s]["sd"]["total_6nodes_energy_J"] for s in INTERVALS_CORE]
        off = (idx - 1) * 0.26
        bars = ax_c2.bar([p + off for p in cx4], vals, yerr=sds, capsize=2.5,
                         error_kw=dict(ecolor="#222", lw=0.8), width=0.26, color=col, label=lbl)
        for bar, v, sd in zip(bars, vals, sds):
            s_v = f"{v:.1f}" if v >= 10 else f"{v:.2f}"
            ax_c2.annotate(s_v, xy=(bar.get_x() + bar.get_width() / 2, v + sd), xytext=(0, 3),
                           textcoords="offset points", ha="center", fontsize=7.0, fontweight="bold")
    ax_c2.set_yscale("log")
    ax_c2.set_title("(b) Isolamento Canal vs. Hardware: Energia Total 6 Nós (J, Log)")
    ax_c2.set_xlabel("Intervalo de Transmissão")
    ax_c2.set_ylabel("Energia Total — 6 Nós (J, log)")
    ax_c2.set_xticks(cx4)
    ax_c2.set_xticklabels(cl4)
    ax_c2.set_ylim(0.5, 2200)
    ax_c2.legend(fontsize=7.6, loc="upper right")

    save_fig(fig, "06_comparativo_subaquatico_vs_superficie_mrm")

    # =========================================================================
    # FIG 7: COMPARATIVO GUILHERME (2024) — UWM1000 vs EVOLOGICS S2C R 42/65
    # =========================================================================
    d30 = all_metrics["UWM1000_CSMA"][30]
    fig, (ax_m1, ax_m2) = plt.subplots(1, 2, figsize=(12.2, 4.6))

    nids_all = ["1", "2", "3", "4", "5", "6"]
    nnames_all = ["Nó 1\n(Sink/CH)", "Nó 2\n(N1)", "Nó 3\n(N2)", "Nó 4\n(N3)", "Nó 5\n(N4)", "Nó 6\n(N5)"]
    xp6 = list(range(6))
    w_g = 0.20

    p_uwm = [d30["sink"]["power_W"]] + [d30["nodes"][n]["power_W"] for n in nids_all[1:]]
    p_uwm_sd = [d30["sink"]["sd"]["power_W"]] + [d30["nodes"][n]["sd"]["power_W"] for n in nids_all[1:]]
    p_s2c_sb = [d30["sink"]["s2c_standby_power_W"]] + [d30["nodes"][n]["s2c_standby_power_W"] for n in nids_all[1:]]
    p_s2c_ls = [d30["sink"]["s2c_listen_power_W"]] + [d30["nodes"][n]["s2c_listen_power_W"] for n in nids_all[1:]]
    p_guil = [GUILHERME_PUBLISHED["nodes"][n]["power_W"] for n in nids_all]

    ax_m1.bar([p - 1.5 * w_g for p in xp6], p_uwm, yerr=p_uwm_sd, capsize=2,
              error_kw=dict(ecolor="#111", lw=0.8), width=w_g, color="#1f5a99",
              label="Este Trabalho: UWM1000 + CSMA ($n = 5$)")
    ax_m1.bar([p - 0.5 * w_g for p in xp6], p_s2c_sb, width=w_g, color="#59a14f",
              label="EvoLogics S2C 250 m (Contraf. Standby)")
    ax_m1.bar([p + 0.5 * w_g for p in xp6], p_s2c_ls, width=w_g, color="#f28e2b",
              label="EvoLogics S2C 250 m (Contraf. Listen)")
    ax_m1.bar([p + 1.5 * w_g for p in xp6], p_guil, width=w_g, color="#9e9e9e", hatch="//", edgecolor="#444444",
              label="Guilherme (2024) Publicado (S2C R 42/65)")
    ax_m1.set_title("(a) Potência Média por Nó em 30 s (vs. Guilherme, 2024)")
    ax_m1.set_ylabel("Potência Elétrica Média (W)")
    ax_m1.set_xticks(xp6)
    ax_m1.set_xticklabels(nnames_all, fontsize=8.5)
    ax_m1.set_ylim(0, max(p_guil + p_s2c_ls) * 1.30)
    ax_m1.legend(fontsize=7.5, loc="upper right")

    e_uwm_J = [all_metrics["UWM1000_CSMA"][s]["total_network_energy_J"] for s in INTERVALS_SUB]
    e_s2c_sb_J = [all_metrics["UWM1000_CSMA"][s]["s2c_standby_sensors_mJ"] / 1000.0 for s in INTERVALS_SUB]
    e_s2c_ls_J = [all_metrics["UWM1000_CSMA"][s]["s2c_listen_sensors_mJ"] / 1000.0 for s in INTERVALS_SUB]

    b1 = ax_m2.bar([p - 0.26 for p in x_sub], e_uwm_J, width=0.26, color="#1f5a99",
                   label="LinkQuest UWM1000 (2,0 W TX / 8 mW Sleep)")
    b2 = ax_m2.bar(x_sub, e_s2c_sb_J, width=0.26, color="#59a14f",
                   label="EvoLogics S2C 250 m (5,5 W TX / 2,5 mW Standby)")
    b3 = ax_m2.bar([p + 0.26 for p in x_sub], e_s2c_ls_J, width=0.26, color="#f28e2b",
                   label="EvoLogics S2C 250 m (5,5 W TX / 145 mW Listen)")
    ax_m2.set_title("(b) Energia Total Contrafactual dos 5 Sensores (J)")
    ax_m2.set_xlabel("Intervalo de Transmissão")
    ax_m2.set_ylabel("Energia Total — 5 Sensores (J)")
    ax_m2.set_xticks(x_sub)
    ax_m2.set_xticklabels(lbl_sub)
    ax_m2.set_ylim(0, max(e_s2c_ls_J) * 1.24)
    ax_m2.legend(fontsize=7.5, loc="upper left")
    for grp, col in ((b1, "#1f5a99"), (b2, "#2e6b27"), (b3, "#b85d00")):
        for bar in grp:
            v = bar.get_height()
            ax_m2.annotate(f"{v:.0f}", xy=(bar.get_x() + bar.get_width() / 2, v), xytext=(0, 3),
                           textcoords="offset points", ha="center", va="bottom", fontsize=7.3,
                           fontweight="bold", color=col)

    save_fig(fig, "07_comparativo_mateus_evologics_vs_uwm1000")

    # =========================================================================
    # FIG 8: ESCALA DE HORAS E AUTONOMIA (12 V 10 Ah, DoD 80%): CSMA vs ALOHA
    # =========================================================================
    fig, (ax_h1, ax_h2) = plt.subplots(1, 2, figsize=(12.2, 4.6))
    hl = [r["label"] for r in hours_data]
    hp = list(range(len(hours_data)))

    e_slp = [r["e_day_sleep_J"] / 1000.0 for r in hours_data]
    e_rdc = [r["e_day_rdc_on_J"] / 1000.0 for r in hours_data]
    e_ardc = [r["e_day_aloha_rdc_J"] / 1000.0 for r in hours_data]
    e_aon = [r["e_day_aloha_on_J"] / 1000.0 for r in hours_data]

    wh = 0.20
    ax_h1.bar([p - 1.5 * wh for p in hp], e_slp, width=wh, color="#1b9e77", label="CSMA + Sleep Programado (8 mW)")
    ax_h1.bar([p - 0.5 * wh for p in hp], e_rdc, width=wh, color="#1f5a99", label="CSMA + ContikiMAC 24h (8 Hz)")
    ax_h1.bar([p + 0.5 * wh for p in hp], e_ardc, width=wh, color="#d62728", label="ALOHA-RDC 10% (PDR < 15%)")
    ax_h1.bar([p + 1.5 * wh for p in hp], e_aon, width=wh, color="#ff7f0e", label="ALOHA Always-On (RX 0,75 W)")
    ax_h1.set_yscale("log")
    ax_h1.set_title("(a) Energia Total Diária da Rede — 5 Sensores (kJ/dia, Log)")
    ax_h1.set_xlabel("Intervalo de Amostragem Operacional (Horas)")
    ax_h1.set_ylabel("Consumo Diário Total (kJ/dia, log)")
    ax_h1.set_xticks(hp)
    ax_h1.set_xticklabels(hl)
    ax_h1.set_ylim(1.5, 4500)
    ax_h1.legend(fontsize=7.4, loc="upper center", ncol=2)

    d_slp_med = [r["days_bat_sleep_dod80"] for r in hours_data]
    d_slp_n4 = [r["days_n4_sleep_dod80"] for r in hours_data]
    d_rdc_med = [r["days_bat_rdc_on_dod80"] for r in hours_data]
    d_aon = [r["days_aloha_on_dod80"] for r in hours_data]
    d_rdc_ac = [r["days_bat_rdc_on_ac_dod80"] for r in hours_data]

    b1 = ax_h2.bar([p - 1.5 * wh for p in hp], d_slp_med, width=wh, color="#1b9e77", label="CSMA Sleep 8 mW (Méd., Energest)")
    b2 = ax_h2.bar([p - 0.5 * wh for p in hp], d_slp_n4, width=wh, color="#66c2a5", edgecolor="#11664c",
                   label="CSMA Sleep 8 mW (N4, Energest)")
    b3 = ax_h2.bar([p + 0.5 * wh for p in hp], d_rdc_med, width=wh, color="#1f5a99", label="CSMA ContikiMAC 24h (Energest)")
    b4 = ax_h2.bar([p + 1.5 * wh for p in hp], d_aon, width=wh, color="#ff7f0e", label="ALOHA Always-On (Contínuo)")
    ax_h2.plot([p + 0.5 * wh for p in hp], d_rdc_ac, color="#08306b", marker="D", linestyle="none",
               markersize=4.8, label=f"CSMA 24h (Ajuste 7 kbps: {d_rdc_ac[0]:.0f}–{d_rdc_ac[-1]:.0f} d)")
    ax_h2.set_title("(b) Autonomia Teórica (DoD 80% = 345,6 kJ — Modelo Energest + 7 kbps)")
    ax_h2.set_xlabel("Intervalo de Amostragem Operacional (Horas)")
    ax_h2.set_ylabel("Autonomia Útil Estimada (dias)")
    ax_h2.set_xticks(hp)
    ax_h2.set_xticklabels(hl)
    ax_h2.set_ylim(0, 720)
    ax_h2.legend(fontsize=7.1, loc="upper center", ncol=2)

    for g_idx, (grp, col) in enumerate(((b1, "#11664c"), (b2, "#11664c"), (b3, "#1f5a99"), (b4, "#b85d00"))):
        for i_b, bar in enumerate(grp):
            v = bar.get_height()
            y_top = max(v, d_rdc_ac[i_b]) if g_idx == 2 else v
            lbl = f"{v:.1f}d" if v < 10 else f"{v:.0f}d"
            dx = -3 if g_idx == 0 else (3 if g_idx == 1 else 0)
            dy = 10 if g_idx == 0 else (6 if g_idx == 2 else 3)
            ax_h2.annotate(lbl, xy=(bar.get_x() + bar.get_width() / 2, y_top), xytext=(dx, dy),
                           textcoords="offset points", ha="center", fontsize=6.8, fontweight="bold", color=col)

    save_fig(fig, "08_escala_horas_e_autonomia_12v")

    return saved_files


if __name__ == "__main__":
    print(">>> Agregando 120 replicacoes multi-semente (n = 5, A pareada a B) e gerando graficos padrao IEEE...")
    all_metrics = load_all_multiseed()
    air_sent_c2 = {s: all_metrics["UWM1000_ALOHA_ON"][s]["air_sent_per_l7_tx"] for s in INTERVALS_SUB}
    aloha_7k = compute_pure_aloha_7kbps_model(
        avg_hops=all_metrics["UWM1000_CSMA"][8]["avg_hops_delivered"],
        air_sent_per_pkt=air_sent_c2,
    )
    hours_data = compute_hours_projection(
        all_metrics["UWM1000_CSMA"],
        metrics_aloha_on=all_metrics["UWM1000_ALOHA_ON"],
        metrics_aloha_rdc=all_metrics["UWM1000_ALOHA_RDC"],
    )

    with open(os.path.join(RESULTS_DIR, "modelo_analitico_aloha_7kbps.json"), "w") as jf:
        json.dump(aloha_7k, jf, indent=2)
    with open(os.path.join(RESULTS_DIR, "projecao_horas_autonomia.json"), "w") as jf:
        json.dump(hours_data, jf, indent=2)

    md_file, csv_file = generate_tables(all_metrics, aloha_7k, hours_data)
    plot_files = generate_plots(all_metrics, aloha_7k, hours_data)

    print("\n" + "=" * 92)
    print(" ARQUIVOS MULTI-SEMENTE (120 EXECUCOES + A PAREADA) GERADOS:")
    print("=" * 92)
    print(f"  [Tabelas Markdown] : {md_file}")
    print(f"  [Planilha CSV]     : {csv_file}")
    for pf in sorted(plot_files):
        print(f"  [Grafico]          : {pf}")
    print("=" * 92)
