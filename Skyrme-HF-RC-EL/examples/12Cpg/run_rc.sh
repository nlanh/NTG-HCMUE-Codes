#!/usr/bin/env bash

#===========================================================
# Skyrme-HF-RC RUN SCRIPT
#===========================================================

set -euo pipefail

#===========================================================
# DETERMINE DIRECTORIES
#===========================================================

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

#===========================================================
# DETECT OPERATING SYSTEM
#===========================================================

OS=$(uname -s)
ARCH=$(uname -m)

case "$OS" in
    Linux*)
        PLATFORM="linux"
        ;;
    Darwin*)
        PLATFORM="macos"
        ;;
    MINGW*|MSYS*|CYGWIN*)
        PLATFORM="windows"
        ;;
    *)
        echo "ERROR: Unsupported OS: $OS"
        exit 1
        ;;
esac

case "$ARCH" in
    x86_64|amd64)
        ARCH="x86_64"
        ;;
    arm64|aarch64)
        ARCH="arm64"
        ;;
    *)
        echo "ERROR: Unsupported architecture: $ARCH"
        exit 1
        ;;
esac

BIN_DIR="$ROOT_DIR/bin/$PLATFORM-$ARCH"

#===========================================================
# PROGRAM DEFINITIONS
#===========================================================

EXT=""
[[ "$PLATFORM" == "windows" ]] && EXT=".exe"

EXE_1="$BIN_DIR/skyrme_hfbcs$EXT"
EXE_2="$BIN_DIR/POT_SkHF$EXT"
EXE_3="$BIN_DIR/HFRC$EXT"

#===========================================================
# CHECK DIRECTORIES AND EXECUTABLES
#===========================================================

if [[ ! -d "$BIN_DIR" ]]; then
    echo "ERROR: Binary directory not found:"
    echo "$BIN_DIR"
    exit 1
fi

for EXE in "$EXE_1" "$EXE_2" "$EXE_3"; do
    if [[ ! -f "$EXE" ]]; then
        echo "ERROR: Executable not found:"
        echo "$EXE"
        echo "Please compile the program first."
        exit 1
    fi
done

chmod +x "$EXE_1" "$EXE_2" "$EXE_3"

#===========================================================
# DISPLAY INFORMATION
#===========================================================

echo
echo "==========================================================="
echo " Skyrme-HF-RC CALCULATION"
echo "==========================================================="
echo " OS           : $PLATFORM"
echo " Architecture : $ARCH"
echo " Binary folder: $BIN_DIR"
echo " Working dir  : $SCRIPT_DIR"
echo "==========================================================="

#===========================================================
# EXECUTION FUNCTIONS
#===========================================================

run_skyrme() {

    echo
    echo "-----------------------------------------------------------"
    echo "[1/3] Running Skyrme HF..."
    echo "-----------------------------------------------------------"

    cd "$SCRIPT_DIR/skyrme"
    "$EXE_1"

}

run_potential() {

    echo
    echo "-----------------------------------------------------------"
    echo "[2/3] Generating RC potentials..."
    echo "-----------------------------------------------------------"

    if [[ ! -f "$SCRIPT_DIR/skyrme/OUTPOT.DAT" ]]; then
        echo "ERROR: skyrme/OUTPOT.DAT not found."
        echo "Please run './run.sh 1' first."
        exit 1
    fi

    cp "$SCRIPT_DIR/skyrme/OUTPOT.DAT" \
       "$SCRIPT_DIR/rc/OUTPOT.DAT"

    cd "$SCRIPT_DIR/rc"
    "$EXE_2"

}

run_hfrc() {

    echo
    echo "-----------------------------------------------------------"
    echo "[3/3] Running radiative capture..."
    echo "-----------------------------------------------------------"

    cd "$SCRIPT_DIR/rc"
    "$EXE_3"

}

#===========================================================
# SELECT CALCULATION MODE
#===========================================================

MODE="${1:-all}"

case "$MODE" in

    all|0)

        echo
        echo "Running complete calculation..."

        run_skyrme
        run_potential
        run_hfrc

        ;;

    1)

        run_skyrme

        ;;

    2)

        run_potential

        ;;

    3)

        run_hfrc

        ;;

    *)

        echo
        echo "Usage: ./run.sh [mode]"
        echo
        echo "  all or 0 : Run complete calculation"
        echo "  1        : Run skyrme_hfbcs"
        echo "  2        : Run POT_SkHF"
        echo "  3        : Run HFRC"
        echo

        exit 1

        ;;

esac

#===========================================================
# FINISH
#===========================================================

echo
echo "==========================================================="
echo " Calculation completed successfully!"
echo "==========================================================="
