#!/usr/bin/env bash
# gerar.sh — gera UMA imagem pelo Codex CLI ($imagegen, ferramenta nativa image_gen / gpt-image),
# com imagens de referência anexadas, e copia o PNG para o caminho de saída.
#
# Usa a cota da sua conta ChatGPT logada no Codex (codex login). Não precisa de OPENAI_API_KEY.
# Adaptado das ideias de yazelin/codex-imagegen-skill e justinwilliames/claude-codex-imagegen-skill (MIT).
#
# Uso:
#   gerar.sh --prompt-file prompt.txt --saida saida/01.png [--ref ref1.jpg --ref ref2.jpg ...]
#   gerar.sh --prompt "texto" --saida saida/01.png --ref referencias/01_rosto_frente.jpg
#
# Variáveis opcionais: CODEX_BIN, CODEX_IMAGE_MODEL, CODEX_IMAGE_TIMEOUT (segundos, padrão 600).

set -euo pipefail

PROMPT=""
PROMPT_FILE=""
SAIDA=""
REFS=()

uso() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-1}"; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --prompt) PROMPT="$2"; shift 2 ;;
    --prompt-file) PROMPT_FILE="$2"; shift 2 ;;
    --saida) SAIDA="$2"; shift 2 ;;
    --ref) REFS+=("$2"); shift 2 ;;
    -h|--help) uso 0 ;;
    *) echo "Opção desconhecida: $1" >&2; uso 1 ;;
  esac
done

[[ -n "$PROMPT_FILE" ]] && PROMPT="$(cat "$PROMPT_FILE")"
[[ -z "$PROMPT" || -z "$SAIDA" ]] && uso 1
(( ${#REFS[@]} > 16 )) && { echo "ERRO: máximo de 16 referências (limite do gpt-image)." >&2; exit 1; }

CODEX_BIN="${CODEX_BIN:-$(command -v codex || true)}"
[[ -x "$CODEX_BIN" ]] || { echo "ERRO: Codex CLI não encontrado. Instale (npm i -g @openai/codex) e rode 'codex login'." >&2; exit 1; }

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
IMG_DIR="$CODEX_HOME/generated_images"
mkdir -p "$IMG_DIR"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
MARCA="$TMP/marca"; touch "$MARCA"; sleep 1

CMD=("$CODEX_BIN" exec --skip-git-repo-check -s read-only -c 'approval_policy="never"')
[[ -n "${CODEX_IMAGE_MODEL:-}" ]] && CMD+=(-m "$CODEX_IMAGE_MODEL")
for r in "${REFS[@]}"; do
  [[ -f "$r" ]] || { echo "ERRO: referência não encontrada: $r" >&2; exit 1; }
  CMD+=(-i "$(realpath "$r")")
done

INSTRUCAO="\$imagegen Generate exactly ONE image with the built-in image_gen tool using any attached images as identity references, following the spec below exactly. Do not ask questions, do not write files, do not run shell commands. After generating, reply only with DONE.

$PROMPT"

CMD+=(-- "$INSTRUCAO")

if ! timeout "${CODEX_IMAGE_TIMEOUT:-600}" "${CMD[@]}" </dev/null >"$TMP/out.log" 2>&1; then
  echo "ERRO: o Codex falhou. Últimas linhas do log:" >&2
  tail -n 25 "$TMP/out.log" >&2
  exit 1
fi

# 1) pela sessão; 2) pelo arquivo mais novo criado depois da marca
SESSAO="$(grep -m1 -oE 'session id: [0-9a-f-]+' "$TMP/out.log" | awk '{print $3}' || true)"
ARQ=""
if [[ -n "$SESSAO" && -d "$IMG_DIR/$SESSAO" ]]; then
  ARQ="$(ls -t "$IMG_DIR/$SESSAO"/*.png 2>/dev/null | head -n1 || true)"
fi
if [[ -z "$ARQ" ]]; then
  ARQ="$(find "$IMG_DIR" -type f \( -name '*.png' -o -name '*.webp' -o -name '*.jpg' \) -newer "$MARCA" -printf '%T@ %p\n' 2>/dev/null | sort -nr | head -n1 | cut -d' ' -f2- || true)"
fi
if [[ -z "$ARQ" || ! -f "$ARQ" ]]; then
  echo "ERRO: nenhuma imagem gerada encontrada em $IMG_DIR. Resposta do Codex:" >&2
  tail -n 25 "$TMP/out.log" >&2
  exit 1
fi

mkdir -p "$(dirname "$SAIDA")"
cp "$ARQ" "$SAIDA"
realpath "$SAIDA"
