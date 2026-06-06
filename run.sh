#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"

if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  echo "python3 not found. Please install Python 3."
  exit 1
fi

read -r -p "User Name (default: NoBody): " USER_NAME
USER_NAME="${USER_NAME:-NoBody}"

DEFAULT_DAY="$(date -d10y +%Y-%m-%d)"
read -r -p "Day YYYY-MM-DD (default: ${DEFAULT_DAY}): " DAY_VALUE
DAY_VALUE="${DAY_VALUE:-${DEFAULT_DAY}}"

read -r -p "Output Directory (default: ${ROOT_DIR}/output): " OUT_DIR
OUT_DIR="${OUT_DIR:-${ROOT_DIR}/output}"

read -r -p "Generate ja-netfilter.zip? [Y/n]: " ZIP_ANSWER
ZIP_ANSWER="${ZIP_ANSWER:-Y}"

NO_ZIP_FLAG=""
if [[ "${ZIP_ANSWER}" =~ ^[Nn]$ ]]; then
  NO_ZIP_FLAG="--no-zip"
fi

LICENSE_ID="FV8EM46DQYC5AW9"

"${PYTHON_BIN}" "${ROOT_DIR}/cli_app.py" \
  --user-name "${USER_NAME}" \
  --day "${DAY_VALUE}" \
  --license-id "${LICENSE_ID}" \
  --out "${OUT_DIR}" \
  ${NO_ZIP_FLAG}
