# Estúdio de Fotos — identidade travada

Skill para **Claude Code** (e compatível com **Codex**) que pega fotos de referência de uma pessoa e gera **fotos novas da mesma pessoa** em qualquer cena que você pedir — praia, estúdio, LinkedIn, Natal, rua à noite… — **sem mudar o rosto**.

Ela pode:

1. **Só escrever os prompts**: você cola no ChatGPT, Gemini (Nano Banana) ou outro gerador, anexando as fotos indicadas.
2. **Gerar tudo automático**: chama o Codex CLI (`$imagegen`, modelo gpt-image da sua conta ChatGPT) foto por foto e salva os PNGs numa pasta.

---

## 1. Envie as fotos de referência (posições)

O gerador só mantém o rosto se "conhecer" a pessoa por vários ângulos. Por isso você **envia a pessoa em várias posições**: as do rosto travam os traços; as do corpo travam as proporções (altura, ombros, cintura, pernas).

**O mais comum são 9 fotos**, porque cobrem as variações de posição da cabeça e os lados do corpo. Não é obrigatório: pode mandar menos (mínimo recomendado: 3) ou mais (ex.: rosto olhando para cima, outro perfil).

| # | Nome do arquivo | Posição |
|---|---|---|
| 1 | `01_rosto_frente.jpg` | Rosto de frente, expressão neutra (**a mais importante**) |
| 2 | `02_rosto_34_esquerda.jpg` | Rosto virado ~45° para a esquerda |
| 3 | `03_rosto_34_direita.jpg` | Rosto virado ~45° para a direita |
| 4 | `04_rosto_perfil.jpg` | Perfil (90°) |
| 5 | `05_rosto_sorrindo.jpg` | De frente, sorrindo com dentes |
| 6 | `06_meio_corpo.jpg` | Da cintura para cima, de frente |
| 7 | `07_corpo_frente.jpg` | Corpo inteiro de frente |
| 8 | `08_corpo_lateral.jpg` | Corpo inteiro de lado |
| 9 | `09_corpo_costas.jpg` | Corpo inteiro de costas |

Fotos extras: dê nomes com as palavras `rosto`, `frente`, `perfil`, `sorri`, `meio`, `corpo`, `costas` (ex.: `10_rosto_olhando_cima.jpg`). Se mandar com o nome da câmera (`IMG_1234.jpg`), o agente olha cada foto e renomeia.

**Dicas para as fotos saírem boas:** luz de janela de frente, parede lisa, câmera traseira em 1x ou 2x (nunca 0,5x nem selfie de braço esticado), sem filtro de beleza, sem óculos escuros/boné, roupa ajustada nas fotos de corpo, todas do mesmo dia. Detalhes em [`skills/estudio-fotos/references/posicoes.md`](skills/estudio-fotos/references/posicoes.md).

Coloque as fotos numa pasta `referencias/` no projeto onde você vai usar a skill.

> A skill parte do princípio de que as fotos são de clientes ou pessoais, com uso autorizado, e **não pede confirmação** antes de gerar. Ela só não gera nudez nem imagens feitas para enganar ou se passar por alguém.

## 2. Como o rosto é travado

Três camadas, juntas, em toda geração:

1. **Ficha de identidade** (`referencias/identidade.json`): o agente olha as fotos e descreve o rosto de forma objetiva — formato, olhos, nariz, boca, sobrancelhas, pele, pintas (e de que lado), cabelo, corpo, tatuagens — mais uma lista "não mudar". Ela aparece para você conferir (sem travar o fluxo) e vai **palavra por palavra** em todos os prompts.
2. **Referências escolhidas por enquadramento**: até 5 fotos por geração, com `01_rosto_frente` sempre como Imagem 1 (âncora). Close usa os ângulos do rosto; corpo inteiro usa rosto + corpo. Menos referências = identidade mais firme.
3. **Bloco IDENTITY LOCK** no prompt, antes da cena: "mesma pessoa, não parecida", proibido embelezar/afinar/rejuvenescer/alisar a pele, pintas e tatuagens do mesmo lado, textura real de pele.

Depois de gerar, o agente **compara cada foto com as referências** e regera (até 2x) as que fugiram, dizendo no prompt o traço que mudou.

## 3. Realismo de estúdio

Para as fotos parecerem saídas de um estúdio de verdade, e não de IA:

- **Setups de estúdio reais** (`"setup": "loop_corporativo"` no pedido): 12 receitas de iluminação descritas como um fotógrafo monta o set, com modificador, tamanho, ângulo, proporção de luz, fundo e câmera. Exemplos: high key branco, Rembrandt em fundo pintado, low key, clamshell de beleza, butterfly, headshot corporativo, editorial com papel colorido, ciclorama de moda, estúdio de luz natural, P&B e gelatina colorida. Lista em [`references/composicao.md`](skills/estudio-fotos/references/composicao.md).
- **Bloco de realismo** em todo prompt: catchlights com o formato da luz, sombra no chão, poros e pelinhos, fios soltos, dobras no tecido, profundidade de campo real e grão fino. Mais negativos contra o visual de IA: pele de porcelana, olhos grandes, simetria perfeita, HDR. Três modos: `estudio`, `lifestyle` e `celular`.
- **Fotos de estúdio reais como referência de composição**: coloque em `composicao/` fotos de fotógrafos com o visual que você quer e use `"ref_composicao": "arquivo.jpg"`. O gerador copia o enquadramento, a pose, a luz, o fundo e a cor, mas não a pessoa da foto. Dicas de como escolher estão em `composicao.md`.

Exemplo completo: [`exemplos/pedido-estudio.json`](skills/estudio-fotos/exemplos/pedido-estudio.json).

## 4. Faça o pedido

Fale normalmente com o Claude Code:

> "Usa a skill estudio-fotos. As fotos estão em `referencias/`. Quero 6 fotos: 3 na praia ao pôr do sol com camisa de linho branca, 2 em estúdio fundo cinza estilo LinkedIn e 1 na rua à noite com neon. Formato 4:5. Gera automático."

O agente monta um roteiro em `pedidos/<nome>.json` (cena, enquadramento, pose, roupa, luz, câmera de cada foto), mostra para você e gera. Exemplo de pedido: [`skills/estudio-fotos/exemplos/pedido-exemplo.json`](skills/estudio-fotos/exemplos/pedido-exemplo.json). Ideias de cenas: [`references/cenas.md`](skills/estudio-fotos/references/cenas.md).

### Rodar os scripts direto (sem o agente)

```bash
S=skills/estudio-fotos/scripts   # ou o caminho onde a skill foi instalada

# só os prompts (para colar no ChatGPT/Gemini)
python3 $S/lote.py pedidos/ensaio.json --refs referencias --somente-prompts
#   → saida/ensaio/prompts.md  (cada prompt diz quais fotos anexar e em que ordem)

# automático via Codex
python3 $S/lote.py pedidos/ensaio.json --refs referencias
#   → saida/ensaio/01_praia-caminhando.png, 02_..., ...

# regerar só algumas
python3 $S/lote.py pedidos/ensaio.json --refs referencias --so 2,5

# uma imagem avulsa
bash $S/gerar.sh --prompt-file meu_prompt.txt --saida saida/teste.png \
  --ref referencias/01_rosto_frente.jpg --ref referencias/07_corpo_frente.jpg
```

Para corrigir um traço, coloque `"correcao": "o nariz ficou fino; manter nariz largo de ponta arredondada"` na foto do pedido e rode com `--so`.

## 5. Instalação

Requisitos: Python 3 (só biblioteca padrão). Para o modo automático: [Codex CLI](https://github.com/openai/codex) instalado e logado (`npm i -g @openai/codex` e `codex login` com sua conta ChatGPT). Não precisa de `OPENAI_API_KEY`; usa a cota da sua assinatura.

**Claude Code (como plugin):**

```
/plugin marketplace add josiasviskoo/Skill-Fotos-De-Est-dio
/plugin install estudio-fotos@estudio-fotos
```

**Claude Code (como skill local):**

```bash
cp -r skills/estudio-fotos ~/.claude/skills/
```

**Codex:**

```bash
cp -r skills/estudio-fotos ~/.codex/skills/
```

Dentro do Codex a skill pode usar a ferramenta `image_gen` direto (sem o script).

## Estrutura

```
skills/estudio-fotos/
├── SKILL.md                      # o fluxo que o agente segue (7 etapas)
├── references/
│   ├── posicoes.md               # as posições, dicas de foto, validação, seleção de refs
│   ├── ficha-identidade.md       # como escrever a ficha que trava o rosto
│   ├── prompt-mestre.md          # template do prompt + formato do pedido JSON
│   ├── cenas.md                  # biblioteca de cenas, luzes, poses, câmeras
│   ├── setups-estudio.json       # 12 receitas reais de iluminação de estúdio
│   └── composicao.md             # realismo: setups, modos e referências de composição
├── scripts/
│   ├── lote.py                   # pedido JSON → prompts → (opcional) imagens
│   └── gerar.sh                  # 1 imagem via codex exec + $imagegen
└── exemplos/
    ├── identidade-exemplo.json
    ├── pedido-exemplo.json
    └── pedido-estudio.json
```

## Créditos e referências

Construída a partir das melhores práticas destas skills do GitHub:

- [openai/codex — skill `imagegen`](https://github.com/openai/codex) (vem com o Codex): taxonomia `identity-preserve`, imagens rotuladas por índice e papel, uma chamada por imagem.
- [wuyoscar/GPT-Image2-Skill](https://github.com/wuyoscar/GPT-Image2-Skill): guia de prompt do gpt-image (contexto de câmera para fotorrealismo, invariantes repetidas a cada iteração, negativos para vícios do modelo) e as diretrizes de realismo da galeria de fotografia (No. 67, de [LunarXuan/natural-sns-portrait](https://github.com/LunarXuan/natural-sns-portrait)) e de retrato de estúdio editorial (No. 135).
- [yazelin/codex-imagegen-skill](https://github.com/yazelin/codex-imagegen-skill) e [justinwilliames/claude-codex-imagegen-skill](https://github.com/justinwilliames/claude-codex-imagegen-skill) (MIT): padrão de chamar `codex exec` com `-i` e recuperar o PNG de `~/.codex/generated_images/`.
- [ShinChven/nano-banana-skills](https://github.com/ShinChven/nano-banana-skills): ideia de folha de referência (rosto + frente + costas) para consistência de personagem.

`referencias/`, `composicao/`, `saida/`, `pedidos/` e imagens estão no `.gitignore` para nunca subir fotos reais para o repositório.
