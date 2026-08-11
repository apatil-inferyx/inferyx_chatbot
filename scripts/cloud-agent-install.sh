#!/usr/bin/env bash
set -euo pipefail

cd /workspace

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

# Browser used by gdoc.py / vector_test.py for Confluence scraping
python3 -m playwright install chromium
python3 -m playwright install-deps chromium

# Local framework layout expected by production scripts
mkdir -p framework/test framework/documents

mkdir -p framework/test
touch framework/test/env.txt

# Sync Cursor environment secrets into the framework env file when present.
for key in GROQ_API_KEY GOOGLE_API_KEY OPENAI_API_KEY; do
  if [[ -n "${!key:-}" ]]; then
    if grep -q "^${key}=" framework/test/env.txt; then
      sed -i "s|^${key}=.*|${key}=${!key}|" framework/test/env.txt
    else
      echo "${key}=${!key}" >> framework/test/env.txt
    fi
  fi
done

python3 scripts/setup_sample_index.py
python3 scripts/validate_env.py
