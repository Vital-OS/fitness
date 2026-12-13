#!/usr/bin/env python3
"""Build registry/bp3d_kb_map.yml + .json from BodyParts3D indexes × fma_kb_map."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BP = ROOT / "vendor" / "bodyparts3d"

# When BP3D has no whole-muscle concept, fan out to part-level FMA concepts.
ALIASES: dict[str, list[str]] = {
    "101_pectoralis_major": ["FMA34687", "FMA34696", "FMA34699"],
    "103_pectoralis_major_sternal": ["FMA34696"],
    "401_triceps_brachii": ["FMA37692", "FMA37693", "FMA37694"],
    "402_biceps_brachii": ["FMA37682", "FMA37683"],
    "405b_flexor_carpi_ulnaris": ["FMA38615", "FMA38616"],
    "202_trapezius": ["FMA32555", "FMA32556", "FMA32557"],
    "604a_biceps_femoris": ["FMA45887", "FMA45890"],
    "607_iliopsoas": ["FMA18060", "FMA22310"],
    "701_gastrocnemius": ["FMA45956", "FMA45959"],
}


def load_parts() -> dict[str, dict]:
    out: dict[str, dict] = {}
    with (BP / "isa_parts_list_e.txt").open(encoding="utf-8") as f:
        next(f)
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 3:
                continue
            out[cols[0]] = {"representation_id": cols[1], "en": cols[2]}
    return out


def load_elements() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = defaultdict(list)
    with (BP / "isa_element_parts.txt").open(encoding="utf-8") as f:
        next(f)
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 3:
                continue
            out[cols[0]].append(
                {"element_file_id": cols[2], "name": cols[1], "obj": f"{cols[2]}.obj"}
            )
    return out


def resolve(keys: list[str], parts: dict, elements: dict):
    meshes: list[dict] = []
    seen: set[str] = set()
    reps: list[str] = []
    labels: list[str] = []
    for key in keys:
        part = parts.get(key)
        if part:
            reps.append(part["representation_id"])
            labels.append(part["en"])
        for m in elements.get(key, []):
            if m["element_file_id"] in seen:
                continue
            seen.add(m["element_file_id"])
            meshes.append(m)
    return reps, labels, meshes


def main() -> None:
    if not (BP / "isa_parts_list_e.txt").is_file():
        raise SystemExit(f"missing BP3D indexes under {BP} — download first")

    parts = load_parts()
    elements = load_elements()
    fma_map = yaml.safe_load((ROOT / "registry" / "fma_kb_map.yml").read_text())

    linked: list[dict] = []
    missing: list[dict] = []
    for m in fma_map["muscles"]:
        primary = f"FMA{m['fma_id'].replace('FMA:', '')}"
        keys: list[str] = []
        for k in [primary, *ALIASES.get(m["catalog_id"], [])]:
            if k not in keys:
                keys.append(k)
        reps, labels, meshes = resolve(keys, parts, elements)
        row = {
            "catalog_id": m["catalog_id"],
            "fma_id": m["fma_id"],
            "path": m["path"],
            "label_en": m["label_en"],
            "label_de": m["label_de"],
            "bp3d_concepts": keys,
            "bp3d_representation_ids": reps,
            "bp3d_labels_en": labels,
            "meshes": meshes,
            "mesh_count": len(meshes),
            "alias_used": bool(ALIASES.get(m["catalog_id"]))
            and primary not in parts
            and primary not in elements,
        }
        if meshes:
            linked.append(row)
        else:
            missing.append(
                {"catalog_id": m["catalog_id"], "fma_id": m["fma_id"], "tried": keys}
            )

    doc = {
        "source": "BodyParts3D 4.0 (DBCLS)",
        "license": "CC BY 4.0 — see vendor/bodyparts3d/LICENSE.html",
        "attribution": (
            "BodyParts3D, © The Database Center for Life Science "
            "licensed under CC Attribution 4.0 International"
        ),
        "citation": "Mitsuhashi et al., Nucleic Acids Res. 2009; PMID 18835852",
        "indexes": [
            "vendor/bodyparts3d/isa_parts_list_e.txt",
            "vendor/bodyparts3d/isa_element_parts.txt",
        ],
        "meshes_archive": (
            "https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/"
            "isa_BP3D_4.0_obj_99.zip"
        ),
        "note": (
            "Selfmade muscles/ + fma_kb_map remain SSOT. Composite muscles use "
            "ALIASES when whole-FMA is missing in BP3D. Fetch OBJs via "
            "scripts/fetch_bodyparts3d_meshes.sh."
        ),
        "linked_count": len(linked),
        "missing_count": len(missing),
        "muscles": linked,
        "missing_fma": missing,
    }
    (ROOT / "registry" / "bp3d_kb_map.yml").write_text(
        yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )

    slim = {
        "attribution": doc["attribution"],
        "license": "CC-BY-4.0",
        "meshBase": "anatomy/bp3d/",
        "byCatalogId": {
            r["catalog_id"]: {
                "label_de": r["label_de"],
                "label_en": r["label_en"],
                "fma_id": r["fma_id"],
                "objs": [x["obj"] for x in r["meshes"]],
            }
            for r in linked
        },
    }
    (ROOT / "registry" / "bp3d_kb_map.json").write_text(
        json.dumps(slim, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"linked={len(linked)} missing={len(missing)} "
        f"objs={sum(r['mesh_count'] for r in linked)}"
    )
    if missing:
        print("missing:", ", ".join(m["catalog_id"] for m in missing))


if __name__ == "__main__":
    main()
