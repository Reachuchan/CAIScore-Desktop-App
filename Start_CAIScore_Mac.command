#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="/Library/Frameworks/R.framework/Resources/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! python3 -c 'import tkinter' || ! command -v Rscript >/dev/null; then
  echo "Requires Python 3 with Tk and Rscript. See README.md."
  exit 1
fi
shasum -a 256 -c resources.sha256
Rscript --vanilla -e 'for (p in c("CAIScore","UCell","AUCell","GSVA","BiocParallel")) if (!requireNamespace(p,quietly=TRUE)) stop(paste("Missing R package:",p))'
if ! python3 caiscore_desktop_app.py --check-sample; then
  echo "Sample failed. Check R packages and CAIScore_sample_error.txt. See README.md."
  exit 1
fi
exec python3 caiscore_desktop_app.py
