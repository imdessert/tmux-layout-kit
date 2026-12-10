#!/usr/bin/env bash
# Checks that run without tmux installed.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

failures=0
pass() { printf 'ok - %s\n' "$1"; }
fail() { printf 'not ok - %s\n' "$1" >&2; failures=$((failures + 1)); }

check_syntax() {
  if bash -n bin/tmux-up; then
    pass "bin/tmux-up parses"
  else
    fail "bin/tmux-up parses"
  fi
  if python3 -c 'import py_compile; py_compile.compile("lib/yaml_lite.py", doraise=True)'; then
    pass "yaml_lite compiles"
  else
    fail "yaml_lite compiles"
  fi
}

check_parser() {
  local out
  out="$(python3 lib/yaml_lite.py layouts/dev.yaml)"
  case "$out" in
    session*) pass "dev layout exposes a session" ;;
    *) fail "dev layout exposes a session" ;;
  esac
  if printf '%s\n' "$out" | grep -q '^window'; then
    pass "dev layout exposes windows"
  else
    fail "dev layout exposes windows"
  fi
}

check_cli() {
  local listed status
  listed="$(bin/tmux-up --list)"
  case "$listed" in
    *dev*) pass "list includes dev" ;;
    *) fail "list includes dev" ;;
  esac
  case "$listed" in
    *review*) pass "list includes review" ;;
    *) fail "list includes review" ;;
  esac
  if bin/tmux-up --dry-run dev | grep -q 'new-session'; then
    pass "dry run prints new-session"
  else
    fail "dry run prints new-session"
  fi
  if bin/tmux-up --dry-run review | grep -q 'split-window'; then
    pass "dry run prints split-window"
  else
    fail "dry run prints split-window"
  fi
  set +e
  bin/tmux-up missing >/dev/null 2>&1
  status=$?
  set -e
  if [ "$status" -eq 3 ]; then
    pass "unknown layout exits 3"
  else
    fail "unknown layout exits 3"
  fi
}

check_syntax
check_parser
check_cli

if [ "$failures" -ne 0 ]; then
  printf '%d checks failed\n' "$failures" >&2
  exit 1
fi
printf 'all checks passed\n'
