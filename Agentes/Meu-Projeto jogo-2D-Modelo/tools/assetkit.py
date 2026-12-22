#!/usr/bin/env python3
"""assetkit.py - pos-processamento deterministico + QA de assets 2D."""
from __future__ import annotations
import argparse, json, hashlib, re
from pathlib import Path
import numpy as np
from PIL import Image

KEY = (255, 0, 255)          # fundo cromatico exigido nos prompts
THR = 127                    # limiar de alpha binario

def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def arr(im):
    return np.array(im.convert("RGBA")).astype(np.int32)

def im_of(a):
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]

# ---------- pos-processamento ----------
def remove_bg(a, tol=60):
    """Zera o alpha do fundo cromatico conectado as bordas (nao come o interior)."""
    d = np.abs(a[..., :3] - np.array(KEY, dtype=np.int32)).sum(axis=2)
    cand = d <= tol
    seed = np.zeros_like(cand)
    seed[0, :] = cand[0, :]; seed[-1, :] = cand[-1, :]
    seed[:, 0] = cand[:, 0]; seed[:, -1] = cand[:, -1]
    while True:
        g = seed.copy()
        g[1:, :] |= seed[:-1, :]; g[:-1, :] |= seed[1:, :]
        g[:, 1:] |= seed[:, :-1]; g[:, :-1] |= seed[:, 1:]
        g &= cand
        if np.array_equal(g, seed):
            break
        seed = g
    a[seed, 3] = 0
    return a

def bbox(a):
    ys, xs = np.where(a[..., 3] > THR)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1

def fit_frames(frames, gw, gh, pivot="bottom-center", margin=1):
    """Escala UNICA para todos os frames + pivot fixo + gutter de seguranca."""
    boxes = [bbox(f) for f in frames]
    if any(b is None for b in boxes):
        raise ValueError("frame vazio: geracao falhou, nao tente normalizar")
    ws = [b[2] - b[0] for b in boxes]; hs = [b[3] - b[1] for b in boxes]
    s = min((gw - 2 * margin) / max(ws), (gh - 2 * margin) / max(hs))
    out = []
    for f, b in zip(frames, boxes):
        crop = im_of(f).crop(b)
        nw, nh = max(1, round((b[2] - b[0]) * s)), max(1, round((b[3] - b[1]) * s))
        crop = crop.resize((nw, nh), Image.BOX)
        canvas = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        x = (gw - nw) // 2
        y = gh - margin - nh if pivot.startswith("bottom") else (gh - nh) // 2
        canvas.paste(crop, (x, y))
        out.append(arr(canvas))
    return out

def quantize(a, palette):
    """Mapeia cada pixel opaco para a cor MAIS PROXIMA da paleta locked; alpha binario."""
    pal = np.array([hex_to_rgb(c) for c in palette], dtype=np.int32)
    px = a[..., :3]
    mind = np.full(px.shape[:2], 1e18)
    idx = np.zeros(px.shape[:2], dtype=np.int32)
    for i, c in enumerate(pal):
        d = ((px - c) ** 2).sum(axis=2)
        m = d < mind
        mind[m] = d[m]; idx[m] = i
    out = np.zeros_like(a)
    out[..., :3] = pal[idx]
    out[..., 3] = np.where(a[..., 3] > THR, 255, 0)
    return out

def cmd_normalize(args):
    style, spec = load(args.style), load(args.spec)
    gw, gh = spec["grid"]["w"], spec["grid"]["h"]
    n = int(spec.get("frames", 1))
    raw = Image.open(args.infile).convert("RGBA")
    W, H = raw.size
    if W % n:
        raise SystemExit(f"ERRO: largura {W} nao divisivel por {n} frames")
    fw = W // n
    frames = [arr(raw.crop((i * fw, 0, (i + 1) * fw, H))) for i in range(n)]
    frames = [remove_bg(f, args.tol) for f in frames]
    frames = fit_frames(frames, gw, gh, spec.get("pivot", "bottom-center"),
                        int(spec.get("safe_margin_px", 1)))
    frames = [quantize(f, style["palette"]) for f in frames]
    sheet = np.concatenate(frames, axis=1)
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    im_of(sheet).save(out)
    print(json.dumps({"ok": True, "out": str(out), "frames": n,
                      "grid": [gw, gh], "sheet_px": [sheet.shape[1], sheet.shape[0]],
                      "sha": sha(out)}, ensure_ascii=False))

# ---------- QA ----------
def blocky(a, k):
    if k <= 1:
        return True
    h, w = a.shape[:2]
    if w % k or h % k:
        return False
    small = im_of(a).resize((w // k, h // k), Image.NEAREST)
    return np.array_equal(arr(small.resize((w, h), Image.NEAREST)), a)

def cmd_qa(args):
    style, spec = load(args.style), load(args.spec)
    a = arr(Image.open(args.infile))
    H, W = a.shape[:2]
    gw, gh = spec["grid"]["w"], spec["grid"]["h"]
    n = int(spec.get("frames", 1))
    acc = spec.get("acceptance", {})
    k = int(spec.get("pixel_scale", 1))      # 1 = arte no grid nativo; 4 = export 4x
    ew, eh = gw * k, gh * k                  # tamanho esperado de cada frame
    pal = {hex_to_rgb(c) for c in style["palette"]}
    checks = []

    def add(cid, ok, detail, fix, warn_only=False):
        st = "pass" if ok else ("warn" if warn_only else "fail")
        checks.append({"id": cid, "status": st, "detail": detail, "fix": fix})

    add("dimensions", (W, H) == (ew * n, eh), f"{W}x{H} esperado {ew*n}x{eh}",
        "sprite-tech: rodar normalize com o grid do asset_spec")

    alpha = a[..., 3]
    semi = int(((alpha > 0) & (alpha < 255)).sum())
    add("alpha_binary", semi == 0, f"{semi} pixels semitransparentes",
        "sprite-tech: alpha binario no normalize (sem anti-aliasing)")

    opaque = alpha == 255
    cols = {tuple(c) for c in a[..., :3][opaque]}
    off = cols - pal
    add("palette_locked", len(off) == 0, f"{len(off)} cores fora da paleta",
        "sprite-tech: requantizar; se >5% fora, art-director revisa a paleta")

    grid_ok = blocky(a, k)
    add("pixel_grid", grid_ok, f"blocos {k}x{k} uniformes: {grid_ok}",
        "asset-generator: refazer no gerador de pixel real ou reduzir ao grid (sem upscale)")

    frames = [a[:, i * ew:(i + 1) * ew] for i in range(n)]
    edges = acc.get("border_clear", ["left", "right", "top"])
    bleed = []
    for i, f in enumerate(frames):
        hit = (("left" in edges and f[:, 0, 3].any()) or
               ("right" in edges and f[:, -1, 3].any()) or
               ("top" in edges and f[0, :, 3].any()))
        if hit:
            bleed.append(i)
    add("no_frame_bleed", not bleed, f"frames com toque na borda: {bleed}",
        "asset-generator: regenerar a folha com gutters; sprite-tech: refatiar por bbox")

    cx, bot, hh = [], [], []
    for f in frames:
        b = bbox(f)
        if b is None:
            cx.append(0); bot.append(0); hh.append(0); continue
        cx.append((b[0] + b[2]) / 2); bot.append(b[3]); hh.append(b[3] - b[1])
    drift = max(cx) - min(cx) if cx else 0
    dv = max(bot) - min(bot) if bot else 0
    hv = max(hh) - min(hh) if hh else 0
    tol = acc.get("max_drift_px", 1) * k
    add("no_frame_drift", drift <= tol and dv <= tol,
        f"drift_x={drift}px drift_base={dv}px",
        "sprite-tech: realinhar por pivot com escala unica; nunca escalar frame a frame")
    add("scale_stable", hv <= acc.get("max_height_var_px", 1) * k, f"var_altura={hv}px",
        "asset-generator: mesma referencia-mestre e mesma altura de personagem em todos os frames")

    near = (np.abs(a[..., :3] - np.array(KEY)).sum(axis=2) <= 90) & opaque
    add("no_chroma_halo", int(near.sum()) == 0, f"{int(near.sum())} pixels de halo",
        "sprite-tech: aumentar tolerancia do chroma key e requantizar")

    if spec.get("type") == "tile":
        rgb = a[..., :3]
        lines = {"top": (rgb[0], rgb[1]), "bottom": (rgb[-1], rgb[-2]),
                 "left": (rgb[:, 0], rgb[:, 1]), "right": (rgb[:, -1], rgb[:, -2])}
        framed = [side for side, (b, inner) in lines.items()
                  if np.abs(b - b[0]).max() <= 6 and np.abs(b - inner).mean() > 12]
        add("tile_no_frame", not framed, f"bordas com moldura desenhada: {framed}",
            "asset-generator: regenerar pedindo tile sem borda/moldura/contorno")
        sv = np.abs(rgb[:, 0] - rgb[:, -1]).mean(); iv = np.abs(np.diff(rgb, axis=1)).mean()
        sh = np.abs(rgb[0] - rgb[-1]).mean(); ih = np.abs(np.diff(rgb, axis=0)).mean()
        r = acc.get("max_seam_ratio", 1.6)
        add("tile_seam_hint", sv <= r * iv + 2 and sh <= r * ih + 2,
            f"emenda_v={sv:.1f}/interna={iv:.1f} emenda_h={sh:.1f}/interna={ih:.1f}",
            "auditor: montar grade 3x3 e inspecionar visualmente (heuristica, nao veredito)",
            warn_only=True)

    pat = acc.get("name_pattern", r"^[a-z]+_[a-z0-9_]+_(sheet|icon|tile|static)(_x\d+)?(_\d{2})?\.png$")
    name = Path(args.infile).name
    add("naming", bool(re.match(pat, name)), name,
        "sprite-tech: renomear conforme convencao do manifest")

    verdict = "fail" if any(c["status"] == "fail" for c in checks) else "pass"
    rep = {"asset": spec["id"], "file": str(args.infile), "sha": sha(args.infile),
           "verdict": verdict, "checks": checks,
           "metrics": {"drift_x": drift, "drift_base": dv, "height_var": hv}}
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    raise SystemExit(0 if verdict == "pass" else 1)

# ---------- preview ----------
def cmd_preview(args):
    spec = load(args.spec)
    k = int(spec.get("pixel_scale", 1))
    gw, gh = spec["grid"]["w"] * k, spec["grid"]["h"] * k
    n = int(spec.get("frames", 1))
    sheet = Image.open(args.infile).convert("RGBA")
    bg = Image.new("RGBA", (gw, gh), tuple(hex_to_rgb(args.bg)) + (255,))
    frames = []
    for i in range(n):
        f = sheet.crop((i * gw, 0, (i + 1) * gw, gh))
        comp = Image.alpha_composite(bg, f).resize((gw * args.zoom, gh * args.zoom), Image.NEAREST)
        frames.append(comp.convert("P", palette=Image.ADAPTIVE))
    frames[0].save(args.out, save_all=True, append_images=frames[1:],
                   duration=int(1000 / spec.get("fps", 8)), loop=0, optimize=False)
    print(json.dumps({"ok": True, "out": args.out, "frames": n}))

def main():
    p = argparse.ArgumentParser(description="Kit deterministico de assets 2D")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("normalize"); a.add_argument("--in", dest="infile", required=True)
    a.add_argument("--style", required=True); a.add_argument("--spec", required=True)
    a.add_argument("--out", required=True); a.add_argument("--tol", type=int, default=60)
    a.set_defaults(fn=cmd_normalize)
    b = sub.add_parser("qa"); b.add_argument("--in", dest="infile", required=True)
    b.add_argument("--style", required=True); b.add_argument("--spec", required=True)
    b.add_argument("--report", required=True); b.set_defaults(fn=cmd_qa)
    c = sub.add_parser("preview"); c.add_argument("--in", dest="infile", required=True)
    c.add_argument("--spec", required=True); c.add_argument("--out", required=True)
    c.add_argument("--zoom", type=int, default=4); c.add_argument("--bg", default="#202028")
    c.set_defaults(fn=cmd_preview)
    args = p.parse_args(); args.fn(args)

if __name__ == "__main__":
    main()