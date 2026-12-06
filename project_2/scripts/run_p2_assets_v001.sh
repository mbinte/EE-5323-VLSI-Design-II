#!/usr/bin/env bash
# Runs the four waveform testbenches on the server and copies the Virtuoso library P2RF_v003 into the submission folder.
# Needs the SSH socket open. Nothing is deleted or overwritten.
set -uo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
STD="$HERE/../STDCELL-agent"
SIM="$HERE/simulation_wave"
cd "$STD" || exit 1
ssh -S /tmp/codex-kh02.sock -O check binte005@ece-kh2120-10.ece.umn.edu || { echo "SSH socket is not open, open it first"; exit 2; }
J="uv run --no-project --with gdstk python infra/manual_job.py sim"
for tb in tb_dec_wave_v001 tb_rf_func_wave_v001 tb_rf_delay_wave_v001 tb_rf_fmax_wave_v001; do
  echo "=== $tb"
  $J "$SIM/$tb.sp" "$SIM/rf_v004.sp" | tail -n 25
done
DEST="$HERE/binte005_Project2"
mkdir -p "$DEST"
if [ -e "$DEST/P2RF_v003" ]; then
  echo "library already copied, skipping"
else
  ssh -S /tmp/codex-kh02.sock binte005@ece-kh2120-10.ece.umn.edu "cd ~/EE5324_STDCELL/virtuoso && tar cf - --exclude='*cdslck*' P2RF_v003" | tar xf - -C "$DEST"
  echo "library copied to $DEST/P2RF_v003"
fi
echo ALL DONE
