#!/usr/bin/env bash

#===========================================================
# Skyrme-HF-RC-EL - UNIFIED RUN SCRIPT
#
# Usage:
#   ./run.sh       Display interactive menu
#   ./run.sh 0     Run all calculations
#   ./run.sh 1     Run Skyrme HF-BCS
#   ./run.sh 2     Generate RC and EL potentials
#   ./run.sh 3     Run radiative capture
#   ./run.sh 4     Run elastic scattering
#===========================================================

set -euo pipefail

#-----------------------------------------------------------
# Directories
#-----------------------------------------------------------
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

SKYRME_DIR="$SCRIPT_DIR/skyrme"
RC_DIR="$SCRIPT_DIR/rc"
EL_DIR="$SCRIPT_DIR/el"

#-----------------------------------------------------------
# Detect operating system and architecture
#-----------------------------------------------------------
OS="$(uname -s)"
ARCH="$(uname -m)"

case "$OS" in
    Linux*)              PLATFORM="linux" ;;
    Darwin*)             PLATFORM="macos" ;;
    MINGW*|MSYS*|CYGWIN*) PLATFORM="windows" ;;
    *) echo "ERROR: Unsupported OS: $OS"; exit 1 ;;
esac

case "$ARCH" in
    x86_64|amd64) ARCH="x86_64" ;;
    arm64|aarch64) ARCH="arm64" ;;
    *) echo "ERROR: Unsupported architecture: $ARCH"; exit 1 ;;
esac

BIN_DIR="$ROOT_DIR/bin/$PLATFORM-$ARCH"

EXT=""
if [[ "$PLATFORM" == "windows" ]]; then
    EXT=".exe"
fi

#-----------------------------------------------------------
# Executables
#-----------------------------------------------------------
EXE_HFBCS="$BIN_DIR/skyrme_hfbcs$EXT"
EXE_POT="$BIN_DIR/POT_SkHF$EXT"
EXE_RC="$BIN_DIR/HFRC$EXT"
EXE_SCATT="$BIN_DIR/SCATT_SkHF$EXT"

#-----------------------------------------------------------
# Utility functions
#-----------------------------------------------------------
die() {
    echo
    echo "ERROR: $*"
    exit 1
}

check_file() {
    [[ -f "$1" ]] || die "Required file not found: $1"
}

check_executable() {
    check_file "$1"

    if [[ "$PLATFORM" != "windows" ]]; then
        chmod +x "$1"
    fi
}

run_program() {
    local label="$1"
    local workdir="$2"
    local executable="$3"

    echo
    echo "-----------------------------------------------------------"
    echo "$label"
    echo "Working directory: $workdir"
    echo "-----------------------------------------------------------"

    (
        cd "$workdir"
        "$executable"
    )
}

#-----------------------------------------------------------
# Check directories and executables
#-----------------------------------------------------------
for DIR in "$SKYRME_DIR" "$RC_DIR" "$EL_DIR"; do
    [[ -d "$DIR" ]] || die "Working directory not found: $DIR"
done

[[ -d "$BIN_DIR" ]] || die "Binary directory not found: $BIN_DIR"

check_executable "$EXE_HFBCS"
check_executable "$EXE_POT"
check_executable "$EXE_RC"
check_executable "$EXE_SCATT"

#-----------------------------------------------------------
# Calculation steps
#-----------------------------------------------------------
run_skyrme() {
    run_program "[1/4] Running Skyrme HF-BCS..." 
        "$SKYRME_DIR" "$EXE_HFBCS"

    check_file "$SKYRME_DIR/OUTPOT.DAT"
}

run_potential_rc() {
    check_file "$SKYRME_DIR/OUTPOT.DAT"

    cp -f "$SKYRME_DIR/OUTPOT.DAT" "$RC_DIR/OUTPOT.DAT"

    run_program "[2/4] Generating radiative-capture potential..." \
        "$RC_DIR" "$EXE_POT"
}

run_potential_elastic() {
    check_file "$SKYRME_DIR/OUTPOT.DAT"

    cp -f "$SKYRME_DIR/OUTPOT.DAT" "$EL_DIR/OUTPOT.DAT"

    run_program "[2/4] Generating elastic-scattering potential..." \
        "$EL_DIR" "$EXE_POT"
}

run_potentials() {
    run_potential_rc
    run_potential_elastic
}

run_rc() {
    check_file "$RC_DIR/OUTPOT.DAT"

    run_program "[3/4] Running radiative capture..." \
        "$RC_DIR" "$EXE_RC"
}

run_elastic() {
    check_file "$EL_DIR/OUTPOT.DAT"

    run_program "[4/4] Running elastic scattering..." \
        "$EL_DIR" "$EXE_SCATT"
}

run_all() {
    echo
    echo "Running the complete Skyrme-HF-RC calculation..."

    run_skyrme
    run_potentials
    run_rc
    run_elastic
}

#-----------------------------------------------------------
# Display header
#-----------------------------------------------------------
echo
echo "==========================================================="
echo "                 Skyrme-HF-RC"
echo "==========================================================="
echo " OS             : $PLATFORM"
echo " Architecture   : $ARCH"
echo " Binary folder  : $BIN_DIR"
echo " Working folder : $SCRIPT_DIR"
echo "==========================================================="

#-----------------------------------------------------------
# Select calculation mode
# If an argument is provided, run directly.
# Otherwise, display the interactive menu.
#-----------------------------------------------------------
if [[ $# -eq 0 ]]; then

    echo
    echo " Select calculation option:"
    echo
    echo "   0. Run ALL calculations"
    echo "   1. Run Skyrme HF-BCS"
    echo "   2. Generate potentials (RC + EL)"
    echo "   3. Run radiative capture (RC)"
    echo "   4. Run elastic scattering (EL)"
    echo

    read -r -p " Enter option [0]: " MODE
    MODE="${MODE:-0}"

elif [[ $# -eq 1 ]]; then

    MODE="$1"

else

    die "Usage: ./run.sh [0|1|2|3|4]"

fi

#-----------------------------------------------------------
# Execute selected calculation
#-----------------------------------------------------------
case "$MODE" in
    0)
        run_all
        ;;
    1)
        run_skyrme
        ;;
    2)
        run_potentials
        ;;
    3)
        run_rc
        ;;
    4)
        run_elastic
        ;;
    *)
        die "Invalid option: $MODE. Please select 0, 1, 2, 3 or 4."
        ;;
esac

#-----------------------------------------------------------
# Finish
#-----------------------------------------------------------
echo
echo "==========================================================="
echo " Calculation completed successfully!"
echo "==========================================================="
