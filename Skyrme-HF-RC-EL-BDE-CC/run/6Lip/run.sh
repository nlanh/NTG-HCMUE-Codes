#!/usr/bin/env bash

#===========================================================
# Skyrme-HF-RC-EL-BDE - UNIFIED RUN SCRIPT
#
# Usage:
#   ./run.sh       Display interactive menu
#   ./run.sh 0     Run all calculations
#   ./run.sh 1     Run Skyrme HF-BCS
#   ./run.sh 2     Generate all potentials (RC + EL + BDE)
#   ./run.sh 3     Run radiative capture
#   ./run.sh 4     Run single-channel elastic scattering
#   ./run.sh 5     Run beta-delayed proton emission
#   ./run.sh 6     Run coupled-channel elastic scattering
#   ./run.sh 7     Run coupled-channel bound states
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
BDE_DIR="$SCRIPT_DIR/bde"
BS_DIR="$SCRIPT_DIR/bs"

# Both elastic-scattering executables use the elastic-scattering
# working directory. Keep their input/output filenames distinct.
#-----------------------------------------------------------
# Detect operating system and architecture
#-----------------------------------------------------------
OS="$(uname -s)"
ARCH="$(uname -m)"

case "$OS" in
    Linux*)               PLATFORM="linux" ;;
    Darwin*)              PLATFORM="macos" ;;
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
EXE_RC="$BIN_DIR/RC_SkHF$EXT"
EXE_SCATT="$BIN_DIR/SCATT_SkHF$EXT"
EXE_SCATT_CC="$BIN_DIR/SCATT_CC_SkHF$EXT"
EXE_BOUND_CC="$BIN_DIR/BOUND_CC_SkHF$EXT"
EXE_BDE="$BIN_DIR/BDE_SkHF$EXT"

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
for DIR in "$SKYRME_DIR" "$RC_DIR" "$EL_DIR" "$BDE_DIR"; do
    [[ -d "$DIR" ]] || die "Working directory not found: $DIR"
done

[[ -d "$BIN_DIR" ]] || die "Binary directory not found: $BIN_DIR"

check_executable "$EXE_HFBCS"
check_executable "$EXE_POT"
check_executable "$EXE_RC"
check_executable "$EXE_SCATT"
check_executable "$EXE_SCATT_CC"
check_executable "$EXE_BOUND_CC"
check_executable "$EXE_BDE"

#-----------------------------------------------------------
# Calculation 1: Skyrme HF-BCS
#-----------------------------------------------------------
run_skyrme() {
    run_program "[1/7] Running Skyrme HF-BCS..." \
        "$SKYRME_DIR" "$EXE_HFBCS"

    check_file "$SKYRME_DIR/OUTPOT.DAT"
}

#-----------------------------------------------------------
# Calculation 2: Generate potentials
#-----------------------------------------------------------
run_potential_rc() {
    check_file "$SKYRME_DIR/OUTPOT.DAT"
    cp -f "$SKYRME_DIR/OUTPOT.DAT" "$RC_DIR/OUTPOT.DAT"

    run_program "[2/7] Generating radiative-capture potentials..." \
        "$RC_DIR" "$EXE_POT"

    check_file "$RC_DIR/UI.IN"
    check_file "$RC_DIR/UF.IN"
}

run_potential_elastic() {
    check_file "$SKYRME_DIR/OUTPOT.DAT"
    cp -f "$SKYRME_DIR/OUTPOT.DAT" "$EL_DIR/OUTPOT.DAT"

    run_program "[2/7] Generating elastic-scattering potential..." \
        "$EL_DIR" "$EXE_POT"

    check_file "$EL_DIR/UI.IN"
}

run_potential_bde() {
    check_file "$SKYRME_DIR/OUTPOT.DAT"
    cp -f "$SKYRME_DIR/OUTPOT.DAT" "$BDE_DIR/OUTPOT.DAT"

    run_program "[2/7] Generating BDE potentials..." \
        "$BDE_DIR" "$EXE_POT"

    check_file "$BDE_DIR/UI.IN"
    check_file "$BDE_DIR/UF.IN"
}

run_potential_bs() {
    check_file "$SKYRME_DIR/OUTPOT.DAT"
    cp -f "$SKYRME_DIR/OUTPOT.DAT" "$BS_DIR/OUTPOT.DAT"

    run_program "[2/7] Generating bound-state potential..." \
        "$BS_DIR" "$EXE_POT"

    check_file "$BS_DIR/UF.IN"
}

run_potentials() {
    run_potential_rc
    run_potential_elastic
    run_potential_bde
    run_potential_bs
}

#-----------------------------------------------------------
# Calculation 3: Radiative capture
#-----------------------------------------------------------
run_rc() {
    check_file "$RC_DIR/OUTPOT.DAT"

    run_program "[3/7] Running radiative capture..." \
        "$RC_DIR" "$EXE_RC"
}

#-----------------------------------------------------------
# Calculation 4: Single-channel elastic scattering
#-----------------------------------------------------------
run_elastic() {
    check_file "$EL_DIR/OUTPOT.DAT"

    run_program "[4/7] Running single-channel elastic scattering..." \
        "$EL_DIR" "$EXE_SCATT"
}

#-----------------------------------------------------------
# Calculation 5: Beta-delayed proton emission
#-----------------------------------------------------------
run_bde() {
    check_file "$BDE_DIR/OUTPOT.DAT"

    run_program "[5/7] Running beta-delayed proton emission..." \
        "$BDE_DIR" "$EXE_BDE"
}

#-----------------------------------------------------------
# Calculation 6: Coupled-channel elastic scattering
#-----------------------------------------------------------
run_elastic_cc() {
    check_file "$EL_DIR/OUTPOT.DAT"

    run_program "[6/7] Running coupled-channel elastic scattering..." \
        "$EL_DIR" "$EXE_SCATT_CC"
}

#-----------------------------------------------------------
# Calculation 7: Coupled-channel bound states
#-----------------------------------------------------------
run_bound_cc() {
    check_file "$BS_DIR/OUTPOT.DAT"

    run_program "[7/7] Running coupled-channel bound-state calculation..." \
        "$BS_DIR" "$EXE_BOUND_CC"
}

#-----------------------------------------------------------
# Run all calculations
#-----------------------------------------------------------
run_all() {
    echo
    echo "Running the complete Skyrme-HF-RC-EL-BDE calculation..."

    run_skyrme
    run_potentials
    run_rc
    run_elastic
    run_bde
    run_elastic_cc
    run_bound_cc
}

#-----------------------------------------------------------
# Display header
#-----------------------------------------------------------
echo
echo "==========================================================="
echo "              Skyrme-HF-RC-EL-BS-BDE"
echo "==========================================================="
echo " OS             : $PLATFORM"
echo " Architecture   : $ARCH"
echo " Binary folder  : $BIN_DIR"
echo " Working folder : $SCRIPT_DIR"
echo "==========================================================="

#-----------------------------------------------------------
# Select calculation mode
#-----------------------------------------------------------
if [[ $# -eq 0 ]]; then
    echo
    echo " Select calculation option:"
    echo
    echo "   0. Run ALL calculations"
    echo "   1. Run Skyrme HF-BCS"
    echo "   2. Generate potentials (RC + EL + BS + BDE)"
    echo "   3. Run radiative capture (RC)"
    echo "   4. Run single-channel elastic scattering (EL)"
    echo "   5. Run beta-delayed proton emission (BDE)"
    echo "   6. Run coupled-channel elastic scattering (EL_CC)"
    echo "   7. Run coupled-channel bound states (BS_CC)"
    echo

    read -r -p " Enter option [0]: " MODE
    MODE="${MODE:-0}"
elif [[ $# -eq 1 ]]; then
    MODE="$1"
else
    die "Usage: ./run.sh [0|1|2|3|4|5|6|7]"
fi

#-----------------------------------------------------------
# Execute selected calculation
#-----------------------------------------------------------
case "$MODE" in
    0) run_all ;;
    1) run_skyrme ;;
    2) run_potentials ;;
    3) run_rc ;;
    4) run_elastic ;;
    5) run_bde ;;
    6) run_elastic_cc ;;
    7) run_bound_cc ;;
    *) die "Invalid option: $MODE. Please select 0-7." ;;
esac

#-----------------------------------------------------------
# Finish
#-----------------------------------------------------------
echo
echo "==========================================================="
echo " Calculation completed successfully!"
echo "==========================================================="
