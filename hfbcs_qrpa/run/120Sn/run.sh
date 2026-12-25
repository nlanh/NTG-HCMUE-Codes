#!/usr/bin/env bash
#===========================================================
# HFB+BCS-QRPA RUN SCRIPT
#===========================================================

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "$SCRIPT_DIR/../.." && pwd)"

#===========================================================
# DETECT OPERATING SYSTEM
#===========================================================

OS=$(uname -s)
ARCH=$(uname -m)

case "$OS" in
    Linux)
        OS_NAME="linux"
        ;;
    Darwin)
        OS_NAME="macos"
        ;;
    *)
        echo "Error: Unsupported operating system: $OS" >&2
        exit 1
        ;;
esac

case "$ARCH" in
    x86_64 | amd64)
        ARCH_NAME="x86_64"
        ;;
    arm64 | aarch64)
        ARCH_NAME="arm64"
        ;;
    *)
        echo "Error: Unsupported architecture: $ARCH" >&2
        exit 1
        ;;
esac

#===========================================================
# SELECT EXECUTABLE
#===========================================================

BIN_DIR="${ROOT_DIR}/bin/${OS_NAME}-${ARCH_NAME}"
PROGRAM="${BIN_DIR}/hfbcs-qrpa"

#===========================================================
# RUN PROGRAM
#===========================================================

cd "$SCRIPT_DIR"

if [[ ! -f "$PROGRAM" ]]; then
    echo "Error: executable not found: $PROGRAM" >&2
    exit 1
fi

chmod +x "$PROGRAM"

echo "==========================================================="
echo " HFB+BCS-QRPA"
echo "==========================================================="
echo
echo " OS              : $OS_NAME"
echo " Architecture    : $ARCH_NAME"
echo " Binary folder   : $BIN_DIR"
echo " Working folder  : $SCRIPT_DIR"
echo
echo "=== Running hfbcs-qrpa ==="

"$PROGRAM"

echo
echo "=== Calculation completed successfully ==="
