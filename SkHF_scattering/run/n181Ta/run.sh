#!/bin/bash
#$ -S /bin/bash
#$ -N Anh
#$ -l h_rt=800:00:00
#$ -pe smp 4
#$ -cwd
#$ -j y

set -Eeuo pipefail

# ============================================================
# USER CONFIGURATION
# ============================================================

keyrun=0                    # 0: HF + scattering, 1: HF only, 2: scattering only

skyrme="SKM*"
nscatt="1.0000"

AT=181
ZT=73
ZP=0

ZTZP=$((ZT * ZP))
masses="${AT}.0"
tagname="${ZP}_${ZT}_${AT}_nofit"

# ============================================================
# DIRECTORY AND EXECUTABLE PATHS
# ============================================================

WORK_DIR="$PWD"

# The executables are stored in platform-specific subdirectories:
#   bin/linux-x86_64/
#   bin/macos-arm64/
BIN_ROOT="$(cd "$WORK_DIR/../../" && pwd)/bin"

OS_NAME="$(uname -s)"
ARCH_NAME="$(uname -m)"

case "$OS_NAME:$ARCH_NAME" in
    Linux:x86_64)
        PLATFORM_DIR="linux-x86_64"
        ;;
    Darwin:arm64)
        PLATFORM_DIR="macos-arm64"
        ;;
    *)
        echo "ERROR: Unsupported operating system/architecture: $OS_NAME/$ARCH_NAME" >&2
        echo "Supported platforms: Linux x86_64, macOS arm64." >&2
        exit 1
        ;;
esac

BIN_DIR="$BIN_ROOT/$PLATFORM_DIR"

if [[ ! -d "$BIN_DIR" ]]; then
    echo "ERROR: Platform binary directory not found: $BIN_DIR" >&2
    exit 1
fi

skyrmerpapath="$BIN_DIR/skyrme_rpa"
skomppath="$BIN_DIR/POT_SKOMP"
scattpath="$BIN_DIR/SCATT_SKOMP_STD"

echo "Detected platform: $PLATFORM_DIR"

# ============================================================
# RUN SELECTION
# ============================================================

RUN_HF=0
RUN_SCATT=0

case "$keyrun" in
    0)
        RUN_HF=1
        RUN_SCATT=1
        ;;
    1)
        RUN_HF=1
        ;;
    2)
        RUN_SCATT=1
        ;;
    *)
        echo "ERROR: Invalid keyrun='$keyrun'. Use 0, 1, or 2." >&2
        exit 1
        ;;
esac

# ============================================================
# HELPER FUNCTIONS
# ============================================================

check_executable() {
    local executable="$1"

    if [[ ! -x "$executable" ]]; then
        echo "ERROR: Executable not found or not executable: $executable" >&2
        exit 1
    fi
}

backup_output() {
    local source_file="$1"
    local destination_file="$2"

    if [[ ! -f "$source_file" ]]; then
        echo "ERROR: Expected output file not found: $source_file" >&2
        exit 1
    fi

    cp -f "$source_file" "$destination_file"
}

# ============================================================
# PREPARE DIRECTORIES
# ============================================================

if (( RUN_HF )); then
    mkdir -p "$WORK_DIR/skyrme_rpa"
fi

if (( RUN_SCATT )); then
    mkdir -p "$WORK_DIR/SCATT"
fi

# ============================================================
# GENERATE INPUT FILES
# ============================================================

if (( RUN_HF )); then
    cat > "$WORK_DIR/skyrme_rpa/skyrme_rpa.in" << EOF
$skyrme
400 0.05
$AT $ZT
0.0001 300
INCLUDE ALL
EOF

    if [[ ! -f "$WORK_DIR/skyrme_parameters.in" ]]; then
        echo "ERROR: skyrme_parameters.in was not found in $WORK_DIR." >&2
        exit 1
    fi

    cp -f "$WORK_DIR/skyrme_parameters.in" \
          "$WORK_DIR/skyrme_rpa/skyrme.in"
fi

if (( RUN_SCATT )); then
    cat > "$WORK_DIR/SCATT/PARA.IN" << EOF
NRIN      NROUT     DR
400       2000      0.05
KZ12
$ZTZP
EDEP
0.000
RECEN     RESO      REED      REMS
$nscatt    1.000     1.000     1.000
EOF

    cat > "$WORK_DIR/SCATT/SCATT.IN" << EOF
NR        DR                                                            (Number of steps, step size)
2000      0.05
AT        AP        ZT        ZP        IT        IP                    (Masses, charges, and spins)
$masses      1.0079707 $ZT         $ZP         0         1
LMAX                                                                    (Maximum value of ell)
5
NE        E0        DE                                                  (Number of energies, initial energy, energy step)
1         0.148     0.01
IDEG                                                                    (Angle for printing)
180
KLI       KJI                                                           (JI = 1 for j = l + 1/2, JI = 2 for j = l - 1/2)
0         1
EF        REED                                                          (Energy dependence: REED*(1-m*/m)*(E-EF))
0.        $nscatt
EOF
fi

# ============================================================
# RUN HARTREE-FOCK CALCULATION
# ============================================================

if (( RUN_HF )); then
    check_executable "$skyrmerpapath"

    echo "Running Skyrme Hartree-Fock calculation..."

    (
        cd "$WORK_DIR/skyrme_rpa"
        "$skyrmerpapath"
    )

    echo "Skyrme Hartree-Fock calculation completed."
fi

# ============================================================
# RUN OPTICAL-POTENTIAL AND SCATTERING CALCULATIONS
# ============================================================

if (( RUN_SCATT )); then
    check_executable "$skomppath"
    check_executable "$scattpath"

    source_potential="$WORK_DIR/skyrme_rpa/OUTPOT.DAT"

    if [[ ! -f "$source_potential" ]]; then
        echo "ERROR: $source_potential was not found." >&2
        echo "For keyrun=2, provide an existing HF output in skyrme_rpa/." >&2
        exit 1
    fi

    cp -f "$source_potential" "$WORK_DIR/SCATT/OUTPOT.DAT"

    echo "Running optical-potential calculation and scattering..."

    (
        cd "$WORK_DIR/SCATT"
        "$skomppath"
        "$scattpath"
    )

    echo "Scattering calculation completed."

    # Preserve the generated output files using descriptive names.
    backup_output "$WORK_DIR/SCATT/DELTA.DAT" \
        "$WORK_DIR/SCATT/DELTA_${skyrme}_${tagname}.DAT"

    backup_output "$WORK_DIR/SCATT/DXS_THETA.DAT" \
        "$WORK_DIR/SCATT/DXS_THETA_${skyrme}_${tagname}.DAT"

    backup_output "$WORK_DIR/SCATT/DXS.DAT" \
        "$WORK_DIR/SCATT/DXS_${skyrme}_${tagname}.DAT"

    backup_output "$WORK_DIR/SCATT/TXS_E.DAT" \
        "$WORK_DIR/SCATT/TXS_E_${skyrme}_${tagname}.DAT"

    backup_output "$WORK_DIR/SCATT/UPOT.IN" \
        "$WORK_DIR/SCATT/UPOT_${skyrme}_${tagname}.IN"
fi

# ============================================================
# FINISH
# ============================================================

echo "Calculation finished: $(date)"
