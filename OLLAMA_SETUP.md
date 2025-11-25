# Ollama Connection Setup

## Problem
The container can't connect to Ollama running on the host machine.

## Solutions (Choose one based on your setup)

### Option 1: Use Docker Bridge IP (Linux - Recommended)
Update `.env`:
```bash
OLLAMA_BASE_URL=http://172.17.0.1:11434
```

### Option 2: Use Host IP Address
Find your host IP:
```bash
# On Linux
ip addr show docker0 | grep inet

# On Mac
ipconfig getifaddr en0
```

Update `.env`:
```bash
OLLAMA_BASE_URL=http://YOUR_HOST_IP:11434
```

### Option 3: Use host.docker.internal (Mac/Windows Docker Desktop)
Update `.env`:
```bash
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

Add to docker run command:
```bash
--add-host=host.docker.internal:host-gateway
```

### Option 4: Host Network Mode (Linux only)
Run container with:
```bash
docker run --network host ...
```

Update `.env`:
```bash
OLLAMA_BASE_URL=http://localhost:11434
```

## Verify Ollama is Accessible

1. **Check Ollama is running on host:**
```bash
curl http://localhost:11434/api/tags
```

2. **Test from inside container:**
```bash
docker exec -it ai-chatbot-app curl http://172.17.0.1:11434/api/tags
```

3. **Check Ollama binds to all interfaces:**
```bash
# Ollama should listen on 0.0.0.0:11434, not 127.0.0.1:11434
sudo netstat -tlnp | grep 11434

# Or with ss
sudo ss -tlnp | grep 11434
```

If Ollama only binds to 127.0.0.1, set environment variable:
```bash
export OLLAMA_HOST=0.0.0.0:11434
ollama serve
```

## Current Configuration
- Default in `.env`: `http://172.17.0.1:11434` (Docker bridge - works on Linux)
- Deploy script includes: `--add-host=host.docker.internal:host-gateway`
