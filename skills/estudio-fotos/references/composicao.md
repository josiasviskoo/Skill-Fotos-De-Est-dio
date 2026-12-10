# Realismo de estúdio: setups e referências de composição

Duas ferramentas para as fotos parecerem saídas de um estúdio de verdade, e não de IA.

## 1. Setups de estúdio (`references/setups-estudio.json`)

São receitas de iluminação reais, com modificador, posição, proporção de luz, fundo e câmera, como um fotógrafo montaria no set. Descrever a luz como um fotógrafo descreve ("octabox de 120 cm a 35°, rebatedor branco, 1:2") dá ao gerador física de luz coerente: sombras, catchlights nos olhos e queda de luz críveis. Descrições vagas ("iluminação profissional") produzem o visual liso de IA.

| Chave | Uso |
|---|---|
| `high_key_branco` | Fundo branco infinito, catálogo, e-commerce |
| `cinza_rembrandt` | Retrato clássico, fundo de tecido pintado |
| `low_key_preto` | Dramático, fundo preto |
| `clamshell_beauty` | Close de beleza, maquiagem, pele |
| `butterfly_paramount` | Glamour clássico |
| `loop_corporativo` | Headshot LinkedIn/corporativo |
| `split_dramatico` | Meio rosto na sombra |
| `editorial_cor` | Moda com fundo de papel colorido (diga a cor em `cena`) |
| `ciclorama_moda_corpo_inteiro` | Lookbook, corpo inteiro |
| `janela_estudio_natural` | Estúdio de luz natural |
| `preto_e_branco_classico` | Retrato P&B |
| `gel_colorido` | Criativo com gelatinas coloridas |

No pedido: `"setup": "loop_corporativo"` no topo (vale para todas as fotos) ou em cada foto. Campos da foto (`luz`, `camera`) têm prioridade; `cena` da foto é somada à do setup (ex.: a cor do fundo). `"setup": null` numa foto desliga o setup do pedido (ex.: uma foto externa no meio de um ensaio de estúdio).

## 2. Bloco de realismo (`realismo`)

Todo prompt recebe um bloco que descreve como uma foto real se parece: catchlights com o formato do modificador, sombra de contato no chão, poros, pelinhos, vermelhidão leve, fios soltos no cabelo, rugas no tecido, profundidade de campo da abertura informada, grão fino do sensor, cor neutra. Também recebe uma lista de negativos contra os vícios de IA (pele de porcelana, olhos grandes, simetria perfeita, HDR, bokeh exagerado). Baseado nas diretrizes de realismo do GPT-Image2-Skill.

| Valor | Quando |
|---|---|
| `estudio` (padrão) | Sessão de estúdio com flash, levemente tratada |
| `lifestyle` | Externa/local, foto espontânea de fotógrafo |
| `celular` | Parece foto de celular para rede social |

## 3. Referências de composição (fotos de estúdio reais)

O mais eficaz para o realismo: anexar uma **foto de estúdio real** que tenha o visual desejado. O gerador copia dela enquadramento, ângulo, pose, montagem de luz, fundo e tratamento de cor, mas não a pessoa.

Como usar:

1. Coloque as fotos em `composicao/` (separada de `referencias/`).
2. No pedido: `"ref_composicao": "editorial_laranja.jpg"` na foto (ou no topo, para todas). Aceita lista com até 2.
3. O `lote.py` anexa a foto depois das referências de identidade, rotulada como "COMPOSITION reference", e manda ignorar o rosto, o cabelo e o corpo de quem aparece nela.

Como escolher boas referências:

- **Uma pessoa só**, com o mesmo enquadramento que você quer (close para close, corpo inteiro para corpo inteiro).
- **Foto real de fotógrafo** (portfólio, Behance, Pinterest de estúdios), não imagem de IA nem anúncio super retocado: o gerador copia também o nível de retoque.
- **Luz legível**: dá para ver de onde vem a luz (sombras e catchlights claros).
- **Pessoa parecida em biotipo**, de preferência: reduz o risco de o gerador "puxar" o corpo da referência. Se a pessoa for muito diferente (cabelo, tom de pele), a chance de vazar traços aumenta; nesse caso prefira uma referência em que o rosto apareça pouco (de lado, de costas, ao longe) ou use só o setup em texto.
- Use as referências só para orientar a composição, sem reproduzir o trabalho de um fotógrafo como se fosse seu.

Depois de gerar com referência de composição, confira com atenção redobrada se o rosto continua o da Imagem 1 (Etapa 6 do SKILL.md). Se vazou algum traço da referência, regere com `correcao` apontando o traço, ou troque a referência.
