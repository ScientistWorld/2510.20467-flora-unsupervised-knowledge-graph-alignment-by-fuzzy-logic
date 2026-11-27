#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container or
# submitting compute jobs. Idempotent: every step is skipped when its output
# already exists.
#
# Estimated download: ~0.5 GB (OpenEA v1.1 archive, deleted after extraction)
#                     + 0.13 GB (PEARL-small string encoder).
# Disk after extraction: ~65 MB (two KG pairs) + 0.13 GB (model).

set -euo pipefail

cd "$(dirname "$0")/.."

mkdir -p data/downloads

# 1. OpenEA v1.1 (the version the FLORA paper evaluates on: DBpedia entities keep
#    their names).  data/prepare_dw15k.py extracts the KG files of D_W_15K_V1
#    (test pair, without its gold links) and builds the train pair from D_W_15K_V2
#    minus every test entity.  The archive also contains the test pair's gold
#    alignment, so it is deleted right after extraction.
OPENEA_ZIP_SHA256=935a1fbbbd6959701343e13d8506b8c4ea427f53ae5d9599cd2ac9c3eba062fd
if [ ! -s data/downloads/OpenEA_dw15k/MANIFEST.json ]; then
  TMP=data/downloads/.openea_tmp
  mkdir -p "$TMP"
  if [ ! -s "$TMP/OpenEA_dataset_v1.1.zip" ]; then
    curl -L --fail --retry 3 -o "$TMP/OpenEA_dataset_v1.1.zip" \
      "https://www.dropbox.com/s/nzjxbam47f9yk3d/OpenEA_dataset_v1.1.zip?dl=1"
  fi
  echo "$OPENEA_ZIP_SHA256  $TMP/OpenEA_dataset_v1.1.zip" | sha256sum -c -
  python data/prepare_dw15k.py --archive "$TMP/OpenEA_dataset_v1.1.zip" --out data/downloads/OpenEA_dw15k
  rm -rf "$TMP"
fi

# 2. PEARL-small string encoder used by FLORA for literal similarity (paper Sec. 6.1),
#    pinned to a fixed Hugging Face revision.
PEARL_REV=1e009cf77f46429818d618d2ff6469a5bee66390
PEARL_DIR=data/downloads/models/pearl_small
mkdir -p "$PEARL_DIR/1_Pooling"
for f in config.json model.safetensors special_tokens_map.json tokenizer.json tokenizer_config.json \
         vocab.txt modules.json sentence_bert_config.json config_sentence_transformers.json 1_Pooling/config.json; do
  if [ ! -s "$PEARL_DIR/$f" ]; then
    curl -L --fail --retry 3 -o "$PEARL_DIR/$f" \
      "https://huggingface.co/Lihuchen/pearl_small/resolve/$PEARL_REV/$f"
  fi
done
echo "7c85167a8dc1f18ef5e8c338f4aa996dca592ca225d08bf85ecaedd29f5fb5b5  $PEARL_DIR/model.safetensors" | sha256sum -c -
