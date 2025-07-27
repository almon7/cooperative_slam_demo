#!/bin/bash
# format.sh
# Run isort and black to format codebase.

APP_DIR="$CODE_CHECKS_PATH"
LINE_LENGTH=120

isort --profile black "$APP_DIR"
black -l $LINE_LENGTH "$APP_DIR"
