# Ficha de identidade (o "cadeado" do rosto)

A ficha descreve a pessoa em palavras. Ela entra igual, palavra por palavra, em todos os prompts, junto com as fotos. Fotos + ficha juntas travam a identidade muito melhor do que só fotos.

## Regras para escrever

- Descreva só o que se vê nas fotos. Nada de "bonito(a)", "atraente", "perfeito".
- Seja específico e comparativo: "nariz largo com ponta arredondada", não "nariz normal".
- Sempre diga o lado das marcas, do ponto de vista **da pessoa** ("pinta na bochecha esquerda da pessoa").
- Inclua as imperfeições: são elas que fazem o rosto ser reconhecível (assimetria, sardas, olheiras, linhas de expressão, dente levemente torto).
- Escreva os campos em inglês no JSON (os geradores seguem melhor), e mostre ao usuário em português.

## Formato: `referencias/identidade.json`

```json
{
  "nome_referencia": "Pessoa A",
  "idade_aparente": "early 30s",
  "rosto": {
    "formato": "oval face, slightly wider at the cheekbones, soft rounded jawline",
    "olhos": "dark brown almond-shaped eyes, medium spacing, slightly hooded upper lids",
    "sobrancelhas": "thick dark brown straight eyebrows with a slight arch at the outer third",
    "nariz": "medium-width nose, straight bridge, rounded tip",
    "boca": "full lower lip, thinner upper lip with defined cupid's bow, natural pink-brown tone",
    "dentes": "straight white teeth, slightly larger front incisors",
    "queixo_maxilar": "small rounded chin, soft jaw angle",
    "orelhas": "medium ears, close to the head",
    "pele": "medium olive skin, warm undertone, light freckles across the nose, visible pores",
    "marcas_rosto": "small mole on the person's left cheek below the eye",
    "pelos_faciais": "none",
    "expressao_tipica": "calm, subtle closed-mouth smile"
  },
  "cabelo": "dark brown wavy hair, shoulder length, middle part, natural volume, baby hairs at the hairline",
  "corpo": {
    "altura_aparente": "average height, around 1.68 m",
    "biotipo": "slim athletic build",
    "proporcoes": "narrow shoulders, defined waist, long legs relative to torso",
    "marcas_corpo": "small tattoo of a line-art flower on the inner right forearm"
  },
  "nao_mudar": [
    "face shape and jawline",
    "eye shape and color",
    "nose shape and width",
    "lip shape",
    "eyebrow shape",
    "skin tone and freckles",
    "mole on left cheek",
    "hairline and hair color",
    "body proportions and build"
  ]
}
```

O campo `nao_mudar` vira a lista de travas do prompt. Mantenha de 6 a 12 itens, os mais característicos dessa pessoa.

## Se o usuário quiser mudar algo de propósito

Mudanças pedidas (cabelo preso, maquiagem, barba feita, cor de cabelo para um ensaio) entram no campo `roupa` ou num campo `ajuste_visual` da cena, nunca na ficha. A ficha continua descrevendo a pessoa real.
