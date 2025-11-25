# GPU Setup Guide

## Prerequisites
- NVIDIA GPU with CUDA Compute Capability 3.5 or higher
- NVIDIA Driver installed on host (version 530 or higher for CUDA 12.1)
- NVIDIA Container Toolkit installed

## Install NVIDIA Container Toolkit (on host)

### Ubuntu/Debian
```bash
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/libnvidia-container/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### Verify Installation
```bash
# Check NVIDIA driver
nvidia-smi

# Test GPU access in Docker
docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi
```

## Running the Container with GPU

### Docker Run
```bash
docker run -d \
  --name ai-chatbot-app \
  --gpus all \
  -p 80:80 -p 443:443 -p 8000:8000 \
  --add-host=host.docker.internal:host-gateway \
  --restart unless-stopped \
  sebu5683/chatbot:latest
```

### Docker Compose
```yaml
version: '3.8'

services:
  chatbot:
    image: sebu5683/chatbot:latest
    container_name: ai-chatbot-app
    ports:
      - "80:80"
      - "443:443"
      - "8000:8000"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    extra_hosts:
      - "host.docker.internal:host-gateway"
    restart: unless-stopped
```

## Verify GPU Access in Container

```bash
# Check logs for GPU info
docker logs ai-chatbot-app

# Execute nvidia-smi inside container
docker exec -it ai-chatbot-app nvidia-smi

# Check PyTorch CUDA availability
docker exec -it ai-chatbot-app python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

## Troubleshooting

### GPU Not Detected
1. **Check NVIDIA driver on host:**
   ```bash
   nvidia-smi
   ```

2. **Verify Container Toolkit:**
   ```bash
   docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi
   ```

3. **Check Docker daemon config:**
   ```bash
   cat /etc/docker/daemon.json
   ```
   Should contain:
   ```json
   {
       "runtimes": {
           "nvidia": {
               "path": "nvidia-container-runtime",
               "runtimeArgs": []
           }
       }
   }
   ```

### CUDA Version Mismatch
- Container uses CUDA 12.1
- Host driver must be >= 530.30.02
- Check with: `nvidia-smi | grep "Driver Version"`

### Out of Memory
- Reduce batch size in model loading
- Limit GPU memory:
  ```bash
  docker run --gpus '"device=0"' --memory="8g" ...
  ```

## Performance Notes

- **CPU Mode**: Uses `sentence-transformers` on CPU (slower)
- **GPU Mode**: Uses CUDA acceleration (5-10x faster)
- First request will be slower (model loading)
- Subsequent requests are cached and faster

## Current Configuration

- Base Image: `nvidia/cuda:12.1.0-cudnn8-runtime-ubuntu22.04`
- PyTorch: Installed with CUDA 12.1 support
- FAISS: Using `faiss-gpu` for GPU-accelerated similarity search
- Device Selection: Auto-detects CUDA availability, falls back to CPU
