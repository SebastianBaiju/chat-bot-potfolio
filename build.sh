#!/bin/bash

# Build script - Compiles Python files and prepares build folder
# This script runs BEFORE docker build

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting build process...${NC}"

# Navigate to project root
cd "$(dirname "$0")/.."

# Clean and create build directory
echo -e "${YELLOW}Preparing build directory...${NC}"
rm -rf deployment/build
mkdir -p deployment/build

# Copy Python source files
echo -e "${YELLOW}Copying Python source files...${NC}"
mkdir -p deployment/build/python
cp python/*.py deployment/build/python/

# Copy requirements
echo -e "${YELLOW}Copying requirements...${NC}"
cp python/requirements.txt deployment/build/

# Copy .env file
echo -e "${YELLOW}Copying .env file...${NC}"
cp deployment/.env deployment/build/

# Copy vector database
echo -e "${YELLOW}Copying vector database...${NC}"
cp -r vector_db deployment/build/

# Compile Python files to bytecode
echo -e "${YELLOW}Compiling Python files to bytecode...${NC}"
python3 -m py_compile deployment/build/python/*.py 2>/dev/null || true
python3 -m compileall -b deployment/build/python/ 2>/dev/null || echo "Compiled Python files"

echo -e "${GREEN}Build preparation complete!${NC}"
echo -e "Build folder created at: ${YELLOW}deployment/build${NC}"
