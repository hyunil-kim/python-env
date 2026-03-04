#!/usr/bin/env bash
set -euo pipefail

echo "Starting dev environment setup..."

# macOS: ensure Homebrew installed
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew not found. Please install Homebrew and re-run this script: https://brew.sh/"
  exit 1
fi

echo "Installing pyenv and pyenv-virtualenv and pipx (if missing)..."
brew install pyenv pyenv-virtualenv pipx || true

# Initialize pyenv for this shell session
export PATH="$HOME/.pyenv/bin:$PATH"
if command -v pyenv >/dev/null 2>&1; then
  eval "$(pyenv init -)"
  eval "$(pyenv virtualenv-init -)"
fi

PYTHON_VER=3.11.4
echo "Installing Python $PYTHON_VER via pyenv (if missing)..."
if ! pyenv versions --bare | grep -q "^${PYTHON_VER}$"; then
  pyenv install ${PYTHON_VER}
fi

echo "Installing Poetry via pipx..."
pipx ensurepath
pipx install poetry || true

echo "Creating project virtual environment with Poetry and installing dependencies..."
poetry env use ${PYTHON_VER}
poetry install

echo "Installing pre-commit hooks..."
poetry run pre-commit install || pre-commit install || true

echo "Done. Activate the Poetry shell with: poetry shell"
