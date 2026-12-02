#!/usr/bin/env bash
# 读取 URL 并输出 Markdown。
#
# 默认从来源站点读取并在本地提取。安装 readability-lxml 和 html2text 时
# 优先使用正文提取，否则使用 Python 标准库。
#
# 仅在用户同意且 URL 公开时使用 --use-proxy。本地提取失败后，先尝试已配置的
# DeepSeek Fetch API，再尝试 defuddle.md 和 r.jina.ai。服务可能记录或缓存 URL。
# 认证、内部或其他敏感链接只走已授权的来源通道。
#
# 标准错误中的诊断：
#   [fetch] tier=<local|deepseek|defuddle|jina> status=<ok|fail|skip> reason="..."
#
# 用法：
#   fetch.sh <url> [proxy_url]
#   fetch.sh --use-proxy <url> [proxy_url]
set -euo pipefail

USE_PROXY=0
if [ "${1:-}" = "--use-proxy" ]; then
  USE_PROXY=1
  shift
fi

URL="${1:?用法：fetch.sh [--use-proxy] <url> [proxy_url]}"
PROXY="${2:-}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

LOCAL_ERR="$(mktemp)"
trap 'rm -f "$LOCAL_ERR"' EXIT

# shellcheck disable=SC2329,SC2317  # called indirectly via _with_retry / _try_once
_curl() {
  if [ -n "$PROXY" ]; then
    https_proxy="$PROXY" http_proxy="$PROXY" curl -sfL --connect-timeout 10 --max-time 30 "$@"
  else
    curl -sfL --connect-timeout 10 --max-time 30 "$@"
  fi
}

_has_content() {
  local content="$1"
  [ "$(printf '%s' "$content" | wc -l)" -gt 5 ] || return 1
  # Reject pages dominated by login walls, captchas, or bot challenges that
  # otherwise pass the line-count check. Add new markers here, not new branches.
  if printf '%s' "$content" | grep -qE "Don't miss what's happening|Sign in to continue|Please sign in|Log in to continue|请登录|登录后查看|机器人验证|人机验证|Just a moment\.\.\.|Checking your browser|requiring CAPTCHA" 2>/dev/null; then
    return 1
  fi
  return 0
}

_try_once() {
  local out
  out=$("$@" 2>/dev/null || true)
  if _has_content "$out"; then echo "$out"; return 0; fi
  return 1
}

_with_retry() {
  _try_once "$@" && return 0
  sleep 2
  _try_once "$@" && return 0
  return 1
}

# Tier 1: local extractor. Always tried first.
if OUT=$(python3 "$SCRIPT_DIR/fetch_local.py" "$URL" 2>"$LOCAL_ERR"); then
  cat "$LOCAL_ERR" >&2 2>/dev/null || true
  echo "$OUT"
  exit 0
fi
cat "$LOCAL_ERR" >&2 2>/dev/null || true

# Without --use-proxy, stop here. No third-party extraction service is used.
if [ "$USE_PROXY" -eq 0 ]; then
  echo "[fetch] status=fail reason=\"本地提取失败。若 URL 公开且用户同意，可用 --use-proxy 重试，URL 会发给所用的第三方服务\"" >&2
  exit 1
fi

# Tier 2: DeepSeek Fetch API, only when the user has a DEEPSEEK_API_KEY
# (third party, billed per request; user opted in via --use-proxy).
if [ -n "${DEEPSEEK_API_KEY:-}" ]; then
  if OUT=$(python3 "$SCRIPT_DIR/deepseek.py" fetch "$URL" 2>/dev/null) && _has_content "$OUT"; then
    echo "[fetch] tier=deepseek status=ok" >&2
    echo "$OUT"
    exit 0
  fi
  echo "[fetch] tier=deepseek status=fail reason=\"empty, error, or paywall-like response\"" >&2
fi

# Tier 3: defuddle.md (third party; user opted in via --use-proxy).
if OUT=$(_with_retry _curl "https://defuddle.md/$URL"); then
  echo "[fetch] tier=defuddle status=ok" >&2
  echo "$OUT"
  exit 0
fi
echo "[fetch] tier=defuddle status=fail reason=\"empty or paywall-like response\"" >&2

# Tier 4: r.jina.ai (third party; user opted in via --use-proxy).
if OUT=$(_with_retry _curl "https://r.jina.ai/$URL"); then
  echo "[fetch] tier=jina status=ok" >&2
  echo "$OUT"
  exit 0
fi
echo "[fetch] tier=jina status=fail reason=\"empty or paywall-like response\"" >&2

echo "[fetch] status=fail reason=\"every tier failed for $URL\"" >&2
exit 1
