#!/usr/bin/env bash
# Gagal jika ada berkas data di git, baik sekarang maupun di riwayat.
set -euo pipefail

pola='(^|/)data/|\.(csv|tsv|xlsx?|parquet|jsonl|ndjson|db|sqlite|zip)$|(^|/)kaggle\.json$|(^|/)\.env(\.|$)'

if [ "$(git rev-parse --is-shallow-repository)" = "true" ]; then
  echo "Riwayat git tidak lengkap. Ambil semua riwayat dulu (fetch-depth: 0)." >&2
  exit 2
fi

if git rev-parse --verify -q HEAD >/dev/null; then
  riwayat=$(git -c core.quotepath=off log --all -m --root --name-only --format= | sort -u)
else
  riwayat=""
fi
siap=$(git -c core.quotepath=off ls-files)

temuan=$(printf '%s\n%s\n' "$riwayat" "$siap" | sort -u | grep -Ei "$pola" || true)
if [ -n "$temuan" ]; then
  echo "Berkas data ditemukan di git:" >&2
  echo "$temuan" >&2
  exit 1
fi
echo "Tidak ada berkas data di git."
