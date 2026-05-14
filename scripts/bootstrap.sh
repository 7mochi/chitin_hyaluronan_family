#!/bin/bash

set -euo pipefail

if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

if [ -z "$APP_COMPONENT" ]; then
  echo "Please set APP_COMPONENT"
  echo ""
  echo "You can set it inline, via EXPORT, or in .env:"
  echo "  APP_COMPONENT=main poetry run scripts/bootstrap.sh"
  echo ""
  echo "Via EXPORT (bash/zsh/fish):"
  echo "  export APP_COMPONENT=main"
  echo "  poetry run scripts/bootstrap.sh"
  echo ""
  echo "Or add to .env:"
  echo "  APP_COMPONENT=main"
  exit 1
fi

case $APP_COMPONENT in
  "main")
    exec scripts/run_main.sh
    ;;

  "load-hmmsearch")
    export PYTHONPATH=$PWD
    exec python -m app.steps.parse_hmmsearch ${OUTPUT_FILE:-.}
    ;;

  "extract-sequences")
    export PYTHONPATH=$PWD
    exec python -m app.steps.ncbi ${INPUT_FILE:-.} ${OUTPUT_FILE:-.}
    ;;

  "build-kegg-fasta")
    export PYTHONPATH=$PWD
    exec python -m app.steps.pre_tree ${INPUT_FILE:-.} ${OUTPUT_FILE:-.}
    ;;

  "split-missing")
    export PYTHONPATH=$PWD
    exec python -m app.steps.missing_sequences ${INPUT_FILE:-.} ${OUTPUT_FILE:-.}
    ;;

  "export-fasta")
    export PYTHONPATH=$PWD
    exec python -m app.steps.export_fasta ${INPUT_FILE:-.} ${OUTPUT_FILE:-.}
    ;;

  *)
    echo "'$APP_COMPONENT' isn't a known value for APP_COMPONENT"
    echo ""
    echo "Set it inline, via EXPORT, or in .env:"
    echo "  APP_COMPONENT=main poetry run scripts/bootstrap.sh"
    echo ""
    echo "Via EXPORT (bash/zsh/fish):"
    echo "  export APP_COMPONENT=main"
    echo "  poetry run scripts/bootstrap.sh"
    echo ""
    echo "Available components:"
    echo "  main                  - Run the complete pipeline"
    echo "  load-hmmsearch        - Load and filter hmmsearch hits (optional OUTPUT_FILE)"
    echo "  extract-sequences     - Extract sequences from FASTA (requires INPUT_FILE, optional OUTPUT_FILE)"
    echo "  build-kegg-fasta      - Build KEGG FASTA output (requires INPUT_FILE, optional OUTPUT_FILE)"
    echo "  split-missing         - Split and export missing sequences (requires INPUT_FILE, optional OUTPUT_FILE)"
    echo "  export-fasta          - Export filtered sequences to FASTA (requires INPUT_FILE, optional OUTPUT_FILE)"
    ;;
esac
