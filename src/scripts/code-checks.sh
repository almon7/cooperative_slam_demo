HIGHLIGHT="\033[0;33m"
NOCOLOUR="\033[0;33m"

echo -e "Running ruff code checks..."
ruff check

if [ $? -ne 0 ]; then
    echo -e "${HIGHLIGHT}Ruff code checks failed. Please fix the issues before proceeding.${NC}"
    exit 1
else
    echo -e "${HIGHLIGHT}Ruff code checks passed successfully!${NC}"
fi