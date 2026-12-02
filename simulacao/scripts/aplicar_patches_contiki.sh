#!/usr/bin/env bash
#-----------------------------------------------------------------------------
# Aplica os drivers Pure ALOHA corrigidos e a instrumentacao simetrica MAC/RDC
# (contiki_patches/core/net/mac/) sobre uma copia local do Contiki OS 3.0
# (base commit 32b5b17; drivers ALOHA derivados de KilnerJhow/contiki-aloha 8519888).
#-----------------------------------------------------------------------------
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PATCH_DIR="$ROOT_DIR/contiki_patches/core/net/mac"
CONTIKI_MAC_DIR="${1:-$ROOT_DIR/contiki/core/net/mac}"

if [ ! -d "$CONTIKI_MAC_DIR" ]; then
    echo "Erro: diretorio de destino nao encontrado: $CONTIKI_MAC_DIR"
    echo "Uso: $0 [caminho/para/contiki/core/net/mac]"
    exit 1
fi

cp -v "$PATCH_DIR/aloha.c" "$PATCH_DIR/aloha.h" \
      "$PATCH_DIR/mac-stats.c" "$PATCH_DIR/mac-stats.h" \
      "$PATCH_DIR/csma.c" "$PATCH_DIR/nullrdc.c" \
      "$CONTIKI_MAC_DIR/"

mkdir -p "$CONTIKI_MAC_DIR/contikimac"
cp -v "$PATCH_DIR/contikimac/contikimac.c" \
      "$PATCH_DIR/contikimac/contikimac-for-aloha-rdc.c" \
      "$PATCH_DIR/contikimac/contikimac-for-aloha-rdc.h" \
      "$PATCH_DIR/contikimac/contikimac-for-aloha-radio-always-on.c" \
      "$PATCH_DIR/contikimac/contikimac-for-aloha-radio-always-on.h" \
      "$CONTIKI_MAC_DIR/contikimac/"

echo ">>> Patches MAC/RDC (11 arquivos: Pure ALOHA + mac-stats + RDC counters) aplicados em: $CONTIKI_MAC_DIR"
