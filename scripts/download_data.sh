#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA_DIR="${ROOT_DIR}/data/raw"
ZIP_PATH="${DATA_DIR}/HDFS_v1.zip"
URL="${HDFS_DATA_URL:-https://zenodo.org/records/8196385/files/HDFS_v1.zip}"

command -v curl >/dev/null || { echo "curl is required" >&2; exit 1; }
command -v unzip >/dev/null || { echo "unzip is required" >&2; exit 1; }

mkdir -p "${DATA_DIR}"

if [[ -f "${DATA_DIR}/HDFS.log" ]]; then
  echo "Dataset already extracted at ${DATA_DIR}/HDFS.log"
  exit 0
fi

if [[ ! -f "${ZIP_PATH}" ]]; then
  echo "Downloading ${URL}"
  curl -fL --retry 3 --retry-delay 2 -o "${ZIP_PATH}.part" "${URL}"
  mv "${ZIP_PATH}.part" "${ZIP_PATH}"
else
  echo "Using existing archive ${ZIP_PATH}"
fi

echo "Extracting to ${DATA_DIR}"
unzip -q -o "${ZIP_PATH}" -d "${DATA_DIR}"

echo "Done:"
echo "  ${DATA_DIR}/HDFS.log"
echo "  ${DATA_DIR}/preprocessed/anomaly_label.csv"
