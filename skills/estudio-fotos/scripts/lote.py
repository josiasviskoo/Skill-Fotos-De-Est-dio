#!/usr/bin/env python3
"""lote.py — monta os prompts com identidade travada a partir de um pedido JSON e,
opcionalmente, gera as imagens via Codex CLI (scripts/gerar.sh).

Uso:
  python3 lote.py pedidos/ensaio.json --refs referencias --somente-prompts
  python3 lote.py pedidos/ensaio.json --refs referencias --saida saida/ensaio
  python3 lote.py pedidos/ensaio.json --refs referencias --so 2,5      # regera só as fotos 2 e 5

Só usa a biblioteca padrão do Python.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EXTS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_REFS = 5

# Ordem de preferência por enquadramento (tipos de referência).
PREFERENCIA = {
    "close": ["rosto_frente", "rosto_34", "rosto_34", "rosto_sorrindo", "rosto_perfil", "rosto"],
    "meio_corpo": ["rosto_frente", "rosto_34", "rosto_34", "meio_corpo", "corpo_frente", "rosto"],
    "corpo_inteiro": ["rosto_frente", "corpo_frente", "corpo_lateral", "rosto_34", "meio_corpo", "corpo"],
    "costas": ["rosto_frente", "corpo_costas", "corpo_frente", "corpo_lateral", "corpo"],
}

DESCRICAO_TIPO = {
    "rosto_frente": "face, front view",
    "rosto_34": "face, three-quarter view",
    "rosto_perfil": "face, profile view",
    "rosto_sorrindo": "face, smiling with teeth",
    "rosto": "face, other angle",
    "meio_corpo": "half body, front",
    "corpo_frente": "full body, front",
    "corpo_lateral": "full body, side",
    "corpo_costas": "full body, back",
    "corpo": "full body, other pose",
    "extra": "additional reference of the same person",
}

ENQUADRAMENTO = {
    "close": "close-up portrait, head and shoulders, face fills most of the frame",
    "meio_corpo": "medium shot, from the waist up",
    "corpo_inteiro": "full-body shot, head to toe fully visible, feet not cropped",
    "costas": "full-body shot from behind, the person looking back over the shoulder so the face is visible",
}

CAMERA = {
    "close": "full-frame camera, 85mm prime, f/2.8, eye-level, focus on the nearest eye",
    "meio_corpo": "full-frame camera, 70mm, f/4, eye-level, natural perspective",
    "corpo_inteiro": "full-frame camera, 50mm prime, f/5.6, camera at waist height, no wide-angle distortion",
    "costas": "full-frame camera, 70mm, f/4, eye-level",
}


def classificar(nome: str) -> str:
    n = nome.lower()
    if any(k in n for k in ("costas", "back")):
        return "corpo_costas"
    if "meio" in n or "half" in n:
        return "meio_corpo"
    if any(k in n for k in ("rosto", "face", "close")):
        if "sorri" in n or "smil" in n:
            return "rosto_sorrindo"
        if "perfil" in n or "profile" in n:
            return "rosto_perfil"
        if "34" in n or "3-4" in n or "3_4" in n or "tres_quartos" in n:
            return "rosto_34"
        if "frente" in n or "front" in n:
            return "rosto_frente"
        return "rosto"
    if any(k in n for k in ("corpo", "body")):
        if "lateral" in n or "lado" in n or "side" in n:
            return "corpo_lateral"
        if "frente" in n or "front" in n:
            return "corpo_frente"
        return "corpo"
    return "extra"


def carregar_refs(pasta: Path):
    arquivos = sorted(p for p in pasta.iterdir() if p.suffix.lower() in EXTS)
    if not arquivos:
        sys.exit(f"ERRO: nenhuma foto em {pasta}")
    return [(p, classificar(p.stem)) for p in arquivos]


def escolher_refs(refs, enquadramento, manual=None):
    if manual:
        sel = []
        for m in manual:
            achou = [p for p, _ in refs if p.stem.startswith(m) or p.name == m]
            if not achou:
                sys.exit(f"ERRO: referência '{m}' não encontrada")
            sel.append((achou[0], classificar(achou[0].stem)))
        return sel[:16]

    sel, usados = [], set()

    def pegar(cond):
        for p, t in refs:
            if p not in usados and cond(t):
                usados.add(p)
                sel.append((p, t))
                return True
        return False

    for tipo in PREFERENCIA.get(enquadramento, PREFERENCIA["meio_corpo"]):
        if len(sel) >= MAX_REFS:
            break
        pegar(lambda t, tipo=tipo: t == tipo)
    # Âncora: se não existe rosto_frente, o primeiro rosto vira a Imagem 1.
    if not any(t == "rosto_frente" for _, t in sel):
        rostos = [x for x in sel if x[1].startswith("rosto")]
        if not rostos and pegar(lambda t: t.startswith("rosto")):
            rostos = [sel[-1]]
        if rostos:
            sel.remove(rostos[0])
            sel.insert(0, rostos[0])
    # Completa com o tipo que combina, depois com o resto.
    precisa_corpo = enquadramento in ("corpo_inteiro", "costas", "meio_corpo")
    while len(sel) < min(MAX_REFS, 3) and (
        pegar(lambda t: t.startswith("corpo" if precisa_corpo else "rosto")) or pegar(lambda t: True)
    ):
        pass
    return sel[:MAX_REFS]


def texto(v, padrao=""):
    if isinstance(v, list):
        return "; ".join(v)
    return v or padrao


REALISMO = {
    "estudio": [
        "REALISM (must look like a real, lightly retouched frame from a professional studio session — not a render):",
        "- Captured in camera: real strobe light physics, catchlights in the eyes matching the shape of the light modifier, believable shadow falloff, soft contact shadow where the body meets the floor or backdrop.",
        "- Skin: visible pores, fine vellus hair, slight natural redness and uneven tone, tiny blemishes; no smoothing, no waxy highlights, no porcelain look.",
        "- Hair: flyaways, a few stray strands, natural clumping; not perfectly separated fibers.",
        "- Clothing: real fabric weight, wrinkles, seams and drape; garments sit on the body naturally.",
        "- Body language: relaxed, unforced pose and hands, as directed by a photographer on set; natural facial asymmetry.",
        "- Optics: true depth of field for the stated aperture, faint lens vignetting, very fine sensor grain, no over-sharpening.",
        "- Color: neutral, accurate white balance and skin tones; no HDR, no heavy filters, no oversaturation.",
    ],
    "lifestyle": [
        "REALISM (must look like a real candid photo taken by a photographer on location — not a render):",
        "- Existing ambient light of the place, believable shadows and reflections; slightly imperfect, off-center framing.",
        "- Skin with pores, fine vellus hair, small blemishes and natural tone variation; no smoothing.",
        "- Hair with flyaways; clothing with real wrinkles and drape; caught-in-the-moment pose, not a stiff photoshoot pose.",
        "- True optical depth of field, mild sensor grain, natural color, no HDR, no filters.",
    ],
    "celular": [
        "REALISM (must look like an everyday smartphone photo that could be posted on a real social feed):",
        "- Phone camera look: deeper depth of field, mild sensor noise, slight sharpening artifacts, natural or practical light.",
        "- Slightly imperfect framing: small tilt, uneven negative space, minor cropping.",
        "- Skin with pores, fine hair, tiny blemishes; hair with flyaways; spontaneous expression; no beauty filter.",
    ],
}

AVOID = ("different face, face drift, look-alike, CGI, 3D render, doll or porcelain skin, plastic skin, airbrushed look, "
         "beauty-app face reshaping, huge eyes, perfectly symmetrical face, over-sharpened eyelashes, waxy highlights, "
         "over-HDR, extreme bokeh, extra or fused fingers, extra limbs, floating or duplicated accessories, "
         "malformed background objects, text, watermark, logo, cartoon style")


def resolver_foto(foto, pedido, setups):
    """Aplica o setup de estúdio (da foto ou do pedido) nos campos que a foto não traz."""
    f = dict(foto)
    chave = f["setup"] if "setup" in f else pedido.get("setup")  # "setup": null desliga o do pedido
    if chave:
        if chave not in setups:
            sys.exit(f"ERRO: setup '{chave}' não existe. Opções: {', '.join(k for k in setups if not k.startswith('_'))}")
        st = setups[chave]
        f["cena"] = f"{st['cena']}; {f['cena']}" if f.get("cena") else st["cena"]
        f.setdefault("luz", st["luz"])
        f.setdefault("camera", st["camera"])
        f.setdefault("acabamento", st.get("acabamento"))
        f.setdefault("realismo", "estudio")
    if not f.get("cena"):
        sys.exit(f"ERRO: a foto '{f.get('id')}' precisa de 'cena' ou 'setup'")
    f.setdefault("realismo", pedido.get("realismo", "estudio"))
    if f["realismo"] not in REALISMO:
        sys.exit(f"ERRO: realismo '{f['realismo']}' inválido. Opções: {', '.join(REALISMO)}")
    return f


def resolver_composicao(foto, pedido, pasta):
    v = foto.get("ref_composicao", pedido.get("ref_composicao"))
    if not v:
        return []
    lista = v if isinstance(v, list) else [v]
    saida = []
    for item in lista[:2]:
        p = Path(item)
        if not p.exists() and pasta:
            p = pasta / item
        if not p.exists():
            sys.exit(f"ERRO: referência de composição não encontrada: {item}")
        saida.append(p)
    return saida


def montar_prompt(ident, foto, pedido, refs_sel, comp_sel=()):
    enq = foto.get("enquadramento", "meio_corpo")
    prop = foto.get("proporcao") or pedido.get("proporcao") or "4:5"
    r = ident.get("rosto", {})
    c = ident.get("corpo", {})
    n_id = len(refs_sel)
    linhas_img = []
    for i, (p, t) in enumerate(refs_sel, 1):
        extra = " — PRIMARY identity anchor" if i == 1 else ""
        linhas_img.append(f"Image {i}: identity reference — {DESCRICAO_TIPO.get(t, t)}{extra}")
    for j, _ in enumerate(comp_sel, n_id + 1):
        linhas_img.append(f"Image {j}: COMPOSITION reference — a real studio photo; use only its framing, pose, lighting and look")

    acabamento = foto.get("acabamento") or ""
    estilo = "photorealistic photograph, natural color grading, indistinguishable from a real photo"
    estilo = "; ".join(x for x in (pedido.get("estilo_global"), acabamento, estilo) if x)

    ids = "Image 1" if n_id == 1 else f"Images 1-{n_id}"
    partes = [
        "Use case: identity-preserve",
        f"Asset type: realistic photograph, {prop} aspect ratio",
        "",
        f"Input images ({ids} show the SAME real person and are identity references, not layouts to copy):",
        *linhas_img,
        "",
        "IDENTITY LOCK — highest priority, overrides every other instruction:",
        "- Recreate exactly the same person from the identity references. Same face, not a look-alike.",
        f"- Apparent age: {ident.get('idade_aparente', 'same as references')}.",
        f"- Copy facial structure from Image 1: {texto(r.get('formato'))}; eyes: {texto(r.get('olhos'))}; "
        f"eyebrows: {texto(r.get('sobrancelhas'))}; nose: {texto(r.get('nariz'))}; mouth: {texto(r.get('boca'))}; "
        f"teeth: {texto(r.get('dentes'), 'as in references')}; chin/jaw: {texto(r.get('queixo_maxilar'))}; ears: {texto(r.get('orelhas'), 'as in references')}.",
        f"- Skin: {texto(r.get('pele'))}. Facial marks: {texto(r.get('marcas_rosto'), 'none')}. Facial hair: {texto(r.get('pelos_faciais'), 'none')}.",
        f"- Hair: {texto(ident.get('cabelo'))}.",
        f"- Body: {texto(c.get('altura_aparente'))}, {texto(c.get('biotipo'))}, {texto(c.get('proporcoes'))}. Body marks: {texto(c.get('marcas_corpo'), 'none')}.",
        f"- Do not change: {texto(ident.get('nao_mudar'), 'face, skin tone, hair, body proportions')}.",
        "- Do not beautify, slim, de-age, smooth the skin, enlarge the eyes, or change ethnicity, age, or body type.",
        "- Moles and tattoos stay on the same side.",
    ]
    if comp_sel:
        partes += [
            "",
            f"COMPOSITION REFERENCE (Image {n_id + 1}{'-' + str(n_id + len(comp_sel)) if len(comp_sel) > 1 else ''}):",
            "- Real studio photo(s). Match their framing, camera angle and distance, pose, lighting setup and direction, "
            "light quality and contrast, backdrop, and color grading as closely as possible.",
            f"- IGNORE the face, hair, skin, body and identity of anyone in them: the person must be the one from {ids}.",
            "- Scene fields below refine or override the composition reference when they differ.",
        ]
    partes += [
        "",
        "SCENE (change only these):",
        f"Scene/backdrop: {foto['cena']}",
        f"Framing: {ENQUADRAMENTO.get(enq, enq)}",
        f"Pose/action: {foto.get('pose', 'match the composition reference' if comp_sel else 'natural relaxed pose suited to the scene, as directed by a photographer')}",
        f"Expression: {foto.get('expressao') or r.get('expressao_tipica') or 'natural expression from the references'}",
        f"Wardrobe: {foto.get('roupa', 'outfit that suits the scene')}",
    ]
    if foto.get("ajuste_visual"):
        partes.append(f"Requested styling change (only this): {foto['ajuste_visual']}")
    partes += [
        f"Lighting: {foto.get('luz', 'match the composition reference' if comp_sel else 'soft natural light suited to the scene')}",
        f"Camera: {foto.get('camera') or CAMERA.get(enq, CAMERA['meio_corpo'])}",
        f"Look: {estilo}",
        "",
        *REALISMO[foto.get("realismo", "estudio")],
        "",
        "Constraints: one person only; correct anatomy, five fingers per hand; face sharp and in focus; "
        "do not copy the background, clothes, or pose of the identity reference photos unless asked.",
        f"Avoid: {AVOID}.",
    ]
    if foto.get("correcao"):
        partes.append(f"Correction (fix this from the previous attempt): {foto['correcao']}")
    return "\n".join(partes)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pedido", type=Path)
    ap.add_argument("--refs", type=Path, default=Path("referencias"))
    ap.add_argument("--identidade", type=Path, help="padrão: <refs>/identidade.json")
    ap.add_argument("--composicao", type=Path, default=Path("composicao"),
                    help="pasta das fotos de estúdio reais usadas como referência de composição (padrão: composicao/)")
    ap.add_argument("--saida", type=Path, help="padrão: saida/<nome do pedido>")
    ap.add_argument("--somente-prompts", action="store_true", help="só escreve prompts.md, não gera imagens")
    ap.add_argument("--so", help="números das fotos a gerar, ex.: 1,3,4")
    a = ap.parse_args()

    pedido = json.loads(a.pedido.read_text(encoding="utf-8"))
    ident_path = a.identidade or a.refs / "identidade.json"
    if not ident_path.exists():
        sys.exit(f"ERRO: ficha de identidade não encontrada: {ident_path} (veja references/ficha-identidade.md)")
    ident = json.loads(ident_path.read_text(encoding="utf-8"))
    refs = carregar_refs(a.refs)
    setups = json.loads((AQUI.parent / "references" / "setups-estudio.json").read_text(encoding="utf-8"))

    nome = pedido.get("nome") or a.pedido.stem
    saida = a.saida or Path("saida") / nome
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "prompts").mkdir(exist_ok=True)
    so = {int(x) for x in a.so.split(",")} if a.so else None

    md = [f"# Prompts — {nome}\n",
          "Em cada foto: anexe as imagens na ordem listada (Imagem 1 primeiro) e cole o prompt.\n"]
    resultados = []
    for n, foto in enumerate(pedido["fotos"], 1):
        if so and n not in so:
            continue
        foto = resolver_foto(foto, pedido, setups)
        refs_sel = escolher_refs(refs, foto.get("enquadramento", "meio_corpo"), foto.get("refs"))
        comp_sel = resolver_composicao(foto, pedido, a.composicao)
        prompt = montar_prompt(ident, foto, pedido, refs_sel, comp_sel)
        base = f"{n:02d}_{foto['id']}"
        (saida / "prompts" / f"{base}.txt").write_text(prompt, encoding="utf-8")
        md.append(f"## {n:02d} — {foto['id']}\n")
        anexos = [p for p, _ in refs_sel] + list(comp_sel)
        md.append("Anexar, nesta ordem: " + ", ".join(f"`{p.name}`" for p in anexos) + "\n")
        md.append(f"```text\n{prompt}\n```\n")

        if a.somente_prompts:
            continue
        destino = saida / f"{base}.png"
        cmd = ["bash", str(AQUI / "gerar.sh"), "--prompt-file", str(saida / "prompts" / f"{base}.txt"), "--saida", str(destino)]
        for p in anexos:
            cmd += ["--ref", str(p)]
        print(f"[{n:02d}] gerando {foto['id']} ({len(refs_sel)} refs de identidade, {len(comp_sel)} de composição)...", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            print(f"     ok: {destino}")
            resultados.append((base, "ok"))
        else:
            print(f"     FALHOU: {r.stderr.strip()[-600:]}")
            resultados.append((base, "falhou"))

    nome_md = "prompts.md" if not so else f"prompts_{'-'.join(map(str, sorted(so)))}.md"
    (saida / nome_md).write_text("\n".join(md), encoding="utf-8")
    print(f"\nPrompts: {saida / nome_md}")
    if resultados:
        ok = sum(1 for _, s in resultados if s == "ok")
        print(f"Imagens: {ok}/{len(resultados)} geradas em {saida}")
        for b, s in resultados:
            if s != "ok":
                print(f"  - {b}: {s}")
        if ok < len(resultados):
            sys.exit(1)


if __name__ == "__main__":
    main()
