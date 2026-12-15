#!/bin/bash
# Render every scene of ORDER one after the other, then assemble.
#   kit/render_all.sh example/scenes_example.py [output_name]
# Scenes already in scenes/ are skipped (FORCE=1 renders them again).
# One scene at a time: two MuJoCo renderers at full size in parallel can run out of memory.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"; MOD="$1"; NAME="${2:-video}"
export SS=${SS:-1.25}
for s in $(python3 -c "import runpy,sys; print(' '.join(runpy.run_path(sys.argv[1])['ORDER']))" "$MOD"); do
  if [ -f "scenes/$s.mp4" ] && [ -z "$FORCE" ]; then continue; fi
  python3 "$KIT/scene.py" "$MOD" "$s" | grep -E "^ok|rror" || true
done
python3 "$KIT/assemble.py" "$MOD" "$NAME"
