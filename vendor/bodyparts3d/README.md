# BodyParts3D (DBCLS) — vendor indexes

3D anatomical meshes keyed by FMA concept IDs. Used for Learn anatomy views in fitness-dev.

| | |
|--|--|
| Version | 4.0 (`LATEST` archive) |
| License | **CC BY 4.0** (relicensed 2025-02-27; some OBJ headers may still cite BY-SA 2.1 JP) |
| Citation | Mitsuhashi et al., *Nucleic Acids Res.* 2009; PMID 18835852 |
| Upstream | https://dbarchive.biosciencedbc.jp/en/bodyparts3d/desc.html |

## In git

- `isa_parts_list_e.txt` — FMA concept → BP representation → English label
- `isa_element_parts.txt` — FMA concept → `FJ####` element / OBJ id
- `partof_parts_list_e.txt` — part-of hierarchy
- `LICENSE.html`, `README_e.html`

## Not in git (fetch)

- `meshes/*.obj` — selective extract from `isa_BP3D_4.0_obj_99.zip` (~136 MB full)

```bash
# rebuild catalog ↔ mesh map (after index or fma_kb_map change)
python3 scripts/build_bp3d_kb_map.py

# download + extract only OBJs referenced by the map
bash scripts/fetch_bodyparts3d_meshes.sh
# optional Learn public dir:
# bash scripts/fetch_bodyparts3d_meshes.sh ~/dev/fitness-dev/public/anatomy/bp3d
```

Map: `registry/bp3d_kb_map.yml` (+ `.json` for the app). Chain: **catalog muscle → FMA → BP3D FJ####.obj**.
