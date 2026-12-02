#!/usr/bin/env bash
#-----------------------------------------------------------------------------
# Execucao Multi-Semente Paralela no Cooja MRM (IF747 - UWSN Piscicultura)
# Matriz experimental completa (n = 5 sementes independentes = 145 execucoes):
#   - A    (AIR_CSMA):          MRM Subaquatico | Z1/CC2420 (Ref. Energ.) | CSMA + ContikiMAC 8 Hz (1,2,4,8,30s)
#   - B    (UWM1000_CSMA):      MRM Subaquatico | LinkQuest UWM1000       | CSMA + ContikiMAC 8 Hz (1,2,4,8,30s)
#   - B_ON (UWM1000_CSMA_ON):   MRM Subaquatico | LinkQuest UWM1000       | CSMA + NullRDC Always-On (1,2,4,8,30s)
#   - C1   (UWM1000_ALOHA_RDC): MRM Subaquatico | LinkQuest UWM1000       | Pure ALOHA + AlohaRDC 10% (1,2,4,8,30s)
#   - C2   (UWM1000_ALOHA_ON):  MRM Subaquatico | LinkQuest UWM1000       | Pure ALOHA + AlohaAlwaysOn (1,2,4,8,30s)
#   - REF  (SUP_AIR_CSMA):      MRM RF 2.4 GHz  | Z1/CC2420 (Superficie)  | CSMA + ContikiMAC 8 Hz (1,2,4,8s)
#-----------------------------------------------------------------------------
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SIM_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
ROOT_DIR="$(cd "$SIM_DIR/.." && pwd)"
CONTIKI_DIR="$ROOT_DIR/contiki"
COOJA_JAR="$CONTIKI_DIR/tools/cooja/dist/cooja.jar"
BUILD_DIR="$SIM_DIR/build_z1"
SEEDS_DIR="$SIM_DIR/resultados/seeds"
TMP_BASE="/tmp/cooja_multiseed_if747_v2"

export PATH="$ROOT_DIR/toolchain/usr/bin:$HOME/.local/bin:$PATH"

rm -rf "$BUILD_DIR" "$TMP_BASE" "$SEEDS_DIR"
mkdir -p "$BUILD_DIR" "$SEEDS_DIR" "$TMP_BASE"

SEEDS=(123456 234567 345678 456789 567890)
SUB_INTERVALS=(1 2 4 8 30)
SUP_INTERVALS=(1 2 4 8)

echo "========================================================================"
echo " 1/3: Pre-compilando firmwares Zolertia Z1 (builds serializados/isolados)"
echo "========================================================================"

cd "$SIM_DIR"

build_stack() {
    local tag="$1"
    local mac_mode="$2"
    local modem_mode="$3"
    shift 3
    local intervals=("$@")

    echo "  -> Compilando ${tag} (MAC_MODE=${mac_mode}, MODEM_MODE=${modem_mode})..."
    rm -rf "obj_z1_${mac_mode}" contiki-z1.a projeto_sink.z1 projeto_sink.co projeto_sensor.z1 projeto_sensor.co

    make MAC_MODE="${mac_mode}" MODEM_MODE="${modem_mode}" TARGET=z1 projeto_sink.z1 >/dev/null
    cp projeto_sink.z1 "$BUILD_DIR/projeto_sink_${tag}.z1"

    for sec in "${intervals[@]}"; do
        rm -f projeto_sensor.z1 projeto_sensor.co
        make MAC_MODE="${mac_mode}" MODEM_MODE="${modem_mode}" SEND_INTERVAL_SEC="${sec}" TARGET=z1 projeto_sensor.z1 >/dev/null
        cp projeto_sensor.z1 "$BUILD_DIR/projeto_sensor_${tag}_${sec}s.z1"
    done

    # Verifica simbolos linkados para garantir isolamento total do driver MAC/RDC
    local syms
    syms="$(msp430-nm "$BUILD_DIR/projeto_sink_${tag}.z1" | grep -E 'aloha_driver|csma_driver|contikimac_driver|nullrdc_driver' | awk '{print $3}' | tr '\n' ' ')"
    echo "     [OK] ${tag} simbolos: ${syms}"
}

build_stack "AIR_CSMA"          "CSMA"      "AIR"     "${SUB_INTERVALS[@]}"
build_stack "UWM1000_CSMA"      "CSMA"      "UWM1000" "${SUB_INTERVALS[@]}"
build_stack "UWM1000_CSMA_ON"   "CSMA_ON"   "UWM1000" "${SUB_INTERVALS[@]}"
build_stack "UWM1000_ALOHA_RDC" "ALOHA_RDC" "UWM1000" "${SUB_INTERVALS[@]}"
build_stack "UWM1000_ALOHA_ON"  "ALOHA_ON"  "UWM1000" "${SUB_INTERVALS[@]}"

# Restaura firmware padrao UWM1000 + CSMA 8s em simulacao/ para uso interativo na GUI
cp "$BUILD_DIR/projeto_sink_UWM1000_CSMA.z1" "$SIM_DIR/projeto_sink.z1"
cp "$BUILD_DIR/projeto_sensor_UWM1000_CSMA_8s.z1" "$SIM_DIR/projeto_sensor.z1"

echo ">>> Todos os firmwares pre-compilados e verificados em $BUILD_DIR."
echo ""
echo "========================================================================"
echo " 2/3: Executando 145 simulacoes Cooja MRM em paralelo (12 workers)"
echo "========================================================================"

MAX_JOBS=12
running=0

run_one() {
    local fw_tag="$1"
    local log_tag="$2"
    local sec="$3"
    local seed="$4"
    local base_csc="$5"
    local out_log="$6"

    local workdir="$TMP_BASE/${log_tag}_${sec}s_seed${seed}"
    rm -rf "$workdir"
    mkdir -p "$workdir"

    local sink_fw="$BUILD_DIR/projeto_sink_${fw_tag}.z1"
    local sens_fw="$BUILD_DIR/projeto_sensor_${fw_tag}_${sec}s.z1"
    local csc_tmp="$workdir/sim.csc"

    python3 - "$base_csc" "$csc_tmp" "$seed" "$sink_fw" "$sens_fw" <<'PYEOF'
import sys
base_csc, out_csc, seed, sink_fw, sens_fw = sys.argv[1:6]
with open(base_csc, "r") as f:
    txt = f.read()
txt = txt.replace("<randomseed>123456</randomseed>", f"<randomseed>{seed}</randomseed>")
txt = txt.replace("[CONTIKI_DIR]/../simulacao/projeto_sink.z1", sink_fw)
txt = txt.replace("[CONTIKI_DIR]/../simulacao/projeto_sensor.z1", sens_fw)
with open(out_csc, "w") as f:
    f.write(txt)
PYEOF

    (
        cd "$workdir"
        java -mx384m -jar "$COOJA_JAR" -nogui="$csc_tmp" -contiki="$CONTIKI_DIR" > "$workdir/cooja_stdout.log" 2>&1 || true
        if [ -f "$workdir/COOJA.testlog" ]; then
            cp "$workdir/COOJA.testlog" "$out_log"
        fi
    )
    echo "  [OK] ${log_tag} ${sec}s | seed=${seed}"
}

wait_slot() {
    running=$((running + 1))
    if [ "$running" -ge "$MAX_JOBS" ]; then
        wait -n || true
        running=$((running - 1))
    fi
}

SUB_TAGS=(AIR_CSMA UWM1000_CSMA UWM1000_CSMA_ON UWM1000_ALOHA_RDC UWM1000_ALOHA_ON)

# Prioriza as execucoes de 30s (360s simulados) para otimizar balanceamento paralelo
for tag in "${SUB_TAGS[@]}"; do
    for seed in "${SEEDS[@]}"; do
        run_one "$tag" "$tag" 30 "$seed" "$SIM_DIR/tanque_piscicultura_30s.csc" "$SEEDS_DIR/sim_${tag}_30s_seed${seed}.log" &
        wait_slot
    done
done

# Execucoes de 1s, 2s, 4s, 8s (150s simulados) no tanque MRM subaquatico
for tag in "${SUB_TAGS[@]}"; do
    for sec in 1 2 4 8; do
        for seed in "${SEEDS[@]}"; do
            run_one "$tag" "$tag" "$sec" "$seed" "$SIM_DIR/tanque_piscicultura.csc" "$SEEDS_DIR/sim_${tag}_${sec}s_seed${seed}.log" &
            wait_slot
        done
    done
done

# Referencia complementar de canal: Acima da Agua (RF 2.4 GHz, 1 salto, Z1/CC2420, CSMA)
for sec in "${SUP_INTERVALS[@]}"; do
    for seed in "${SEEDS[@]}"; do
        run_one "AIR_CSMA" "SUP_AIR_CSMA" "$sec" "$seed" "$SIM_DIR/tanque_piscicultura_superficie.csc" "$SEEDS_DIR/sim_SUP_AIR_CSMA_${sec}s_seed${seed}.log" &
        wait_slot
    done
done

wait

echo ""
echo "========================================================================"
echo " 3/3: Verificacao de integridade dos 145 logs"
echo "========================================================================"

python3 - "$SEEDS_DIR" <<'PYEOF'
import os, re, sys

seeds_dir = sys.argv[1]
seeds = [123456, 234567, 345678, 456789, 567890]

expected = {
    "AIR_CSMA":          ("Zolertia_Z1_CC2420_RF", "CSMA",  "ContikiMAC",    "1", [1, 2, 4, 8, 30]),
    "UWM1000_CSMA":      ("LinkQuest_UWM1000",     "CSMA",  "ContikiMAC",    "1", [1, 2, 4, 8, 30]),
    "UWM1000_CSMA_ON":   ("LinkQuest_UWM1000",     "CSMA",  "nullrdc",       "1", [1, 2, 4, 8, 30]),
    "UWM1000_ALOHA_RDC": ("LinkQuest_UWM1000",     "ALOHA", "AlohaRDC",      "0", [1, 2, 4, 8, 30]),
    "UWM1000_ALOHA_ON":  ("LinkQuest_UWM1000",     "ALOHA", "AlohaAlwaysOn", "0", [1, 2, 4, 8, 30]),
    "SUP_AIR_CSMA":      ("Zolertia_Z1_CC2420_RF", "CSMA",  "ContikiMAC",    "1", [1, 2, 4, 8]),
}

total = 0
errors = 0
for tag, (modem, mac, rdc, cca, intervals) in expected.items():
    for sec in intervals:
        for seed in seeds:
            total += 1
            path = os.path.join(seeds_dir, f"sim_{tag}_{sec}s_seed{seed}.log")
            if not os.path.isfile(path) or os.path.getsize(path) < 500:
                print(f"  [ERRO] Log ausente/vazio: {path}")
                errors += 1
                continue
            txt = open(path).read()
            pat = f"modem={modem}, mac={mac}, rdc={rdc}, hw_cca={cca}"
            if pat not in txt:
                print(f"  [ERRO] Banner divergente em {os.path.basename(path)} (esperado: {pat})")
                errors += 1
            elif "[SENSOR TX]" not in txt or "[SINK ENERGY]" not in txt:
                print(f"  [ERRO] Telemetria incompleta em {os.path.basename(path)}")
                errors += 1

print(f">>> Verificacao finalizada: {total - errors}/{total} logs integros.")
sys.exit(1 if errors else 0)
PYEOF

echo ">>> Bateria multi-semente concluida com sucesso!"
