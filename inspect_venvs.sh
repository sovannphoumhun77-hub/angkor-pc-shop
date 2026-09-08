#!/bin/bash
set -e

echo "========================================"
echo "Packages in .venv:"
echo "========================================"
if [ -f ".venv/bin/pip" ]; then
  .venv/bin/pip freeze
else
  echo "(.venv/bin/pip not found - venv may be broken)"
fi

echo ""
echo "========================================"
echo "Packages in .venv-1:"
echo "========================================"
if [ -f ".venv-1/bin/pip" ]; then
  .venv-1/bin/pip freeze
else
  echo "(.venv-1/bin/pip not found - venv may be broken)"
fi

echo ""
echo "========================================"
echo "Which one has Django installed:"
echo "========================================"
echo -n ".venv: "
.venv/bin/pip freeze 2>/dev/null | grep -i django || echo "no Django found"
echo -n ".venv-1: "
.venv-1/bin/pip freeze 2>/dev/null | grep -i django || echo "no Django found"
