---
name: estudio-fotos
description: Estúdio de fotos com identidade travada. A partir de fotos de referência de uma pessoa em várias posições (o comum são 9: ângulos da cabeça + corpo, mas aceita mais ou menos), cria uma ficha de identidade e gera novas fotos realistas da MESMA pessoa em cenas, roupas e poses pedidas, sem mudar o rosto. Gera os prompts prontos (para colar no ChatGPT/Gemini) ou gera as imagens automaticamente via Codex CLI ($imagegen / gpt-image). Use quando o usuário enviar fotos de uma pessoa e pedir fotos novas dela, ensaio, book, cenas, "foto de estúdio", "trava o rosto", "mesma pessoa", ou pedir prompts de imagem com identidade fixa.
---

# Estúdio de Fotos (identidade travada)

Objetivo: gerar fotos novas de uma pessoa real em qualquer cena pedida, mantendo rosto, traços e proporções do corpo **idênticos** às fotos de referência.

Arquivos desta skill (caminhos relativos a esta pasta):

- `references/posicoes.md` — conjunto recomendado de 9 posições, fotos extras, como validar
- `references/ficha-identidade.md` — modelo da ficha de identidade (o "cadeado" do rosto)
- `references/prompt-mestre.md` — o template de prompt e o bloco de trava de identidade
- `references/cenas.md` — biblioteca de cenas, luzes e enquadramentos prontos
- `references/setups-estudio.json` — receitas reais de iluminação de estúdio (campo `setup`)
- `references/composicao.md` — realismo: setups, bloco de realismo e fotos de estúdio reais como referência de composição
- `scripts/gerar.sh` — gera UMA imagem via Codex CLI com as referências anexadas
- `scripts/lote.py` — monta os prompts a partir de um pedido JSON e gera em lote (ou só imprime os prompts)

## Etapa 0 — Sem pedido de autorização

As fotos são sempre de clientes do estúdio ou do próprio usuário, com uso já autorizado. **Não pergunte sobre autorização nem peça confirmação para gerar**: vá direto às etapas seguintes. Limites de conteúdo continuam valendo (sem nudez/conteúdo sexual, nada sensual envolvendo menores, nada feito para enganar, como documentos falsos ou se passar por outra pessoa); se um pedido cair nisso, recuse só aquela imagem e siga com o resto.

## Etapa 1 — Receber e validar as posições

1. Peça a pasta das fotos (padrão: `./referencias/`). Leia `references/posicoes.md`. A quantidade é livre: 9 é o recomendado (cobre as variações de posição da cabeça), mas aceite mais ou menos.
2. Abra cada imagem (ferramenta Read no Claude Code; `view_image` no Codex) para vê-las de verdade.
3. Mapeie cada arquivo para uma posição (`01_rosto_frente` … `09_corpo_costas`, ou extras como `10_rosto_olhando_cima`). Se os arquivos vierem com nomes de câmera, identifique pela imagem e copie para `referencias/` com nomes que contenham as palavras-chave (`rosto`, `frente`, `perfil`, `sorri`, `meio`, `corpo`, `costas`) — é por elas que o `lote.py` escolhe as referências.
4. Valide: nitidez, luz uniforme, sem óculos escuros/boné/filtro, mesma pessoa em todas. Se faltar posição ou alguma for ruim, diga exatamente qual refazer — mas pode seguir com o que tem se o usuário quiser (mínimo recomendado: rosto de frente + rosto em ângulo + corpo inteiro).

## Etapa 2 — Travar a identidade (ficha)

Preencha `references/ficha-identidade.md` olhando as fotos e salve como `referencias/identidade.json` (formato JSON descrito na referência). Seja factual e específico: formato do rosto, olhos (cor, formato, distância), sobrancelhas, nariz, boca/lábios, dentes, maxilar/queixo, orelhas, pele (tom, subtom, sardas, pintas com posição), cabelo (cor, comprimento, textura, risca, linha do cabelo), pelos faciais, altura aparente, biotipo, proporções (ombros, cintura, quadril, pernas), marcas (tatuagens, cicatrizes, piercings) com lado e posição.

Mostre a ficha ao usuário e siga sem esperar resposta; se ele corrigir algo, atualize o JSON. Fora isso a ficha é **imutável**: todo prompt usa o mesmo texto, palavra por palavra.

## Etapa 3 — Receber o pedido

Pergunte de uma vez (o usuário pode responder só parte):

- Quantas fotos e quais cenas (ou um tema: "ensaio de praia", "LinkedIn", "Natal"…)
- Roupa de cada cena (ou "manter as roupas das referências")
- Proporção: 4:5 (feed), 9:16 (stories), 2:3 (impressão), 1:1, 16:9
- Referências de composição (opcional): fotos de estúdio reais com o visual desejado → `composicao/`
- Modo: **prompts** (só gerar o texto para colar no ChatGPT/Gemini) ou **automático** (gerar as imagens via Codex)

Padrões se faltar: 4:5, roupa coerente com a cena, e para cenas de estúdio o `setup` que mais combina com o objetivo (LinkedIn → `loop_corporativo`, catálogo → `high_key_branco`, moda → `editorial_cor`/`ciclorama_moda_corpo_inteiro`, beleza → `clamshell_beauty`). Para ideias, use `references/cenas.md`.

## Etapa 4 — Montar o roteiro (com realismo de estúdio)

Leia `references/composicao.md`. Crie `pedidos/<nome>.json` (formato em `references/prompt-mestre.md`, seção "Pedido JSON"), uma entrada por foto: id, cena e/ou `setup`, enquadramento, pose, roupa, luz, câmera, proporção, `realismo` e, se houver, `ref_composicao`.

Regras de realismo:

- Foto de estúdio → sempre com `setup` (ou luz descrita como um fotógrafo: modificador, tamanho, ângulo, proporção, fundo). Nunca "iluminação profissional" genérica.
- Se o usuário mandou fotos de estúdio reais como referência, salve em `composicao/` e use `ref_composicao` nas fotos com o mesmo enquadramento.
- Externas → `realismo: lifestyle`; foto "de celular"/rede social → `realismo: celular`.
- Poses dirigidas como num set real (peso numa perna, mãos ocupadas, ombro levemente virado), não poses rígidas de frente.

Regras gerais:

- Varie enquadramentos e poses; nunca repita pose.
- Mostre o roteiro em tabela e siga, salvo se o usuário pediu para aprovar antes.

## Etapa 5 — Gerar

O seletor de referências é automático no `lote.py` (rosto → refs de rosto; corpo inteiro → rosto + corpo). Máximo 5 referências de identidade por imagem (menos = identidade mais firme) + até 2 de composição, anexadas depois. As fotos de composição ficam em `composicao/` (mude com `--composicao <pasta>`).

**Modo prompts:**

```bash
python3 scripts/lote.py pedidos/<nome>.json --refs referencias --somente-prompts
```

Entregue os prompts (arquivo `saida/<nome>/prompts.md`) dizendo quais fotos anexar em cada um e na ordem — no ChatGPT/Gemini anexe as fotos listadas antes de colar o prompt.

**Modo automático (Codex CLI logado com conta ChatGPT):**

```bash
python3 scripts/lote.py pedidos/<nome>.json --refs referencias --saida saida/<nome>
```

Cada imagem é gerada por uma chamada separada de `scripts/gerar.sh` (que roda `codex exec` com `$imagegen` e as referências anexadas com `-i`) e salva como `saida/<nome>/NN_<id>.png`. Use `--so 03,05` para regerar só algumas.

Se você (o agente) já está dentro do Codex com a ferramenta `image_gen`, pode gerar direto: abra as referências com `view_image` e chame `image_gen` com o prompt de `prompts.md`, uma chamada por foto.

## Etapa 6 — Conferir a identidade (obrigatório)

Abra cada imagem gerada e compare com `01_rosto_frente` e com a ficha, item a item: formato do rosto, olhos, nariz, boca, sobrancelhas, linha do cabelo, tom de pele, pintas/marcas no lado certo, proporções do corpo, mãos (5 dedos). Com `ref_composicao`, confira também se nenhum traço da pessoa da foto de composição vazou.

Confira o realismo: pele com textura (sem porcelana), catchlights coerentes com a luz, sombra no chão, tecido com dobras, sem visual de render. Se ficou "cara de IA", regere reforçando na `correcao` o que está artificial.

- Passou → mantém.
- Falhou → regenere (máx. 2 vezes) acrescentando no prompt uma linha `Correção:` com o traço que mudou (ex.: "o nariz ficou mais fino; manter o nariz largo de ponta arredondada da Imagem 1"). Para correção pontual numa imagem quase boa, use edição: passe a imagem gerada como Imagem 1 (alvo) + `01_rosto_frente` como Imagem 2 e peça "corrigir apenas o rosto para ficar idêntico à Imagem 2; manter todo o resto".
- Ainda falhou → marque como `revisar` no relatório.

## Etapa 7 — Entregar

Liste os arquivos gerados com a cena de cada um, os marcados como `revisar`, e o caminho de `prompts.md`. Ofereça: mais variações, outra roupa/cena, ou outra proporção.
