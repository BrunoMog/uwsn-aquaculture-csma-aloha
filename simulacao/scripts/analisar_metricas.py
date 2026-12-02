#!/usr/bin/env python3
"""
Script de Analise de Metricas Multi-Semente para UWSN em Piscicultura (IF747)
Matriz Experimental Completa (n = 5 sementes independentes):
  - A    (AIR_CSMA):          MRM Subaquatico | Ref. Energetica Z1/CC2420 | CSMA + ContikiMAC 8 Hz
  - B    (UWM1000_CSMA):      MRM Subaquatico | LinkQuest UWM1000         | CSMA + ContikiMAC 8 Hz
  - B_ON (UWM1000_CSMA_ON):   MRM Subaquatico | LinkQuest UWM1000         | CSMA + NullRDC Always-On
  - C1   (UWM1000_ALOHA_RDC): MRM Subaquatico | LinkQuest UWM1000         | Pure ALOHA + AlohaRDC 10%
  - C2   (UWM1000_ALOHA_ON):  MRM Subaquatico | LinkQuest UWM1000         | Pure ALOHA + AlohaAlwaysOn
  - REF  (SUP_AIR_CSMA):      MRM RF 2.4 GHz  | Z1/CC2420 (Superficie)    | CSMA + ContikiMAC 8 Hz
  - Contrafactual & Publicado: Guilherme (2024) — EvoLogics S2C R 42/65, 30 s.
"""

import sys
import os
import re
import math
import json
from collections import defaultdict

# ---------------------------------------------------------------------------
# Parametros Fisicos dos Datasheets Oficiais
# ---------------------------------------------------------------------------
UWM1000_PAYLOAD_BYTES = 24
UWM1000_PAYLOAD_BITS = UWM1000_PAYLOAD_BYTES * 8  # 192 bits
UWM1000_PAYLOAD_BPS = 7000.0                      # 7 kbps (datasheet UWM1000)
CC2420_PHY_BPS = 250000.0                         # 250 kbps (IEEE 802.15.4)
CC2420_MIN_FRAME_BYTES = 43                       # contikimac_framer padding
WATER_SOUND_SPEED_MS = 1500.0
MEAN_HOP_DISTANCE_M = 24.1

UWM1000_SERIALIZATION_MS = (UWM1000_PAYLOAD_BITS / UWM1000_PAYLOAD_BPS) * 1000.0  # 27.43 ms
CC2420_PAYLOAD_TX_MS = (UWM1000_PAYLOAD_BITS / CC2420_PHY_BPS) * 1000.0           # 0.768 ms
CC2420_FRAME_TX_MS = (CC2420_MIN_FRAME_BYTES * 8 / CC2420_PHY_BPS) * 1000.0       # 1.376 ms
WATER_PROP_DELAY_MS = (MEAN_HOP_DISTANCE_M / WATER_SOUND_SPEED_MS) * 1000.0       # 16.07 ms

UWM1000_ACOUSTIC_DELAY_PER_HOP_MS = UWM1000_SERIALIZATION_MS + WATER_PROP_DELAY_MS  # 43.50 ms

MODEM_PROFILES_MW = {
    "UWM1000": {
        "name": "LinkQuest SoundLink UWM1000",
        "tx": 2000.0,     # Transmit Mode (Omni 210 deg): 2.0 W
        "rx": 750.0,      # Receive Mode: 0.75 W
        "sleep": 8.0,     # Sleep Mode: 8 mW
        "mcu_cpu": 1.8,   # Z1 MSP430F2617 @ 3.6 V
        "mcu_lpm": 0.00216,
    },
    "AIR": {
        "name": "Zolertia Z1 CC2420 (Ref. Nativa)",
        "tx": 62.64,
        "rx": 67.68,
        "sleep": 0.000072,
        "mcu_cpu": 1.8,
        "mcu_lpm": 0.00216,
    },
    "S2C_R_42_65_250M": {
        "name": "EvoLogics S2C R 42/65 (250 m / Standby)",
        "tx": 5500.0,
        "rx": 800.0,
        "sleep": 2.5,
        "mcu_cpu": 1.8,
        "mcu_lpm": 0.00216,
    },
    "S2C_R_42_65_LISTEN": {
        "name": "EvoLogics S2C R 42/65 (250 m / Listen 145 mW)",
        "tx": 5500.0,
        "rx": 800.0,
        "sleep": 145.0,
        "mcu_cpu": 1.8,
        "mcu_lpm": 0.00216,
    },
}

# Dados exatos publicados na Tabela II e Secao III-C de Guilherme (2024)
GUILHERME_PUBLISHED = {
    "author": "Mateus Galdino de Lima Guilherme",
    "short": "Guilherme (2024)",
    "device": "EvoLogics S2C R 42/65",
    "mote": "Tmote Sky (TelosB)",
    "interval_sec": 30,
    "pdr_percent": 88.0,
    "mrm_frequency_mhz": 0.05,
    "effective_hops": 1,
    "nodes": {
        "1": {"role": "Clusterhead (Sink)", "power_W": 0.82, "power_sd_W": 0.51, "energy_J": 15.19, "energy_sd_J": 14.29},
        "2": {"role": "No 2 (500 m)",       "power_W": 0.32, "power_sd_W": 0.25, "energy_J": 3.10,  "energy_sd_J": 2.78},
        "3": {"role": "No 3 (500 m)",       "power_W": 0.34, "power_sd_W": 0.27, "energy_J": 2.56,  "energy_sd_J": 1.91},
        "4": {"role": "No 4 (1000 m)",      "power_W": 0.30, "power_sd_W": 0.23, "energy_J": 2.91,  "energy_sd_J": 2.57},
        "5": {"role": "No 5 (1000 m)",      "power_W": 0.29, "power_sd_W": 0.22, "energy_J": 2.93,  "energy_sd_J": 2.57},
        "6": {"role": "No 6 (1000 m)",      "power_W": 0.34, "power_sd_W": 0.25, "energy_J": 2.79,  "energy_sd_J": 2.34},
    },
}

NODE_LABELS = {
    1: "Sink (Borda do Tanque)",
    2: "N1 (3 saltos)",
    3: "N2 (2 saltos)",
    4: "N3 (2 saltos)",
    5: "N4 (1 salto - Relay)",
    6: "N5 (1 salto - Relay)",
}


def mean_sd(values):
    """Retorna (media, desvio_padrao_amostral) para uma lista de floats finitos."""
    vals = [v for v in values if v is not None and not math.isinf(v) and not math.isnan(v)]
    n = len(vals)
    if n == 0:
        return 0.0, 0.0
    m = sum(vals) / n
    if n == 1:
        return m, 0.0
    var = sum((x - m) ** 2 for x in vals) / (n - 1)
    return m, math.sqrt(var)


def jain_index(values):
    """Calcula o Indice de Justica de Jain J(x) = (sum x)^2 / (n * sum x^2)."""
    vals = [float(v) for v in values if v is not None and not math.isnan(v) and not math.isinf(v)]
    n = len(vals)
    if n == 0:
        return 0.0
    s1 = sum(vals)
    s2 = sum(v * v for v in vals)
    if s2 <= 0.0:
        return 0.0
    return (s1 * s1) / (n * s2)


def eval_profile_energy_mJ(times_ms, profile_key):
    p = MODEM_PROFILES_MW[profile_key]
    tx_s = times_ms["tx_ms"] / 1000.0
    rx_s = times_ms["rx_ms"] / 1000.0
    sl_s = times_ms["sleep_ms"] / 1000.0
    cpu_s = times_ms["cpu_ms"] / 1000.0
    lpm_s = times_ms["lpm_ms"] / 1000.0

    e_tx = p["tx"] * tx_s
    e_rx = p["rx"] * rx_s
    e_sleep = p["sleep"] * sl_s
    e_mcu = p["mcu_cpu"] * cpu_s + p["mcu_lpm"] * lpm_s
    e_dyn = e_tx + e_rx
    e_tot = e_dyn + e_sleep + e_mcu
    return {
        "tx_mJ": e_tx,
        "rx_mJ": e_rx,
        "sleep_mJ": e_sleep,
        "mcu_mJ": e_mcu,
        "dynamic_mJ": e_dyn,
        "total_mJ": e_tot,
    }


def extract_time_series(filepath, profile_key=None):
    """
    Extrai series temporais de energia acumulada E(t) em Joules por no (1..6)
    a partir dos registros [SENSOR TX] e [SINK ENERGY] sem sobrecarga no firmware.
    """
    series = defaultdict(list)  # node_id -> list of (time_s, energy_J)

    re_init = re.compile(r"modem=([^,\s\)]+)")
    re_tx = re.compile(
        r"^(\d+)\s+\[ID:\d+\]\s+\[SENSOR TX\]\s+node=(\d+)\s+seq=\d+\s+.*?"
        r"energy_uJ=(\d+)\s+tx_ms=(\d+)\s+rx_ms=(\d+)\s+sleep_ms=(\d+)\s+cpu_ms=(\d+)\s+lpm_ms=(\d+)"
    )
    re_sink = re.compile(
        r"^(\d+)\s+\[ID:\d+\]\s+\[SINK ENERGY\]\s+node=(\d+)\s+time=\d+\s+"
        r"energy_uJ=(\d+)\s+tx_ms=(\d+)\s+rx_ms=(\d+)\s+sleep_ms=(\d+)\s+cpu_ms=(\d+)\s+lpm_ms=(\d+)"
    )

    detected_profile = profile_key
    with open(filepath, "r", errors="ignore") as f:
        for line in f:
            if detected_profile is None and "[SENSOR INIT]" in line:
                mi = re_init.search(line)
                if mi:
                    detected_profile = "UWM1000" if "UWM1000" in mi.group(1) else "AIR"
            m = re_tx.search(line) or re_sink.search(line)
            if m:
                t_s = int(m.group(1)) / 1e6
                nid = int(m.group(2))
                prof = detected_profile or "UWM1000"
                times = {
                    "tx_ms": int(m.group(4)),
                    "rx_ms": int(m.group(5)),
                    "sleep_ms": int(m.group(6)),
                    "cpu_ms": int(m.group(7)),
                    "lpm_ms": int(m.group(8)),
                }
                e_J = eval_profile_energy_mJ(times, prof)["total_mJ"] / 1000.0
                series[nid].append((t_s, e_J))

    return {nid: pts for nid, pts in sorted(series.items())}


def parse_log(filepath, save_json=None, is_underwater=None, profile_override=None, quiet=False):
    bname = os.path.basename(filepath).lower()
    if is_underwater is None:
        is_underwater = ("superficie" not in bname) and ("sup_air" not in bname)

    detected_modem = None
    detected_mac = "CSMA"
    detected_rdc = "ContikiMAC"
    detected_cca = 1

    tx_times = {}
    tx_packets = defaultdict(set)
    rx_unique = defaultdict(set)
    rx_records = defaultdict(list)
    all_latencies = []
    all_radio_latencies = []
    hop_latencies = defaultdict(list)
    node_last_energy_mJ = defaultdict(float)
    node_last_times_ms = {}
    node_last_mac = {}
    node_parent_seen = {}
    node_parent_changes = defaultdict(int)
    first_tx_us = None
    last_event_us = 0

    re_init = re.compile(
        r"\[SENSOR INIT\].*?modem=([^,\s\)]+)(?:,\s*mac=([^,\s\)]+),\s*rdc=([^,\s\)]+),\s*hw_cca=(\d+))?"
    )
    re_tx = re.compile(
        r"^(\d+)\s+\[ID:\d+\]\s+\[SENSOR TX\]\s+node=(\d+)\s+seq=(\d+)\s+.*?"
        r"energy_(?:uJ|mJ)=(\d+)"
        r"(?:\s+tx_ms=(\d+)\s+rx_ms=(\d+)\s+sleep_ms=(\d+)\s+cpu_ms=(\d+)\s+lpm_ms=(\d+))?"
        r"(?:\s+mac_req=(\d+)\s+mac_att=(\d+)\s+mac_ok=(\d+)\s+mac_noack=(\d+)\s+mac_col=(\d+)\s+mac_rex=(\d+)\s+mac_drop=(\d+))?"
    )
    re_rx = re.compile(
        r"^(\d+)\s+\[ID:\d+\]\s+\[SINK RECV\]\s+total=(\d+)\s+node=(\d+)\s+seq=(\d+)\s+"
        r"hops=(\d+)\s+latency_ms=(\d+)\s+.*?energy_node_(?:uJ|mJ)=(\d+)"
    )
    re_sink_e = re.compile(
        r"^(\d+)\s+\[ID:\d+\]\s+\[SINK ENERGY\]\s+node=(\d+)\s+time=(\d+)\s+"
        r"energy_uJ=(\d+)\s+tx_ms=(\d+)\s+rx_ms=(\d+)\s+sleep_ms=(\d+)\s+cpu_ms=(\d+)\s+lpm_ms=(\d+)"
        r"(?:\s+mac_req=(\d+)\s+mac_att=(\d+)\s+mac_ok=(\d+)\s+mac_noack=(\d+)\s+mac_col=(\d+)\s+mac_rex=(\d+)\s+mac_drop=(\d+))?"
    )
    re_link = re.compile(r"^(\d+)\s+\[ID:(\d+)\]\s+#L\s+(\d+)\s+1\b")

    # Pass 1: detectar banner para definir profile_key e delay_per_hop_ms com precisao
    with open(filepath, "r", errors="ignore") as f:
        for line in f:
            mi = re_init.search(line)
            if mi:
                detected_modem = mi.group(1)
                if mi.group(2):
                    detected_mac = mi.group(2)
                    detected_rdc = mi.group(3)
                    detected_cca = int(mi.group(4))
                break

    if profile_override:
        profile_key = profile_override
    elif detected_modem:
        profile_key = "UWM1000" if "UWM1000" in detected_modem else "AIR"
    else:
        profile_key = "UWM1000" if is_underwater else "AIR"

    # Atraso acustico analitico aplica-se apenas quando o modem acustico UWM1000 e modelado
    delay_per_hop_ms = UWM1000_ACOUSTIC_DELAY_PER_HOP_MS if profile_key == "UWM1000" else 0.0

    with open(filepath, "r", errors="ignore") as f:
        for line in f:
            line = line.strip()
            m_tx = re_tx.search(line)
            if m_tx:
                sim_us = int(m_tx.group(1))
                node = int(m_tx.group(2))
                seq = int(m_tx.group(3))
                energy_val = float(m_tx.group(4))
                energy_mJ = energy_val / 1000.0 if "energy_uJ=" in line else energy_val

                if first_tx_us is None:
                    first_tx_us = sim_us
                last_event_us = max(last_event_us, sim_us)
                tx_packets[node].add(seq)
                if (node, seq) not in tx_times:
                    tx_times[(node, seq)] = sim_us
                node_last_energy_mJ[node] = max(node_last_energy_mJ[node], energy_mJ)

                if m_tx.group(5) is not None:
                    node_last_times_ms[node] = {
                        "tx_ms": int(m_tx.group(5)),
                        "rx_ms": int(m_tx.group(6)),
                        "sleep_ms": int(m_tx.group(7)),
                        "cpu_ms": int(m_tx.group(8)),
                        "lpm_ms": int(m_tx.group(9)),
                    }
                if m_tx.group(10) is not None:
                    node_last_mac[node] = {
                        "req": int(m_tx.group(10)),
                        "att": int(m_tx.group(11)),
                        "ok": int(m_tx.group(12)),
                        "noack": int(m_tx.group(13)),
                        "col": int(m_tx.group(14)),
                        "rex": int(m_tx.group(15)),
                        "drop": int(m_tx.group(16)),
                    }
                continue

            m_sink = re_sink_e.search(line)
            if m_sink:
                sim_us = int(m_sink.group(1))
                node = int(m_sink.group(2))
                energy_mJ = float(m_sink.group(4)) / 1000.0
                last_event_us = max(last_event_us, sim_us)
                node_last_energy_mJ[node] = max(node_last_energy_mJ[node], energy_mJ)
                node_last_times_ms[node] = {
                    "tx_ms": int(m_sink.group(5)),
                    "rx_ms": int(m_sink.group(6)),
                    "sleep_ms": int(m_sink.group(7)),
                    "cpu_ms": int(m_sink.group(8)),
                    "lpm_ms": int(m_sink.group(9)),
                }
                if m_sink.group(10) is not None:
                    node_last_mac[node] = {
                        "req": int(m_sink.group(10)),
                        "att": int(m_sink.group(11)),
                        "ok": int(m_sink.group(12)),
                        "noack": int(m_sink.group(13)),
                        "col": int(m_sink.group(14)),
                        "rex": int(m_sink.group(15)),
                        "drop": int(m_sink.group(16)),
                    }
                continue

            m_rx = re_rx.search(line)
            if m_rx:
                sim_us = int(m_rx.group(1))
                node = int(m_rx.group(3))
                seq = int(m_rx.group(4))
                hops = int(m_rx.group(5))
                mote_lat_ms = float(m_rx.group(6))
                energy_val = float(m_rx.group(7))
                energy_mJ = energy_val / 1000.0 if "energy_node_uJ=" in line else energy_val

                last_event_us = max(last_event_us, sim_us)
                node_last_energy_mJ[node] = max(node_last_energy_mJ[node], energy_mJ)

                if seq in rx_unique[node]:
                    continue
                rx_unique[node].add(seq)

                if (node, seq) in tx_times:
                    radio_lat_ms = max(1.0, (sim_us - tx_times[(node, seq)]) / 1000.0)
                else:
                    radio_lat_ms = max(1.0, mote_lat_ms)

                total_lat_ms = radio_lat_ms + (hops * delay_per_hop_ms)
                rx_records[node].append({
                    "seq": seq,
                    "hops": hops,
                    "radio_lat_ms": radio_lat_ms,
                    "total_lat_ms": total_lat_ms,
                    "energy_mJ": energy_mJ,
                })
                all_radio_latencies.append(radio_lat_ms)
                all_latencies.append(total_lat_ms)
                hop_latencies[hops].append(total_lat_ms)
                continue

            m_lnk = re_link.search(line)
            if m_lnk:
                nid = int(m_lnk.group(2))
                parent = int(m_lnk.group(3))
                if nid in node_parent_seen:
                    if node_parent_seen[nid] != parent:
                        node_parent_changes[nid] += 1
                        node_parent_seen[nid] = parent
                else:
                    node_parent_seen[nid] = parent

    sensor_ids = sorted(tx_packets.keys() | rx_unique.keys())
    total_tx = sum(len(tx_packets[n]) for n in sensor_ids)
    total_rx = sum(len(rx_unique[n]) for n in sensor_ids)
    total_hops_delivered = sum(h * len(l_list) for h, l_list in hop_latencies.items())
    pdr = min(100.0, (total_rx / total_tx * 100.0)) if total_tx > 0 else 0.0

    mean_latency, jitter = mean_sd(all_latencies)
    mean_radio_latency, _ = mean_sd(all_radio_latencies)
    min_latency = min(all_latencies) if all_latencies else 0.0
    max_latency = max(all_latencies) if all_latencies else 0.0

    measured_windows_s = [
        (node_last_times_ms[n]["cpu_ms"] + node_last_times_ms[n]["lpm_ms"]) / 1000.0
        for n in sensor_ids
        if n in node_last_times_ms
    ]
    if measured_windows_s:
        window_sec = sum(measured_windows_s) / len(measured_windows_s)
    else:
        window_sec = max(1.0, (last_event_us - (first_tx_us or 25000000)) / 1000000.0)

    node_stats = {}
    sensor_e_tx_mJ = 0.0
    sensor_e_rx_mJ = 0.0
    sensor_e_sleep_mJ = 0.0
    sensor_e_mcu_mJ = 0.0
    sensor_e_dyn_mJ = 0.0
    sensor_e_total_mJ = 0.0
    s2c_standby_sensors_mJ = 0.0
    s2c_listen_sensors_mJ = 0.0

    sum_tx_ms = 0.0
    sum_rx_ms = 0.0
    sum_sleep_ms = 0.0

    mac_totals = {"req": 0, "att": 0, "ok": 0, "noack": 0, "col": 0, "rex": 0, "drop": 0}
    total_parent_changes = 0

    for n in sensor_ids:
        n_tx = len(tx_packets[n])
        n_rx = len(rx_unique[n])
        n_pdr = min(100.0, (n_rx / n_tx * 100.0)) if n_tx > 0 else 0.0
        n_lats = [r["total_lat_ms"] for r in rx_records[n]]
        n_hops = [r["hops"] for r in rx_records[n]]
        n_avg_lat = sum(n_lats) / len(n_lats) if n_lats else 0.0
        n_avg_hops = sum(n_hops) / len(n_hops) if n_hops else 0.0

        times = node_last_times_ms.get(n)
        if times:
            bd = eval_profile_energy_mJ(times, profile_key)
            n_win_s = max(1.0, (times["cpu_ms"] + times["lpm_ms"]) / 1000.0)
            n_energy = bd["total_mJ"]
            n_dyn = bd["dynamic_mJ"]
            bd_s2c_sb = eval_profile_energy_mJ(times, "S2C_R_42_65_250M")
            bd_s2c_ls = eval_profile_energy_mJ(times, "S2C_R_42_65_LISTEN")
            s2c_standby_sensors_mJ += bd_s2c_sb["total_mJ"]
            s2c_listen_sensors_mJ += bd_s2c_ls["total_mJ"]

            t_sum = max(1.0, times["tx_ms"] + times["rx_ms"] + times["sleep_ms"])
            d_tx_pct = 100.0 * times["tx_ms"] / t_sum
            d_rx_pct = 100.0 * times["rx_ms"] / t_sum
            d_sl_pct = 100.0 * times["sleep_ms"] / t_sum
            sum_tx_ms += times["tx_ms"]
            sum_rx_ms += times["rx_ms"]
            sum_sleep_ms += times["sleep_ms"]
        else:
            n_win_s = window_sec
            n_energy = node_last_energy_mJ[n]
            bd = {"tx_mJ": 0.0, "rx_mJ": 0.0, "sleep_mJ": 0.0, "mcu_mJ": 0.0, "dynamic_mJ": n_energy, "total_mJ": n_energy}
            bd_s2c_sb = {"total_mJ": 0.0}
            bd_s2c_ls = {"total_mJ": 0.0}
            n_dyn = n_energy
            d_tx_pct = d_rx_pct = d_sl_pct = 0.0

        n_power_mW = n_energy / n_win_s
        n_e_succ_total = (n_energy / n_rx) if n_rx > 0 else float("inf")
        n_e_succ_dyn = (n_dyn / n_rx) if n_rx > 0 else float("inf")

        sensor_e_tx_mJ += bd["tx_mJ"]
        sensor_e_rx_mJ += bd["rx_mJ"]
        sensor_e_sleep_mJ += bd["sleep_mJ"]
        sensor_e_mcu_mJ += bd["mcu_mJ"]
        sensor_e_dyn_mJ += n_dyn
        sensor_e_total_mJ += n_energy

        nm = node_last_mac.get(n, {"req": 0, "att": 0, "ok": 0, "noack": 0, "col": 0, "rex": 0, "drop": 0})
        for k in mac_totals:
            mac_totals[k] += nm[k]
        p_chg = node_parent_changes.get(n, 0)
        total_parent_changes += p_chg

        node_stats[n] = {
            "label": NODE_LABELS.get(n, f"No {n}"),
            "tx": n_tx,
            "rx": n_rx,
            "pdr": n_pdr,
            "avg_hops": n_avg_hops,
            "avg_latency_ms": n_avg_lat,
            "window_sec": n_win_s,
            "energy_mJ": n_energy,
            "energy_J": n_energy / 1000.0,
            "power_mW": n_power_mW,
            "power_W": n_power_mW / 1000.0,
            "e_tx_mJ": bd["tx_mJ"],
            "e_rx_mJ": bd["rx_mJ"],
            "e_sleep_mJ": bd["sleep_mJ"],
            "e_mcu_mJ": bd["mcu_mJ"],
            "e_tx_J": bd["tx_mJ"] / 1000.0,
            "e_rx_J": bd["rx_mJ"] / 1000.0,
            "e_sleep_J": bd["sleep_mJ"] / 1000.0,
            "e_mcu_J": bd["mcu_mJ"] / 1000.0,
            "e_dynamic_mJ": n_dyn,
            "e_sucesso_mJ": n_e_succ_total,
            "e_sucesso_dinamico_mJ": n_e_succ_dyn,
            "duty_tx_pct": d_tx_pct,
            "duty_rx_pct": d_rx_pct,
            "duty_sleep_pct": d_sl_pct,
            "mac_req": nm["req"],
            "mac_att": nm["att"],
            "mac_ok": nm["ok"],
            "mac_noack": nm["noack"],
            "mac_col": nm["col"],
            "mac_rex": nm["rex"],
            "mac_drop": nm["drop"],
            "parent_changes": p_chg,
            "s2c_standby_energy_mJ": bd_s2c_sb["total_mJ"],
            "s2c_standby_power_W": (bd_s2c_sb["total_mJ"] / n_win_s) / 1000.0,
            "s2c_listen_energy_mJ": bd_s2c_ls["total_mJ"],
            "s2c_listen_power_W": (bd_s2c_ls["total_mJ"] / n_win_s) / 1000.0,
        }

    sink_stats = None
    if 1 in node_last_times_ms:
        st = node_last_times_ms[1]
        s_win_s = max(1.0, (st["cpu_ms"] + st["lpm_ms"]) / 1000.0)
        s_bd = eval_profile_energy_mJ(st, profile_key)
        s_s2c_sb = eval_profile_energy_mJ(st, "S2C_R_42_65_250M")
        s_s2c_ls = eval_profile_energy_mJ(st, "S2C_R_42_65_LISTEN")
        st_sum = max(1.0, st["tx_ms"] + st["rx_ms"] + st["sleep_ms"])
        sm = node_last_mac.get(1, {"req": 0, "att": 0, "ok": 0, "noack": 0, "col": 0, "rex": 0, "drop": 0})
        sink_stats = {
            "label": NODE_LABELS[1],
            "window_sec": s_win_s,
            "energy_mJ": s_bd["total_mJ"],
            "energy_J": s_bd["total_mJ"] / 1000.0,
            "power_mW": s_bd["total_mJ"] / s_win_s,
            "power_W": (s_bd["total_mJ"] / s_win_s) / 1000.0,
            "e_tx_mJ": s_bd["tx_mJ"],
            "e_rx_mJ": s_bd["rx_mJ"],
            "e_sleep_mJ": s_bd["sleep_mJ"],
            "e_mcu_mJ": s_bd["mcu_mJ"],
            "e_tx_J": s_bd["tx_mJ"] / 1000.0,
            "e_rx_J": s_bd["rx_mJ"] / 1000.0,
            "e_sleep_J": s_bd["sleep_mJ"] / 1000.0,
            "e_mcu_J": s_bd["mcu_mJ"] / 1000.0,
            "e_dynamic_mJ": s_bd["dynamic_mJ"],
            "duty_tx_pct": 100.0 * st["tx_ms"] / st_sum,
            "duty_rx_pct": 100.0 * st["rx_ms"] / st_sum,
            "duty_sleep_pct": 100.0 * st["sleep_ms"] / st_sum,
            "mac_req": sm["req"],
            "mac_att": sm["att"],
            "mac_ok": sm["ok"],
            "mac_noack": sm["noack"],
            "mac_col": sm["col"],
            "mac_rex": sm["rex"],
            "mac_drop": sm["drop"],
            "s2c_standby_energy_mJ": s_s2c_sb["total_mJ"],
            "s2c_standby_power_W": (s_s2c_sb["total_mJ"] / s_win_s) / 1000.0,
            "s2c_listen_energy_mJ": s_s2c_ls["total_mJ"],
            "s2c_listen_power_W": (s_s2c_ls["total_mJ"] / s_win_s) / 1000.0,
        }

    tot_radio_ms = max(1.0, sum_tx_ms + sum_rx_ms + sum_sleep_ms)
    duty_tx_pct = 100.0 * sum_tx_ms / tot_radio_ms
    duty_rx_pct = 100.0 * sum_rx_ms / tot_radio_ms
    duty_sleep_pct = 100.0 * sum_sleep_ms / tot_radio_ms

    mean_network_power_mW = sensor_e_total_mJ / window_sec
    total_6nodes_energy_mJ = sensor_e_total_mJ + (sink_stats["energy_mJ"] if sink_stats else 0.0)
    total_6nodes_power_mW = mean_network_power_mW + (sink_stats["power_mW"] if sink_stats else 0.0)

    e_sucesso_total_mJ = (sensor_e_total_mJ / total_rx) if total_rx > 0 else float("inf")
    e_sucesso_dinamico_mJ = (sensor_e_dyn_mJ / total_rx) if total_rx > 0 else float("inf")
    e_sucesso_por_salto_mJ = (sensor_e_dyn_mJ / total_hops_delivered) if total_hops_delivered > 0 else float("inf")
    e_sucesso_com_sink_mJ = (total_6nodes_energy_mJ / total_rx) if total_rx > 0 else float("inf")

    jain_pdr = jain_index([node_stats[n]["pdr"] for n in sensor_ids])
    jain_energy = jain_index([node_stats[n]["energy_J"] for n in sensor_ids])

    l2_per_l7_tx = (mac_totals["att"] / total_tx) if total_tx > 0 else 0.0
    l2_per_l7_rx = (mac_totals["att"] / total_rx) if total_rx > 0 else float("inf")
    mac_rexmit_pct = (100.0 * mac_totals["rex"] / mac_totals["att"]) if mac_totals["att"] > 0 else 0.0
    mac_drop_pct = (100.0 * mac_totals["drop"] / mac_totals["req"]) if mac_totals["req"] > 0 else 0.0

    summary = {
        "file": os.path.basename(filepath),
        "is_underwater": is_underwater,
        "modem_profile": profile_key,
        "modem_name": MODEM_PROFILES_MW[profile_key]["name"],
        "mac": detected_mac,
        "rdc": detected_rdc,
        "hw_cca": detected_cca,
        "acoustic_delay_per_hop_ms": delay_per_hop_ms,
        "window_sec": window_sec,
        "total_tx": total_tx,
        "total_rx": total_rx,
        "total_hops_delivered": total_hops_delivered,
        "avg_hops_delivered": (total_hops_delivered / total_rx) if total_rx > 0 else 0.0,
        "pdr_percent": pdr,
        "jain_pdr": jain_pdr,
        "jain_energy": jain_energy,
        "mean_latency_ms": mean_latency,
        "mean_radio_latency_ms": mean_radio_latency,
        "min_latency_ms": min_latency,
        "max_latency_ms": max_latency,
        "jitter_ms": jitter,
        "hop_latencies_ms": {str(h): sum(v) / len(v) for h, v in hop_latencies.items()},
        "hop_counts": {str(h): len(v) for h, v in hop_latencies.items()},
        # Energia Total em primeiro plano
        "total_network_energy_mJ": sensor_e_total_mJ,
        "total_network_energy_J": sensor_e_total_mJ / 1000.0,
        "total_6nodes_energy_mJ": total_6nodes_energy_mJ,
        "total_6nodes_energy_J": total_6nodes_energy_mJ / 1000.0,
        "mean_network_power_mW": mean_network_power_mW,
        "mean_network_power_W": mean_network_power_mW / 1000.0,
        "total_6nodes_power_mW": total_6nodes_power_mW,
        "total_6nodes_power_W": total_6nodes_power_mW / 1000.0,
        "mean_node_power_W": (mean_network_power_mW / max(1, len(sensor_ids))) / 1000.0,
        "sensor_e_tx_mJ": sensor_e_tx_mJ,
        "sensor_e_rx_mJ": sensor_e_rx_mJ,
        "sensor_e_sleep_mJ": sensor_e_sleep_mJ,
        "sensor_e_mcu_mJ": sensor_e_mcu_mJ,
        "sensor_e_tx_J": sensor_e_tx_mJ / 1000.0,
        "sensor_e_rx_J": sensor_e_rx_mJ / 1000.0,
        "sensor_e_sleep_J": sensor_e_sleep_mJ / 1000.0,
        "sensor_e_mcu_J": sensor_e_mcu_mJ / 1000.0,
        "dynamic_traffic_energy_mJ": sensor_e_dyn_mJ,
        "duty_tx_pct": duty_tx_pct,
        "duty_rx_pct": duty_rx_pct,
        "duty_sleep_pct": duty_sleep_pct,
        # Estatisticas simetricas L2 MAC & Roteamento
        "mac_req": mac_totals["req"],
        "mac_att": mac_totals["att"],
        "mac_ok": mac_totals["ok"],
        "mac_noack": mac_totals["noack"],
        "mac_col": mac_totals["col"],
        "mac_rex": mac_totals["rex"],
        "mac_drop": mac_totals["drop"],
        "l2_per_l7_tx": l2_per_l7_tx,
        "l2_per_l7_rx": l2_per_l7_rx,
        "mac_rexmit_pct": mac_rexmit_pct,
        "mac_drop_pct": mac_drop_pct,
        "route_parent_changes": total_parent_changes,
        # E_sucesso
        "e_sucesso_dinamico_mJ": e_sucesso_dinamico_mJ,
        "e_sucesso_por_salto_mJ": e_sucesso_por_salto_mJ,
        "e_sucesso_total_mJ": e_sucesso_total_mJ,
        "e_sucesso_com_sink_mJ": e_sucesso_com_sink_mJ,
        # Contrafactual EvoLogics S2C R 42/65
        "s2c_standby_sensors_mJ": s2c_standby_sensors_mJ,
        "s2c_listen_sensors_mJ": s2c_listen_sensors_mJ,
        "s2c_standby_esuc_J": (s2c_standby_sensors_mJ / total_rx) / 1000.0 if total_rx > 0 else float("inf"),
        "s2c_listen_esuc_J": (s2c_listen_sensors_mJ / total_rx) / 1000.0 if total_rx > 0 else float("inf"),
        "savings_s2c_standby_pct": (1.0 - sensor_e_total_mJ / s2c_standby_sensors_mJ) * 100.0 if s2c_standby_sensors_mJ > 0 else 0.0,
        "savings_s2c_listen_pct": (1.0 - sensor_e_total_mJ / s2c_listen_sensors_mJ) * 100.0 if s2c_listen_sensors_mJ > 0 else 0.0,
        "sink": sink_stats,
        "nodes": {str(k): v for k, v in node_stats.items()},
    }

    if not quiet:
        print(
            f"  [parse] {os.path.basename(filepath)} ({detected_mac}/{detected_rdc}, cca={detected_cca}): "
            f"PDR={pdr:.2f}%, E5={sensor_e_total_mJ/1000:.2f}J, E6={total_6nodes_energy_mJ/1000:.2f}J, "
            f"DutyRX={duty_rx_pct:.1f}%, MACatt={mac_totals['att']}"
        )

    if save_json:
        with open(save_json, "w") as jf:
            json.dump(summary, jf, indent=2)

    return summary


def aggregate_runs(runs):
    """Agrega N execucoes independentes (sementes diferentes) em media e desvio-padrao."""
    n_runs = len(runs)
    scalar_keys = [
        "window_sec", "total_tx", "total_rx", "total_hops_delivered", "avg_hops_delivered",
        "pdr_percent", "jain_pdr", "jain_energy",
        "mean_latency_ms", "mean_radio_latency_ms", "jitter_ms",
        "total_network_energy_mJ", "total_network_energy_J",
        "total_6nodes_energy_mJ", "total_6nodes_energy_J",
        "mean_network_power_mW", "mean_network_power_W",
        "total_6nodes_power_mW", "total_6nodes_power_W", "mean_node_power_W",
        "sensor_e_tx_mJ", "sensor_e_rx_mJ", "sensor_e_sleep_mJ", "sensor_e_mcu_mJ",
        "sensor_e_tx_J", "sensor_e_rx_J", "sensor_e_sleep_J", "sensor_e_mcu_J",
        "dynamic_traffic_energy_mJ",
        "duty_tx_pct", "duty_rx_pct", "duty_sleep_pct",
        "mac_req", "mac_att", "mac_ok", "mac_noack", "mac_col", "mac_rex", "mac_drop",
        "l2_per_l7_tx", "l2_per_l7_rx", "mac_rexmit_pct", "mac_drop_pct", "route_parent_changes",
        "e_sucesso_dinamico_mJ", "e_sucesso_por_salto_mJ", "e_sucesso_total_mJ", "e_sucesso_com_sink_mJ",
        "s2c_standby_sensors_mJ", "s2c_listen_sensors_mJ",
        "s2c_standby_esuc_J", "s2c_listen_esuc_J",
        "savings_s2c_standby_pct", "savings_s2c_listen_pct",
    ]
    agg = {
        "n_runs": n_runs,
        "is_underwater": runs[0]["is_underwater"],
        "modem_profile": runs[0]["modem_profile"],
        "modem_name": runs[0]["modem_name"],
        "mac": runs[0]["mac"],
        "rdc": runs[0]["rdc"],
        "hw_cca": runs[0]["hw_cca"],
        "sd": {},
    }
    for k in scalar_keys:
        m, sd = mean_sd([r[k] for r in runs])
        agg[k] = m
        agg["sd"][k] = sd

    # Latencia por salto (1, 2, 3)
    agg["hop_latencies_ms"] = {}
    agg["hop_latencies_sd_ms"] = {}
    for h in ["1", "2", "3"]:
        vals = [r["hop_latencies_ms"][h] for r in runs if h in r["hop_latencies_ms"]]
        if vals:
            m, sd = mean_sd(vals)
            agg["hop_latencies_ms"][h] = m
            agg["hop_latencies_sd_ms"][h] = sd

    # Sink
    sink_runs = [r["sink"] for r in runs if r.get("sink")]
    if sink_runs:
        agg["sink"] = {"label": NODE_LABELS[1], "sd": {}}
        for sk in [
            "window_sec", "energy_mJ", "energy_J", "power_mW", "power_W",
            "e_tx_J", "e_rx_J", "e_sleep_J", "e_mcu_J",
            "duty_tx_pct", "duty_rx_pct", "duty_sleep_pct",
            "mac_req", "mac_att", "mac_ok", "mac_noack", "mac_col", "mac_rex", "mac_drop",
            "s2c_standby_power_W", "s2c_listen_power_W",
        ]:
            m, sd = mean_sd([s[sk] for s in sink_runs])
            agg["sink"][sk] = m
            agg["sink"]["sd"][sk] = sd

    # Nos sensores 2..6
    agg["nodes"] = {}
    for nid in ["2", "3", "4", "5", "6"]:
        n_runs_node = [r["nodes"][nid] for r in runs if nid in r["nodes"]]
        if not n_runs_node:
            continue
        nd = {"label": NODE_LABELS.get(int(nid), f"No {nid}"), "sd": {}}
        for nk in [
            "tx", "rx", "pdr", "avg_hops", "avg_latency_ms",
            "energy_mJ", "energy_J", "power_mW", "power_W",
            "e_tx_J", "e_rx_J", "e_sleep_J", "e_mcu_J",
            "duty_tx_pct", "duty_rx_pct", "duty_sleep_pct",
            "mac_req", "mac_att", "mac_ok", "mac_noack", "mac_col", "mac_rex", "mac_drop",
            "parent_changes",
            "e_sucesso_mJ", "e_sucesso_dinamico_mJ",
            "s2c_standby_power_W", "s2c_listen_power_W",
        ]:
            m, sd = mean_sd([x[nk] for x in n_runs_node])
            nd[nk] = m
            nd["sd"][nk] = sd
        agg["nodes"][nid] = nd

    return agg


def compute_pure_aloha_7kbps_model(avg_hops=1.80, n_sensors=5):
    """
    Modelo analitico complementar da janela de vulnerabilidade do Pure ALOHA
    comparando a taxa emulada do CC2420 (250 kbps) com o enlace acustico real
    do LinkQuest UWM1000 (7 kbps, payload de 24 B + propagacao acustica).

    Em Pure ALOHA, a probabilidade de ausencia de colisao em um dominio de
    colisao compartilhado com trafego agregado Poisson de taxa lambda_link eh:
        P_succ = exp(-2 * G),  onde G = lambda_link * T_frame
    e o throughput normalizado eh S = G * exp(-2 * G) (pico S_max = 1/(2e) = 18,39% em G = 0,5).
    Em meio acustico com atraso de propagacao nao desprezivel tau_p, a janela
    efetiva de vulnerabilidade expande-se para 2 * (T_frame + tau_p).
    """
    t_cc2420_s = CC2420_FRAME_TX_MS / 1000.0            # 1.376 ms (quadro 43 B @ 250 kbps)
    t_uwm_payload_s = UWM1000_SERIALIZATION_MS / 1000.0  # 27.43 ms (24 B @ 7 kbps)
    t_uwm_frame_s = (CC2420_MIN_FRAME_BYTES * 8 / UWM1000_PAYLOAD_BPS)  # 49.14 ms (43 B @ 7 kbps)
    tau_prop_s = WATER_PROP_DELAY_MS / 1000.0           # 16.07 ms (24.1 m / 1500 m/s)

    rows = []
    for sec in [1, 2, 4, 8, 30]:
        # Taxa nominal de transmissoes L2 por segundo na rede multi-hop (sem contar retransmissoes)
        lam_nominal = (n_sensors / float(sec)) * avg_hops
        # Com fator de retransmissoes basico de 1.3x (conservador) e nominal (1.0x)
        g_250 = lam_nominal * t_cc2420_s
        g_7k_pay = lam_nominal * t_uwm_payload_s
        g_7k_frm = lam_nominal * t_uwm_frame_s
        g_7k_eff = lam_nominal * (t_uwm_payload_s + tau_prop_s)

        # Probabilidade de sucesso em 1 tentativa (1 salto) e em 1.8 saltos
        p1_250 = math.exp(-2.0 * g_250) * 100.0
        p1_7k_pay = math.exp(-2.0 * g_7k_pay) * 100.0
        p1_7k_frm = math.exp(-2.0 * g_7k_frm) * 100.0
        p1_7k_eff = math.exp(-2.0 * g_7k_eff) * 100.0

        rows.append({
            "sec": sec,
            "lam_link_hz": lam_nominal,
            "G_250kbps": g_250,
            "G_7kbps_payload": g_7k_pay,
            "G_7kbps_frame": g_7k_frm,
            "G_7kbps_plus_prop": g_7k_eff,
            "P_no_col_250kbps_pct": p1_250,
            "P_no_col_7kbps_payload_pct": p1_7k_pay,
            "P_no_col_7kbps_frame_pct": p1_7k_frm,
            "P_no_col_7kbps_plus_prop_pct": p1_7k_eff,
            "P_col_250kbps_pct": 100.0 - p1_250,
            "P_col_7kbps_payload_pct": 100.0 - p1_7k_pay,
            "P_col_7kbps_plus_prop_pct": 100.0 - p1_7k_eff,
        })
    return {
        "scale_factor_payload": UWM1000_SERIALIZATION_MS / CC2420_PAYLOAD_TX_MS,
        "scale_factor_frame": (t_uwm_frame_s / t_cc2420_s),
        "t_cc2420_payload_ms": CC2420_PAYLOAD_TX_MS,
        "t_cc2420_frame_ms": CC2420_FRAME_TX_MS,
        "t_uwm_payload_ms": UWM1000_SERIALIZATION_MS,
        "t_uwm_frame_ms": t_uwm_frame_s * 1000.0,
        "tau_prop_ms": WATER_PROP_DELAY_MS,
        "intervals": rows,
    }


def compute_hours_projection(metrics_csma, metrics_aloha_on=None, metrics_aloha_rdc=None):
    """
    Projecao analitico-empirica em escala de horas (1h, 2h, 4h, 8h) com bateria
    LiFePO4 12 V 10 Ah (432 kJ nominal; 80% DoD = 345,6 kJ utilizavel por no),
    incluindo no medio, no gargalo (N4) e contraste com ALOHA Always-On / RDC.
    """
    ref = metrics_csma.get(30) or metrics_csma.get(8) or list(metrics_csma.values())[-1]

    e_dyn_pkt_mJ = ref["e_sucesso_dinamico_mJ"]
    p_rdc_on_5nodes_mW = ref["mean_network_power_mW"]
    p_n4_rdc_mW = ref["nodes"]["5"]["power_mW"]
    n4_ratio = p_n4_rdc_mW / max(1e-9, p_rdc_on_5nodes_mW / 5.0)
    lat_base_ms = ref["mean_latency_ms"]
    pdr_base_pct = min(99.5, max(96.0, ref["pdr_percent"]))

    # Potencias medias em 30s para ALOHA Always-On e ALOHA-RDC (por no medio)
    p_aloha_on_node_mW = (
        metrics_aloha_on[30]["mean_node_power_W"] * 1000.0
        if (metrics_aloha_on and 30 in metrics_aloha_on)
        else MODEM_PROFILES_MW["UWM1000"]["rx"]
    )
    p_aloha_rdc_node_mW = (
        metrics_aloha_rdc[30]["mean_node_power_W"] * 1000.0
        if (metrics_aloha_rdc and 30 in metrics_aloha_rdc)
        else 85.0
    )

    P_SLEEP_NODE_MW = MODEM_PROFILES_MW["UWM1000"]["sleep"] + MODEM_PROFILES_MW["UWM1000"]["mcu_lpm"]
    P_SLEEP_5NODES_MW = 5.0 * P_SLEEP_NODE_MW
    ACTIVE_WINDOW_PER_CYCLE_S = 10.0
    BATTERY_NOMINAL_J = 12.0 * 10.0 * 3600.0  # 432,000 J (100% DoD)
    BATTERY_DOD80_J = 0.80 * BATTERY_NOMINAL_J  # 345,600 J (80% DoD)

    hours_data = []
    for h in [1, 2, 4, 8]:
        cycles_per_day = 24.0 / h
        pkts_tx_day = int(5 * cycles_per_day)
        pkts_rx_day = pkts_tx_day * (pdr_base_pct / 100.0)

        # CSMA + ContikiMAC 24h (sem sleep programado)
        e_day_rdc_on_J = (p_rdc_on_5nodes_mW * 86400.0 + pkts_rx_day * e_dyn_pkt_mJ) / 1000.0
        days_bat_rdc_on = BATTERY_NOMINAL_J / (e_day_rdc_on_J / 5.0)
        days_bat_rdc_on_dod80 = BATTERY_DOD80_J / (e_day_rdc_on_J / 5.0)
        days_n4_rdc_on_dod80 = BATTERY_DOD80_J / ((p_n4_rdc_mW * 86400.0) / 1000.0)

        # CSMA + Sleep programado (8 mW entre ciclos de 10 s ativos)
        active_time_day_s = cycles_per_day * ACTIVE_WINDOW_PER_CYCLE_S
        sleep_time_day_s = 86400.0 - active_time_day_s
        e_day_sleep_J = (
            P_SLEEP_5NODES_MW * sleep_time_day_s
            + p_rdc_on_5nodes_mW * active_time_day_s
            + pkts_rx_day * e_dyn_pkt_mJ
        ) / 1000.0
        e_day_n4_sleep_J = (
            P_SLEEP_NODE_MW * sleep_time_day_s
            + p_n4_rdc_mW * active_time_day_s
            + (pkts_rx_day * e_dyn_pkt_mJ / 5.0) * n4_ratio
        ) / 1000.0

        days_bat_sleep = BATTERY_NOMINAL_J / (e_day_sleep_J / 5.0)
        days_bat_sleep_dod80 = BATTERY_DOD80_J / (e_day_sleep_J / 5.0)
        days_n4_sleep_dod80 = BATTERY_DOD80_J / e_day_n4_sleep_J

        # ALOHA Always-On (24h continuo, RX = 0.75 W)
        e_day_aloha_on_5nodes_J = (5.0 * p_aloha_on_node_mW * 86400.0) / 1000.0
        days_aloha_on_dod80 = BATTERY_DOD80_J / (e_day_aloha_on_5nodes_J / 5.0)

        # ALOHA-RDC 10% (24h continuo)
        e_day_aloha_rdc_5nodes_J = (5.0 * p_aloha_rdc_node_mW * 86400.0) / 1000.0
        days_aloha_rdc_dod80 = BATTERY_DOD80_J / (e_day_aloha_rdc_5nodes_J / 5.0)

        hours_data.append({
            "h": h,
            "label": f"{h}h",
            "pkts_tx_day": pkts_tx_day,
            "pkts_rx_day": pkts_rx_day,
            "pdr_pct": pdr_base_pct,
            "lat_ms": lat_base_ms,
            "e_dyn_pkt_mJ": e_dyn_pkt_mJ,
            "e_day_rdc_on_J": e_day_rdc_on_J,
            "e_day_sleep_J": e_day_sleep_J,
            "e_day_aloha_on_J": e_day_aloha_on_5nodes_J,
            "e_day_aloha_rdc_J": e_day_aloha_rdc_5nodes_J,
            "days_bat_rdc_on": days_bat_rdc_on,
            "days_bat_rdc_on_dod80": days_bat_rdc_on_dod80,
            "days_n4_rdc_on_dod80": days_n4_rdc_on_dod80,
            "days_bat_sleep": days_bat_sleep,
            "days_bat_sleep_dod80": days_bat_sleep_dod80,
            "days_n4_sleep_dod80": days_n4_sleep_dod80,
            "months_bat_sleep": days_bat_sleep / 30.44,
            "months_bat_sleep_dod80": days_bat_sleep_dod80 / 30.44,
            "months_n4_sleep_dod80": days_n4_sleep_dod80 / 30.44,
            "days_aloha_on_dod80": days_aloha_on_dod80,
            "days_aloha_rdc_dod80": days_aloha_rdc_dod80,
        })
    return hours_data


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        out_json = sys.argv[2] if len(sys.argv) >= 3 else None
        parse_log(sys.argv[1], out_json)
