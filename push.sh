
#!/bin/bash

#===========================================================
# NTG-HCMUE-Codes - GITHUB PUSH SCRIPT
# Nuclear Theory Group - HCMUE
# Compatible with Linux and macOS
#===========================================================

set -e

#-----------------------------------------------------------
# Repository check
#-----------------------------------------------------------
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "ERROR: Not a Git repository!"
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
echo " Branch     : $(git branch --show-current)"
echo " Commit     : $MSG"
echo

#-----------------------------------------------------------
# Check changes
#-----------------------------------------------------------
if [ -z "$(git status --porcelain)" ]; then
    echo "No changes to commit."
    exit 0
fi

#-----------------------------------------------------------
# Stage all changes
#-----------------------------------------------------------
echo "Adding changes..."
git add -A

#-----------------------------------------------------------
# Commit
#-----------------------------------------------------------
echo
echo "Creating commit..."
git commit -m "$MSG"

#-----------------------------------------------------------
# Push to GitHub
#-----------------------------------------------------------
echo
echo "Pushing to GitHub..."
git push

#-----------------------------------------------------------
# Completed
#-----------------------------------------------------------
echo
echo "==========================================================="
echo " SUCCESS: NTG-HCMUE-Codes pushed to GitHub!"
echo "==========================================================="
echo
