#!/bin/bash
# Pre-commit hook to run linting and tests before commit

set -e

echo "🔍 Running pre-commit checks..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if files are staged
if ! git diff --cached --quiet; then
    echo -e "${YELLOW}📝 Staged changes found${NC}"
else
    echo -e "${YELLOW}⚠️  No staged changes${NC}"
    exit 0
fi

# Run Black
echo -e "${YELLOW}🎨 Checking code formatting with Black...${NC}"
if python -m black --check --diff . 2>/dev/null; then
    echo -e "${GREEN}✓ Black checks passed${NC}"
else
    echo -e "${YELLOW}⚠️  Running Black formatter...${NC}"
    python -m black . 2>/dev/null
    echo -e "${YELLOW}ℹ️  Re-stage files after formatting${NC}"
fi

# Run isort
echo -e "${YELLOW}📦 Checking import sorting with isort...${NC}"
if python -m isort --check-only . 2>/dev/null; then
    echo -e "${GREEN}✓ isort checks passed${NC}"
else
    echo -e "${YELLOW}⚠️  Running isort...${NC}"
    python -m isort . 2>/dev/null
    echo -e "${YELLOW}ℹ️  Re-stage files after sorting${NC}"
fi

# Run Flake8
echo -e "${YELLOW}🔎 Running Flake8 linting...${NC}"
if python -m flake8 . --max-line-length=127 --count --select=E9,F63,F7,F82 2>/dev/null; then
    echo -e "${GREEN}✓ Flake8 checks passed${NC}"
else
    echo -e "${RED}✗ Flake8 found issues${NC}"
    exit 1
fi

# Run tests
echo -e "${YELLOW}🧪 Running tests...${NC}"
if python -m pytest tests/ -q 2>/dev/null; then
    echo -e "${GREEN}✓ Tests passed${NC}"
else
    echo -e "${RED}✗ Tests failed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All pre-commit checks passed!${NC}"
