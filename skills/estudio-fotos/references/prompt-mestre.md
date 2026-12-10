# Prompt mestre

O `scripts/lote.py` monta este prompt sozinho. Use este arquivo para entender, ajustar ou escrever um prompt à mão.

O prompt fica em inglês porque gpt-image, Gemini (Nano Banana) e Flux seguem instruções em inglês com mais precisão. O pedido do usuário pode vir em português: traduza a cena.

## Estrutura

```text
Use case: identity-preserve
Asset type: realistic photograph, <proporção> aspect ratio

Input images (all show the SAME real person; they are identity references, not layouts to copy):
Image 1: <posição> — PRIMARY identity anchor
Image 2: <posição>
...
Image N+1: COMPOSITION reference — a real studio photo (só se houver ref_composicao)

IDENTITY LOCK — highest priority, overrides every other instruction:
- Recreate exactly the same person from the input images. Same face, not a look-alike.
- Copy facial structure from Image 1: <formato>; eyes: <olhos>; eyebrows: <sobrancelhas>; nose: <nariz>; mouth: <boca>; chin/jaw: <queixo_maxilar>.
- Skin: <pele>. Marks: <marcas_rosto>. Facial hair: <pelos_faciais>.
- Hair: <cabelo>.
- Body: <altura>, <biotipo>, <proporcoes>. Marks: <marcas_corpo>.
- Do not change: <nao_mudar, separado por ;>.
- Do not beautify, slim, de-age, smooth the skin, enlarge the eyes, or change ethnicity, age, or body type.
- Moles and tattoos stay on the same side.

COMPOSITION REFERENCE (só se houver): match framing, angle, pose, lighting, backdrop and color grading of the real studio photo; IGNORE the face, hair, body and identity of anyone in it.

SCENE (change only these):
Scene/backdrop: <cena>
Framing: <enquadramento descrito>
Pose/action: <pose>
Expression: <expressão>
Wardrobe: <roupa>
Lighting: <luz>
Camera: <câmera>
Look: <estilo_global>; <acabamento do setup>; photorealistic photograph, indistinguishable from a real photo

REALISM (bloco do modo `realismo`: estudio | lifestyle | celular):
- catchlights matching the light modifier, real shadow falloff, contact shadow on the floor
- skin pores, fine vellus hair, slight redness, tiny blemishes; no smoothing
- hair flyaways; fabric wrinkles and drape; relaxed directed pose
- true depth of field, faint vignetting, fine sensor grain; neutral color, no HDR

Constraints: one person only; correct anatomy, five fingers per hand; face sharp and in focus; do not copy the background, clothes, or pose of the reference photos unless asked.
Avoid: different face, face drift, look-alike, CGI, 3D render, doll or porcelain skin, beauty-app face reshaping, huge eyes, perfectly symmetrical face, waxy highlights, over-HDR, extreme bokeh, extra or fused fingers, text, watermark, logo.
```

O texto exato fica em `scripts/lote.py` (fonte da verdade).

Por que funciona:

- **Imagens rotuladas por índice e papel** (padrão do `imagegen` do Codex e do guia do GPT-Image2-Skill): o modelo sabe que são referências de identidade, e não layouts para copiar.
- **Trava antes da cena**: o que vem primeiro pesa mais.
- **Ficha descritiva + fotos**: o texto segura o que as fotos sozinhas deixam escorregar (formato do nariz, pinta, lado da tatuagem).
- **"Do not beautify…"**: os geradores tendem a afinar o rosto, alisar a pele e rejuvenescer; a lista negativa barra esses vícios.
- **Luz descrita como fotógrafo + bloco de realismo + negativos de vícios de IA**: tiram o visual liso/plástico (ver `composicao.md`).
- **Uma imagem por chamada** e poucas referências (até 5): mais refs = mais confusão.

## Pedido JSON

`pedidos/<nome>.json`:

```json
{
  "nome": "ensaio-praia",
  "proporcao": "4:5",
  "estilo_global": "warm summer editorial, Kodak Portra 400 film look",
  "fotos": [
    {
      "id": "praia-caminhando",
      "cena": "empty beach at golden hour, wet sand reflecting the sky, gentle waves",
      "enquadramento": "corpo_inteiro",
      "pose": "walking toward the camera, mid-stride, one hand brushing hair back",
      "expressao": "relaxed natural smile, looking slightly off camera",
      "roupa": "white linen shirt, beige linen shorts, barefoot",
      "luz": "low warm sun from behind, soft rim light on the hair, fill from the sky",
      "camera": "85mm lens, f/2.0, eye-level, shallow depth of field"
    },
    {
      "id": "praia-retrato",
      "cena": "beach, blurred ocean behind",
      "enquadramento": "close",
      "pose": "head slightly tilted, looking into the lens",
      "roupa": "same white linen shirt",
      "luz": "golden hour side light, warm",
      "proporcao": "9:16"
    }
  ]
}
```

Campos por foto (só `id` e `cena` ou `setup` são obrigatórios; `setup`, `realismo`, `ref_composicao`, `proporcao` e `estilo_global` também podem ir no topo do pedido):

| Campo | Padrão se faltar |
|---|---|
| `cena` | — (obrigatório se não houver `setup`; com `setup`, é somada à cena dele) |
| `setup` | o do topo do pedido; chave de `setups-estudio.json`; `null` desliga |
| `realismo` | `estudio` (opções: `estudio`, `lifestyle`, `celular`) |
| `ref_composicao` | o do topo do pedido; arquivo(s) em `composicao/`, até 2 |
| `enquadramento` | `meio_corpo` (opções: `close`, `meio_corpo`, `corpo_inteiro`, `costas`) |
| `pose` | natural relaxed pose suited to the scene |
| `expressao` | the person's natural expression from the references (`expressao_tipica`) |
| `roupa` | outfit that suits the scene |
| `luz` | a do setup; senão soft natural light suited to the scene |
| `camera` | a do setup; senão por enquadramento: close 85mm f/2.8; meio corpo 70mm f/4; corpo inteiro 50mm f/5.6 |
| `proporcao` | a do pedido, senão `4:5` |
| `ajuste_visual` | — (ex.: "hair tied in a low bun", "light evening makeup") |
| `refs` | automático por enquadramento; ou lista manual, ex.: `["01","05"]` |
| `correcao` | — (linha extra para regerar corrigindo um traço) |

## Prompt curto (para ChatGPT/Gemini na conversa)

Quando o usuário vai colar à mão e o chat já tem as fotos anexadas, este formato compacto também funciona:

```text
Using the attached photos of the same person as strict identity reference (photo 1 is the main face reference), create a new realistic photo of exactly this person: <cena, pose, roupa, luz>. Keep the face 100% identical — same face shape, eyes, nose, lips, eyebrows, skin tone, moles and hairline — and the same body proportions. Do not beautify, slim, smooth or change age. Photorealistic, <proporção>, sharp face, real skin texture, no text.
```
