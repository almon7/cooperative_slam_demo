#!/bin/bash
# code-checks.sh
# Run check that codebase passes isort, black, flake8 and mypy checks. If not return 1.

APP_DIR=$CODE_CHECKS_PATH

LINE_LENGTH=120
HIGHLIGHT='\033[0;33m'
TEXT_RED="\e[31m"
NC='\033[0m' # No Color

echo -e "${HIGHLIGHT}Running black${NC}"
black $APP_DIR -l $LINE_LENGTH --check

if [ $? -ne 0 ]; then
    echo -e "${TEXT_RED} black needs to be run before submitting a PR ${NC}"
    exit 1;
fi;

echo -e "${HIGHLIGHT}Running flake8${NC}"
# Ignore the following errors where black and flake8 conflict
# W503: line break before binary operator
# E203: whitespace before ':'
flake8 $APP_DIR --ignore=W503,E203 --max-line-length=$LINE_LENGTH --builtins="_"

if [ $? -ne 0 ]; then
    echo -e "${TEXT_RED}flake8 errors must be resolved before submitting a PR${NC}"
    exit 1;
fi;

echo -e "${HIGHLIGHT}Running isort${NC}"
isort $APP_DIR --profile black --check-only

if [ $? -ne 0 ]; then
    echo -e "${TEXT_RED}isort needs to be run before submitting a PR ${NC}"
    exit 1;
fi;

echo -e "${HIGHLIGHT}Running mypy${NC}"
mypy --config-file $APP_DIR/mypy.ini $APP_DIR

if [ $? -ne 0 ]; then
    echo -e "${TEXT_RED}MyPy errors must be resolved for code check to pass ${NC}"
    exit 1;
fi;
