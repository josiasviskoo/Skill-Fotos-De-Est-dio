# Posições de referência (9 é o recomendado, não obrigatório)

A quantidade de fotos é livre. O conjunto de 9 abaixo é o mais comum porque cobre as variações de posição da cabeça (frente, 3/4 de cada lado, perfil, sorriso) e os lados do corpo. Pode mandar menos (mínimo prático: 3) ou mais (ex.: rosto olhando para cima/baixo, outro perfil, com e sem óculos). Quanto mais ângulos de cabeça, melhor o rosto trava.

Essas fotos ensinam ao gerador o rosto em vários ângulos (para travar os traços) e o corpo em vários lados (para travar as proporções). Conjunto recomendado (nomes sugeridos; extensão .jpg, .jpeg, .png ou .webp):

| # | Arquivo | O que mostra | Para que serve |
|---|---------|--------------|----------------|
| 1 | `01_rosto_frente` | Rosto de frente, expressão neutra, olhando para a câmera, do topo da cabeça aos ombros | Âncora principal da identidade. Vai em TODA geração |
| 2 | `02_rosto_34_esquerda` | Rosto virado ~45° para a esquerda da pessoa | Volume do nariz, maçãs do rosto, maxilar |
| 3 | `03_rosto_34_direita` | Rosto virado ~45° para a direita da pessoa | Assimetrias, pintas do outro lado |
| 4 | `04_rosto_perfil` | Perfil completo (90°) | Formato do nariz, queixo, testa, orelha |
| 5 | `05_rosto_sorrindo` | De frente, sorriso aberto mostrando dentes | Dentes, covinhas, como os olhos fecham ao sorrir |
| 6 | `06_meio_corpo` | Da cintura para cima, de frente, braços relaxados | Ombros, braços, tronco, pescoço |
| 7 | `07_corpo_frente` | Corpo inteiro de frente, da cabeça aos pés | Altura, proporção pernas/tronco, biotipo. Vai em toda foto de corpo |
| 8 | `08_corpo_lateral` | Corpo inteiro de lado | Postura, volume (barriga, peito, glúteos) |
| 9 | `09_corpo_costas` | Corpo inteiro de costas | Cabelo atrás, costas, tatuagens nas costas |

## Como fotografar (passe isto para quem vai tirar as fotos)

- **Luz:** luz natural de janela ou dia nublado, de frente para a pessoa. Sem sol duro, sem flash estourado, sem luz colorida.
- **Fundo:** parede lisa e clara.
- **Câmera:** na altura dos olhos para o rosto; na altura do umbigo para o corpo inteiro. Use a câmera traseira e lente 1x ou 2x (a 0,5x deforma o rosto). Nada de selfie com braço esticado.
- **Sem:** filtros, beleza/"embelezar", óculos escuros, boné, chapéu, máscara, cabelo cobrindo o rosto.
- **Roupa:** justa ou ajustada nas fotos de corpo (mostra a proporção real); roupa larga engana o gerador.
- **Resolução:** a original do celular; o rosto deve ocupar boa parte do quadro nas fotos 1–5.
- **Mesma época:** todas as fotos do mesmo dia (mesmo cabelo, barba, maquiagem).

## Validação (o agente faz)

Para cada foto, marque OK ou REFAZER com o motivo:

- [ ] Nítida (sem tremido, sem desfoque no rosto)
- [ ] Rosto bem iluminado, sem sombras fortes cortando o rosto
- [ ] Ângulo corresponde à posição
- [ ] Nada cobrindo o rosto
- [ ] É a mesma pessoa das outras fotos
- [ ] Sem filtro de beleza visível (pele lisa demais, olhos aumentados)

Mínimo recomendado: 1 rosto de frente + 1 rosto em ângulo (3/4 ou perfil) + 1 corpo inteiro. Com menos que isso a identidade não trava bem; avise o usuário, mas siga se ele quiser.

## Fotos extras ou com outros nomes

Qualquer foto a mais é bem-vinda. O `lote.py` classifica pelo nome do arquivo:

- contém `rosto` / `face` / `close` → rosto (`frente` no nome = âncora principal; `sorri` = sorriso; `perfil` = perfil)
- contém `meio` → meio corpo
- contém `costas` / `back` → costas
- contém `corpo` / `body` → corpo inteiro
- outro nome → extra (usada só se faltar referência daquele tipo)

Exemplos: `10_rosto_olhando_cima.jpg`, `11_rosto_perfil_direito.jpg`, `12_corpo_sentado.jpg`. Se as fotos vierem com nomes de câmera (`IMG_1234.jpg`), o agente olha cada uma e renomeia seguindo essas palavras.

## Quais referências vão em cada geração

O `scripts/lote.py` escolhe sozinho pelo enquadramento (máximo 5, a ordem importa: a Imagem 1 é a âncora). Com o conjunto de 9:

| Enquadramento | Referências (em ordem) |
|---|---|
| `close` (rosto/ombros) | 01, 02, 03, 05, 04 |
| `meio_corpo` | 01, 02, 03, 06, 07 |
| `corpo_inteiro` | 01, 07, 08, 02, 06 |
| `costas` | 01, 09, 07, 08 |

Se faltar algum, ele completa com as outras fotos do mesmo tipo (rosto ou corpo) e depois com as extras. Para forçar uma escolha, use `refs` na foto do pedido.
