#!/bin/zsh
# The languages' readers: the hl package's native reader artifact, built for this project (see
# ../hl/tools/readers.sh), and its path printed.
set -euo pipefail
cd "$(dirname $0)/.."
exec ../hl/tools/readers.sh "$PWD"
