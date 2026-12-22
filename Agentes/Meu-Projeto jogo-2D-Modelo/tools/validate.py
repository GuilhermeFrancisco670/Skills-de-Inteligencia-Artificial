#!/usr/bin/env python3
"""validate.py - valida style_bible / asset_spec / manifest contra contracts.schema.json."""
import json, re, sys
from pathlib import Path

ROOT = json.loads(Path("contracts/contracts.schema.json").read_text(encoding="utf-8"))

def resolve(node):
    while isinstance(node, dict) and "$ref" in node:
        cur = ROOT
        for part in node["$ref"].lstrip("#/").split("/"):
            cur = cur[part]
        node = cur
    return node

def check(inst, schema, path="$", errs=None):
    errs = [] if errs is None else errs
    s = resolve(schema)
    t = s.get("type")
    ok = {"object": lambda v: isinstance(v, dict), "array": lambda v: isinstance(v, list),
          "string": lambda v: isinstance(v, str),
          "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
          "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
          "boolean": lambda v: isinstance(v, bool), "null": lambda v: v is None}
    types = [t] if isinstance(t, str) else (t or [])
    if types and not any(ok[x](inst) for x in types if x in ok):
        errs.append(f"{path}: tipo esperado {types}"); return errs
    if "enum" in s and inst not in s["enum"]:
        errs.append(f"{path}: valor '{inst}' fora de {s['enum']}")
    if isinstance(inst, str) and "pattern" in s and not re.search(s["pattern"], inst):
        errs.append(f"{path}: '{inst}' nao casa com {s['pattern']}")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in s and inst < s["minimum"]: errs.append(f"{path}: < minimo {s['minimum']}")
        if "maximum" in s and inst > s["maximum"]: errs.append(f"{path}: > maximo {s['maximum']}")
    if isinstance(inst, dict):
        for r in s.get("required", []):
            if r not in inst: errs.append(f"{path}: campo obrigatorio ausente '{r}'")
        props = s.get("properties", {})
        if s.get("additionalProperties") is False:
            for k in inst.keys() - props.keys(): errs.append(f"{path}: campo nao permitido '{k}'")
        for k, v in inst.items():
            if k in props: check(v, props[k], f"{path}.{k}", errs)
    if isinstance(inst, list):
        if len(inst) < s.get("minItems", 0): errs.append(f"{path}: itens < {s['minItems']}")
        if len(inst) > s.get("maxItems", 10**9): errs.append(f"{path}: itens > {s['maxItems']}")
        for i, v in enumerate(inst):
            if "items" in s: check(v, s["items"], f"{path}[{i}]", errs)
    return errs

if __name__ == "__main__":
    kind, file = sys.argv[1], sys.argv[2]
    errs = check(json.loads(Path(file).read_text(encoding="utf-8")), {"$ref": f"#/$defs/{kind}"})
    print(json.dumps({"file": file, "kind": kind, "valid": not errs, "errors": errs},
                     indent=1, ensure_ascii=False))
    sys.exit(0 if not errs else 1)