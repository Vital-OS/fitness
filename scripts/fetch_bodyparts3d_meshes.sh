#!/usr/bin/env bash
# Download BodyParts3D OBJ archive and extract only meshes listed in bp3d_kb_map.
# Indexes stay in git; OBJs (~selective subset) are local/gitignored.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MAP="${ROOT}/registry/bp3d_kb_map.yml"
OUT="${1:-${ROOT}/vendor/bodyparts3d/meshes}"
ARCHIVE_URL="https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/isa_BP3D_4.0_obj_99.zip"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/bodyparts3d/isa_BP3D_4.0_obj_99.zip"

if [[ ! -f "$MAP" ]]; then
  echo "missing $MAP — run scripts/build_bp3d_kb_map.py first" >&2
  exit 1
fi

mkdir -p "$(dirname "$CACHE")" "$OUT"

if [[ ! -f "$CACHE" ]]; then
  echo "downloading archive → $CACHE"
  curl -fL --no-progress-meter -o "$CACHE.partial" "$ARCHIVE_URL"
  mv "$CACHE.partial" "$CACHE"
else
  echo "using cached archive $CACHE"
fi

mapfile -t OBJS < <(MAP="$MAP" python3 - <<'PY'
import os, yaml
doc = yaml.safe_load(open(os.environ["MAP"], encoding="utf-8"))
seen = set()
for m in doc.get("muscles") or []:
    for mesh in m.get("meshes") or []:
        obj = mesh.get("obj")
        if obj and obj not in seen:
            seen.add(obj)
            print(obj)
PY
)

if [[ ${#OBJS[@]} -eq 0 ]]; then
  echo "no objs in map" >&2
  exit 1
fi

echo "extracting ${#OBJS[@]} objs → $OUT"
# Archive layout: files may be nested; unzip -j flattens
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Build zip member list (paths containing FJ####.obj)
python3 - <<'PY' "$CACHE" "$TMP/wanted.txt" "${OBJS[@]}"
import sys, zipfile
from pathlib import Path
zf_path, want_path, *objs = sys.argv[1:]
want = set(objs)
with zipfile.ZipFile(zf_path) as zf:
    members = []
    for name in zf.namelist():
        base = Path(name).name
        if base in want:
            members.append(name)
            want.discard(base)
    Path(want_path).write_text("\n".join(members) + ("\n" if members else ""), encoding="utf-8")
    if want:
        print(f"WARN missing in archive: {sorted(want)}", file=sys.stderr)
    print(f"members={len(members)}")
PY

if [[ ! -s "$TMP/wanted.txt" ]]; then
  echo "no matching members in archive" >&2
  exit 1
fi

while IFS= read -r member; do
  [[ -z "$member" ]] && continue
  unzip -qo -j "$CACHE" "$member" -d "$OUT"
done < "$TMP/wanted.txt"

echo "done: $(ls -1 "$OUT"/*.obj 2>/dev/null | wc -l) objs in $OUT"
echo "CC BY 4.0 — attribute BodyParts3D / DBCLS when shipping UI."
