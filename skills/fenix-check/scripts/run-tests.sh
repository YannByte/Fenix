#!/usr/bin/env bash
# 从项目根目录运行。--detect-only 仅输出候选命令。
set -euo pipefail

case "${1:-}" in
  ""|--detect-only) ;;
  *) echo "用法：bash run-tests.sh [--detect-only]" >&2; exit 2 ;;
esac
if [ "$#" -gt 1 ]; then
  echo "用法：bash run-tests.sh [--detect-only]" >&2
  exit 2
fi
mode="${1:-}"

run_step() {
  if [ "$mode" = "--detect-only" ]; then
    printf '%s\n' "$*"
  else
    "$@"
  fi
}

if [ -f Cargo.toml ]; then
  run_step cargo check
  run_step cargo test
elif [ -f tsconfig.json ]; then
  run_step npx tsc --noEmit
  run_step npm test
elif [ -f package.json ] && grep -q '"test"' package.json; then
  run_step npm test
elif [ -f Makefile ] && grep -q '^test:' Makefile; then
  run_step make test
elif [ -f pytest.ini ] || [ -f pyproject.toml ] || find . -maxdepth 2 -name "test_*.py" | grep -q .; then
  run_step pytest
else
  echo "(no test command detected) 请先核对项目文档、清单和 CI 中约定的验证入口。"
  exit 1
fi
