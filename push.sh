#!/bin/bash

#===========================================================
# NTG-HCMUE-Codes - GITHUB PUSH SCRIPT
# Nuclear Theory Group - HCMUE
#
# Distribution policy:
#   - Python source code: included
#   - Fortran / C / C++ source code: excluded
#   - Executables, input files, examples, scripts and docs: included
#
# Compatible with Linux and macOS
#===========================================================

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

#-----------------------------------------------------------
# Check Git repository and branch
#-----------------------------------------------------------
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "ERROR: Not a Git repository!"
    exit 1
fi

BRANCH="$(git branch --show-current)"

if [ -z "$BRANCH" ]; then
    echo "ERROR: Detached HEAD!"
    exit 1
fi

#-----------------------------------------------------------
# Commit message
#-----------------------------------------------------------
MSG="$*"
if [ -z "$MSG" ]; then
    MSG="Update NTG-HCMUE-Codes"
fi

echo
echo "==========================================================="
echo " NTG-HCMUE-Codes - GITHUB PUSH"
echo "==========================================================="
echo
echo " Repository : $ROOT"
echo " Branch     : $BRANCH"
echo " Commit     : $MSG"
echo

#-----------------------------------------------------------
# Make sure .gitignore exists
#-----------------------------------------------------------
if [ ! -f "$ROOT/.gitignore" ]; then
    echo "ERROR: .gitignore not found!"
    exit 1
fi

#-----------------------------------------------------------
# Remove tracked Fortran / C / C++ source files from the
# Git index, but keep local files on disk.
#
# Python (.py and .pyi) is intentionally NOT included here.
#-----------------------------------------------------------
echo "Removing tracked Fortran/C/C++ source files from Git index..."

TRACKED_PRIVATE_SOURCE_FILES="$(
    git ls-files |
    grep -Ei '\.(f|for|ftn|f90|f95|f03|f08|c|cc|cpp|cxx|h|hpp)$' ||
    true
)"

if [ -n "$TRACKED_PRIVATE_SOURCE_FILES" ]; then
    printf '%s\n' "$TRACKED_PRIVATE_SOURCE_FILES" |
    while IFS= read -r FILE; do
        [ -n "$FILE" ] || continue
        git rm --cached --ignore-unmatch -- "$FILE" >/dev/null
        echo "  Untracked from Git: $FILE"
    done
else
    echo "  No tracked Fortran/C/C++ source files found."
fi

#-----------------------------------------------------------
# Stage all non-ignored changes.
# Python source files are included because they are not ignored.
#-----------------------------------------------------------
echo
echo "Staging files..."
git add -A

#-----------------------------------------------------------
# Do not stage changes to files that match .gitignore.
# This also protects previously tracked generated outputs.
# Keep staged deletions, since they may be intentional.
#-----------------------------------------------------------
git diff --cached --name-only --diff-filter=ACMRT |
while IFS= read -r FILE; do
    if git check-ignore -q --no-index "$FILE"; then
        git reset -q -- "$FILE"
    fi
done

#-----------------------------------------------------------
# Final safety check:
# Fortran / C / C++ source must not be staged as additions,
# modifications, copies or renames. Python is allowed.
#-----------------------------------------------------------
STAGED_PRIVATE_SOURCE_FILES="$(
    git diff --cached --name-only --diff-filter=ACMRT |
    grep -Ei '\.(f|for|ftn|f90|f95|f03|f08|c|cc|cpp|cxx|h|hpp)$' ||
    true
)"

if [ -n "$STAGED_PRIVATE_SOURCE_FILES" ]; then
    echo
    echo "ERROR: Fortran/C/C++ source code detected in staging!"
    printf '%s\n' "$STAGED_PRIVATE_SOURCE_FILES"
    echo
    echo "Push cancelled. Check .gitignore and staged files."
    exit 1
fi

#-----------------------------------------------------------
# Check changes
#-----------------------------------------------------------
if git diff --cached --quiet; then
    echo
    echo "No changes to commit."
    exit 0
fi

#-----------------------------------------------------------
# Display staged changes
#-----------------------------------------------------------
echo
echo "Files to be committed:"
git diff --cached --stat

echo
echo "Detailed file list:"
git diff --cached --name-status

echo
read -r -p "Continue with commit and push? [y/N] " CONFIRM

case "$CONFIRM" in
    y|Y|yes|YES)
        ;;
    *)
        echo "Push cancelled."
        exit 0
        ;;
esac

#-----------------------------------------------------------
# Commit and push
#-----------------------------------------------------------
echo
echo "Creating commit..."
git commit -m "$MSG"

echo
echo "Pushing to GitHub..."
git push -u origin "$BRANCH"

echo
echo "==========================================================="
echo " SUCCESS: NTG-HCMUE-Codes pushed to GitHub!"
echo "==========================================================="
echo
