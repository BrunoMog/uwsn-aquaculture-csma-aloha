#!/usr/bin/env bash
# Script para iniciar o simulador Cooja no Arch Linux
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COOJA_DIR="$SCRIPT_DIR/contiki/tools/cooja"

if [ ! -d "$COOJA_DIR" ]; then
    echo "Erro: Diretório do Cooja não encontrado em $COOJA_DIR"
    exit 1
fi

echo "Iniciando o simulador Cooja..."
cd "$COOJA_DIR"
ant run
