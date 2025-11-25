#!/bin/bash

# Deployment script for AI Chatbot
# This script builds and deploys the Docker container

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting deployment...${NC}"

# Configuration
IMAGE_NAME="sebu5683/chatbot"
CONTAINER_NAME="ai-chatbot-app"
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

# Stop and remove existing container if running
if [ "$(docker ps -q -f name=$CONTAINER_NAME)" ]; then
    echo -e "${YELLOW}Stopping existing container...${NC}"
    docker stop $CONTAINER_NAME
fi

if [ "$(docker ps -aq -f name=$CONTAINER_NAME)" ]; then
    echo -e "${YELLOW}Removing existing container...${NC}"
    docker rm $CONTAINER_NAME
fi

# Build the Docker image for multiple platforms
echo -e "${GREEN}Building Docker image for ${PLATFORMS}...${NC}"
docker buildx create --use --name multiarch-builder 2>/dev/null || docker buildx use multiarch-builder
docker buildx build \
    --platform ${PLATFORMS} \
    -f deployment/Dockerfile \
    -t ${IMAGE_NAME}:${TAG} \
    --push \
    deployment/

if [ $? -eq 0 ]; then
    echo -e "${GREEN}Docker image built and pushed successfully!${NC}"
else
    echo -e "${RED}Docker build failed!${NC}"
    exit 1
fi

# Pull the image for local use
echo -e "${GREEN}Pulling image for local deployment...${NC}"
docker pull ${IMAGE_NAME}:${TAG}

# Run the container
echo -e "${GREEN}Starting container...${NC}"
docker run -d \
    --name $CONTAINER_NAME \
    -p 80:80 \
    -p 443:443 \
    -p 8000:8000 \
    --add-host=host.docker.internal:host-gateway \
    --restart unless-stopped \
    $IMAGE_NAME:$TAG

if [ $? -eq 0 ]; then
    echo -e "${GREEN}Container started successfully!${NC}"
    echo -e "${GREEN}Application is running at:${NC}"
    echo -e "  - HTTP: http://localhost"
    echo -e "  - HTTPS: https://localhost"
    echo -e "  - API: http://localhost:8000"
    echo ""
    echo -e "To view logs: ${YELLOW}docker logs -f $CONTAINER_NAME${NC}"
    echo -e "To stop: ${YELLOW}docker stop $CONTAINER_NAME${NC}"
else
    echo -e "${RED}Failed to start container!${NC}"
    exit 1
fi
