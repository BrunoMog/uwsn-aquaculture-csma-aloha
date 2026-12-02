#!/usr/bin/env bash
#-----------------------------------------------------------------------------
# Execucao Multi-Semente Paralela no Cooja MRM (IF747 - UWSN Piscicultura)
# Matriz experimental (n = 5 sementes independentes = 120 execucoes Cooja):
#   - B    (UWM1000_CSMA):      MRM Subaquatico | LinkQuest UWM1000 | CSMA + ContikiMAC 8 Hz     (1,2,4,8,30s)
#   - B_ON (UWM1000_CSMA_ON):   MRM Subaquatico | LinkQuest UWM1000 | CSMA + NullRDC Always-On   (1,2,4,8,30s)
#   - C1   (UWM1000_ALOHA_RDC): MRM Subaquatico | LinkQuest UWM1000 | Pure ALOHA + AlohaRDC 10%  (1,2,4,8,30s)
#   - C2   (UWM1000_ALOHA_ON):  MRM Subaquatico | LinkQuest UWM1000 | Pure ALOHA + AlohaAlwaysOn (1,2,4,8,30s)
#   - REF  (SUP_AIR_CSMA):      MRM RF 2.4 GHz  | Z1/CC2420 (Sup.)  | CSMA + ContikiMAC 8 Hz     (1,2,4,8s)
#
# A (Referencia Energetica Z1/CC2420) NAO e uma execucao separada: e avaliada de
# forma pareada, semente a semente, sobre os MESMOS traces Energest e registros
# de pacotes de B (perfil de potencia CC2420 em vez de UWM1000). Assim PDR, saltos
# e latencia de radio de A e B sao identicos e Lat(B) = Lat(A) + h * 43,50 ms.
#
# Cada firmware recebe SIM_SEED (PRNG do Contiki semeado com SIM_SEED + node_id e
# PRNG privado da aplicacao) e SIM_DURATION_SEC (150 s ou 360 s), que define o
# encerramento de novos envios (dur-6 s) e os snapshots [SENSOR FINAL]/[SINK FINAL]
# (dur-3 s), garantindo que a energia/estatisticas do ultimo pacote nao sejam truncadas.
#-----------------------------------------------------------------------------
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SIM_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
ROOT_DIR="$(cd "$SIM_DIR/.." && pwd)"
CONTIKI_DIR="$ROOT_DIR/contiki"
COOJA_JAR="$CONTIKI_DIR/tools/cooja/dist/cooja.jar"
BUILD_DIR="$SIM_DIR/build_z1"
SEEDS_DIR="$SIM_DIR/resultados/seeds"
TMP_BASE="/tmp/cooja_multiseed_if747_v3"
FAIL_DIR="$TMP_BASE/_failures"

export PATH="$ROOT_DIR/toolchain/usr/bin:$HOME/.local/bin:$PATH"

rm -rf "$BUILD_DIR" "$TMP_BASE" "$SEEDS_DIR"
mkdir -p "$BUILD_DIR" "$SEEDS_DIR" "$TMP_BASE" "$FAIL_DIR"

SEEDS=(123456 234567 345678 456789 567890)
SUB_INTERVALS=(1 2 4 8 30)
SUP_INTERVALS=(1 2 4 8)

dur_for() { if [ "$1" = "30" ]; then echo 360; else echo 150; fi; }

echo "========================================================================"
echo " 1/3: Compilando firmwares Zolertia Z1 por (arquitetura, intervalo, semente)"
echo "========================================================================"

cd "$SIM_DIR"

# build_stack TAG MAC_MODE MODEM_MODE intervalos...
#   - contiki-z1.a e reconstruida uma vez por TAG (diretorio de objetos isolado);
#   - sink: um binario por (semente, duracao); sensor: um por (intervalo, semente).
build_stack() {
    local tag="$1" mac_mode="$2" modem_mode="$3"
    shift 3
    local intervals=("$@")

    echo "  -> ${tag} (MAC_MODE=${mac_mode}, MODEM_MODE=${modem_mode})"
    rm -rf "obj_z1_${mac_mode}" contiki-z1.a

    for seed in "${SEEDS[@]}"; do
        for dur in 150 360; do
            rm -f projeto_sink.z1 projeto_sink.co
            make MAC_MODE="${mac_mode}" MODEM_MODE="${modem_mode}" SIM_SEED="${seed}" \
                 SIM_DURATION_SEC="${dur}" TARGET=z1 projeto_sink.z1 >/dev/null 2>&1
            cp projeto_sink.z1 "$BUILD_DIR/projeto_sink_${tag}_seed${seed}_dur${dur}.z1"
        done
        for sec in "${intervals[@]}"; do
            local dur
            dur="$(dur_for "$sec")"
            rm -f projeto_sensor.z1 projeto_sensor.co
            make MAC_MODE="${mac_mode}" MODEM_MODE="${modem_mode}" SEND_INTERVAL_SEC="${sec}" \
                 SIM_SEED="${seed}" SIM_DURATION_SEC="${dur}" TARGET=z1 projeto_sensor.z1 >/dev/null 2>&1
            cp projeto_sensor.z1 "$BUILD_DIR/projeto_sensor_${tag}_${sec}s_seed${seed}.z1"
        done
    done

    # Verifica simbolos linkados para garantir isolamento total do driver MAC/RDC
    local syms
    syms="$(msp430-nm "$BUILD_DIR/projeto_sink_${tag}_seed${SEEDS[0]}_dur150.z1" \
            | grep -E 'aloha_driver|csma_driver|contikimac_driver|nullrdc_driver' | awk '{print $3}' | tr '\n' ' ')"
    echo "     [OK] ${tag} simbolos: ${syms}"
}

build_stack "UWM1000_CSMA"      "CSMA"      "UWM1000" "${SUB_INTERVALS[@]}"
build_stack "SUP_AIR_CSMA"      "CSMA"      "AIR"     "${SUP_INTERVALS[@]}"
build_stack "UWM1000_CSMA_ON"   "CSMA_ON"   "UWM1000" "${SUB_INTERVALS[@]}"
build_stack "UWM1000_ALOHA_RDC" "ALOHA_RDC" "UWM1000" "${SUB_INTERVALS[@]}"
build_stack "UWM1000_ALOHA_ON"  "ALOHA_ON"  "UWM1000" "${SUB_INTERVALS[@]}"

# Firmware padrao (UWM1000 + CSMA, 8 s, semente 123456) para uso interativo na GUI
cp "$BUILD_DIR/projeto_sink_UWM1000_CSMA_seed123456_dur150.z1" "$SIM_DIR/projeto_sink.z1"
cp "$BUILD_DIR/projeto_sensor_UWM1000_CSMA_8s_seed123456.z1" "$SIM_DIR/projeto_sensor.z1"

echo ">>> Firmwares compilados em $BUILD_DIR."
echo ""
echo "========================================================================"
echo " 2/3: Executando 120 simulacoes Cooja MRM em paralelo"
echo "========================================================================"

MAX_JOBS="${MAX_JOBS:-12}"

run_one() {
    local tag="$1" sec="$2" seed="$3" base_csc="$4" out_log="$5"
    local dur
    dur="$(dur_for "$sec")"
    local workdir="$TMP_BASE/${tag}_${sec}s_seed${seed}"
    rm -rf "$workdir"
    mkdir -p "$workdir"

    local sink_fw="$BUILD_DIR/projeto_sink_${tag}_seed${seed}_dur${dur}.z1"
    local sens_fw="$BUILD_DIR/projeto_sensor_${tag}_${sec}s_seed${seed}.z1"
    local csc_tmp="$workdir/sim.csc"

    python3 - "$base_csc" "$csc_tmp" "$seed" "$sink_fw" "$sens_fw" <<'PYEOF'
import sys
base_csc, out_csc, seed, sink_fw, sens_fw = sys.argv[1:6]
txt = open(base_csc).read()
assert "<randomseed>123456</randomseed>" in txt
txt = txt.replace("<randomseed>123456</randomseed>", f"<randomseed>{seed}</randomseed>")
txt = txt.replace("[CONTIKI_DIR]/../simulacao/projeto_sink.z1", sink_fw)
txt = txt.replace("[CONTIKI_DIR]/../simulacao/projeto_sensor.z1", sens_fw)
open(out_csc, "w").write(txt)
PYEOF

    local rc=0
    (cd "$workdir" && java -mx384m -jar "$COOJA_JAR" -nogui="$csc_tmp" -contiki="$CONTIKI_DIR" \
        > "$workdir/cooja_stdout.log" 2>&1) || rc=$?

    if [ "$rc" -ne 0 ] || [ ! -f "$workdir/COOJA.testlog" ] || ! grep -q "TEST OK" "$workdir/COOJA.testlog"; then
        echo "  [FALHA] ${tag} ${sec}s seed=${seed} (java rc=${rc})"
        echo "${tag} ${sec}s seed=${seed} rc=${rc}" > "$FAIL_DIR/${tag}_${sec}s_seed${seed}"
        [ -f "$workdir/COOJA.testlog" ] && cp "$workdir/COOJA.testlog" "$out_log"
        return 1
    fi
    cp "$workdir/COOJA.testlog" "$out_log"
    echo "  [OK] ${tag} ${sec}s | seed=${seed}"
}

throttle() {
    while [ "$(jobs -rp | wc -l)" -ge "$MAX_JOBS" ]; do
        wait -n 2>/dev/null || true
    done
}

UWM_TAGS=(UWM1000_CSMA UWM1000_CSMA_ON UWM1000_ALOHA_RDC UWM1000_ALOHA_ON)

# Prioriza as execucoes de 30 s (360 s simulados) para balancear o paralelismo
for tag in "${UWM_TAGS[@]}"; do
    for seed in "${SEEDS[@]}"; do
        throttle
        run_one "$tag" 30 "$seed" "$SIM_DIR/tanque_piscicultura_30s.csc" "$SEEDS_DIR/sim_${tag}_30s_seed${seed}.log" &
    done
done

for tag in "${UWM_TAGS[@]}"; do
    for sec in 1 2 4 8; do
        for seed in "${SEEDS[@]}"; do
            throttle
            run_one "$tag" "$sec" "$seed" "$SIM_DIR/tanque_piscicultura.csc" "$SEEDS_DIR/sim_${tag}_${sec}s_seed${seed}.log" &
        done
    done
done

# Referencia de canal: Acima da Agua (RF 2.4 GHz, 1 salto, Z1/CC2420, CSMA)
for sec in "${SUP_INTERVALS[@]}"; do
    for seed in "${SEEDS[@]}"; do
        throttle
        run_one "SUP_AIR_CSMA" "$sec" "$seed" "$SIM_DIR/tanque_piscicultura_superficie.csc" "$SEEDS_DIR/sim_SUP_AIR_CSMA_${sec}s_seed${seed}.log" &
    done
done

# Aguarda todos os jobs (falhas sao registradas em $FAIL_DIR e reprovadas abaixo)
while [ "$(jobs -rp | wc -l)" -gt 0 ]; do wait -n 2>/dev/null || true; done

echo ""
echo "========================================================================"
echo " 3/3: Verificacao estrita de integridade dos 120 logs"
echo "========================================================================"

if [ -n "$(ls -A "$FAIL_DIR")" ]; then
    echo "  [ERRO] Execucoes Cooja com falha:"
    cat "$FAIL_DIR"/*
    exit 1
fi

python3 - "$SEEDS_DIR" <<'PYEOF'
import os, re, sys

seeds_dir = sys.argv[1]
seeds = [123456, 234567, 345678, 456789, 567890]
expected = {
    "UWM1000_CSMA":      ("LinkQuest_UWM1000",     "CSMA",  "ContikiMAC",    "1", [1, 2, 4, 8, 30]),
    "UWM1000_CSMA_ON":   ("LinkQuest_UWM1000",     "CSMA",  "nullrdc",       "1", [1, 2, 4, 8, 30]),
    "UWM1000_ALOHA_RDC": ("LinkQuest_UWM1000",     "ALOHA", "AlohaRDC",      "0", [1, 2, 4, 8, 30]),
    "UWM1000_ALOHA_ON":  ("LinkQuest_UWM1000",     "ALOHA", "AlohaAlwaysOn", "0", [1, 2, 4, 8, 30]),
    "SUP_AIR_CSMA":      ("Zolertia_Z1_CC2420_RF", "CSMA",  "ContikiMAC",    "1", [1, 2, 4, 8]),
}

total = errors = 0
for tag, (modem, mac, rdc, cca, intervals) in expected.items():
    for sec in intervals:
        dur = 360 if sec == 30 else 150
        n_sensors = 5
        for seed in seeds:
            total += 1
            name = f"sim_{tag}_{sec}s_seed{seed}.log"
            path = os.path.join(seeds_dir, name)
            problems = []
            if not os.path.isfile(path):
                problems.append("log ausente")
            else:
                txt = open(path, errors="ignore").read()
                if "TEST OK" not in txt:
                    problems.append("sem TEST OK")
                banner = (f"modem={modem}, mac={mac}, rdc={rdc}, hw_cca={cca}, "
                          f"seed={seed}, dur={dur})")
                if banner not in txt:
                    problems.append(f"banner divergente (esperado: {banner})")
                n_init = len(set(re.findall(r"\[SENSOR INIT\] No Sensor ID=(\d+)", txt)))
                n_final = len(set(re.findall(r"\[SENSOR FINAL\] node=(\d+)", txt)))
                n_sink = len(re.findall(r"\[SINK FINAL\] node=1 ", txt))
                if n_final != n_init or n_init < n_sensors:
                    problems.append(f"[SENSOR FINAL] {n_final}/{n_init} (min. {n_sensors})")
                if n_sink != 1:
                    problems.append(f"[SINK FINAL] {n_sink}/1")
                if "[SENSOR TX]" not in txt:
                    problems.append("sem [SENSOR TX]")
                for m_fin in re.finditer(r"\[(?:SENSOR|SINK) FINAL\] node=(\d+)\s+(.*)", txt):
                    kv = {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)\b", m_fin.group(2))}
                    if "phy_calls" not in kv or "mac_rx" not in kv:
                        problems.append(f"contadores RDC harmonizados ausentes no node {m_fin.group(1)}")
                        break
                    if kv["phy_calls"] != kv["phy_ok"] + kv["phy_err"]:
                        problems.append(f"invariante phy_calls != phy_ok+phy_err no node {m_fin.group(1)}")
                        break
                    if kv["phy_rx"] < kv["mac_rx"]:
                        problems.append(f"invariante phy_rx < mac_rx no node {m_fin.group(1)}")
                        break
            if problems:
                errors += 1
                print(f"  [ERRO] {name}: " + "; ".join(problems))

print(f">>> Verificacao finalizada: {total - errors}/{total} logs integros.")
sys.exit(1 if errors else 0)
PYEOF

echo ">>> Bateria multi-semente concluida com sucesso!"
