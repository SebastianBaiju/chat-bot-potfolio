#!/bin/bash

# Build and Push script for multi-platform Docker images
# This script builds for linux/amd64 and linux/arm64 and pushes to Docker Hub

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting multi-platform build and push...${NC}"

# Configuration
IMAGE_NAME="sebu5683/chatbot"
TAG="latest"
PLATFORMS="linux/amd64,linux/arm64"

# Navigate to project root
cd "$(dirname "$0")/.."

# Run build script to compile and prepare files
echo -e "${GREEN}Running build script...${NC}"
./deployment/build.sh

if [ $? -ne 0 ]; then
    echo -e "${RED}Build preparation failed!${NC}"
    exit 1
fi

# Check if logged in to Docker Hub
echo -e "${YELLOW}Make sure you're logged in to Docker Hub (docker login)${NC}"

# Create or use existing buildx builder
echo -e "${GREEN}Setting up Docker buildx for multi-platform builds...${NC}"
docker buildx create --use --name multiarch-builder 2>/dev/null || docker buildx use multiarch-builder

# Build and push multi-platform image
echo -e "${GREEN}Building and pushing Docker image for ${PLATFORMS}...${NC}"
docker buildx build \
    --platform ${PLATFORMS} \
    -f deployment/Dockerfile \
    -t ${IMAGE_NAME}:${TAG} \
    --push \
    deployment/

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Docker image built and pushed successfully!${NC}"
    echo -e "${GREEN}Image: ${IMAGE_NAME}:${TAG}${NC}"
    echo -e "${GREEN}Platforms: ${PLATFORMS}${NC}"
    echo -e ""
    echo -e "To pull and run:"
    echo -e "${YELLOW}docker pull ${IMAGE_NAME}:${TAG}${NC}"
    echo -e "${YELLOW}docker run -d -p 80:80 -p 443:443 -p 8000:8000 --name ai-chatbot-app ${IMAGE_NAME}:${TAG}${NC}"
else
    echo -e "${RED}Docker build/push failed!${NC}"
    exit 1
fi
