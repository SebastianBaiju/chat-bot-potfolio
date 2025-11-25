# AI Chatbot API - Docker Deployment

This project provides a Flask API for an AI chatbot with Llama Guard 3 safety checking, deployed using Docker with Nginx reverse proxy and Gunicorn WSGI server.

## Features

- 🤖 AI Chatbot with RAG (Retrieval Augmented Generation)
- 🛡️ Safety checking with Llama Guard 3
- 🐳 Docker containerized deployment
- 🔒 Nginx reverse proxy with security headers
- ⚡ Gunicorn WSGI server for production
- 🌍 Environment variable configuration
- 📊 Streaming responses with Server-Sent Events

## Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────────┐
│   Client    │─────▶│   Nginx     │─────▶│ Flask/Gunicorn  │
│  (Browser)  │      │  (Port 80)  │      │   (Port 8000)   │
└─────────────┘      └─────────────┘      └─────────────────┘
                                                    │
                                                    ▼
                                           ┌─────────────────┐
                                           │  Ollama LLM API │
                                           └─────────────────┘
```

## Prerequisites

- Docker
- Docker Compose
- Access to Ollama API endpoint

## Quick Start

### 1. Navigate to deployment folder

```bash
cd deployment
```

### 2. Configure Environment Variables

Copy the example environment file and edit it:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
OLLAMA_BASE_URL=https://ollama.sebastianbaiju.com
OLLAMA_MODEL=llama3.1:latest
OLLAMA_GUARD_MODEL=llama-guard3:1b
CORS_ORIGINS=http://localhost:4200,https://yourdomain.com
```

### 3. Build and Run

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 4. Test the API

```bash
# Health check
curl http://localhost/health

# Test chatbot
curl -X POST http://localhost/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, who are you?", "history": []}'
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `https://ollama.sebastianbaiju.com` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3.1:latest` | Main LLM model |
| `OLLAMA_GUARD_MODEL` | `llama-guard3:1b` | Safety checking model |
| `DB_FAISS_PATH` | `/app/vector_db` | Vector database path |
| `CORS_ORIGINS` | `http://localhost:4200` | Allowed CORS origins |

## API Endpoints

### POST /chat/stream

Streaming chat endpoint with safety checking.

**Request:**
```json
{
  "message": "What is your experience?",
  "history": []
}
```

**Response:** Server-Sent Events stream

### GET /health

Health check endpoint.

## Docker Commands

```bash
# Build only
docker-compose build

# Start in foreground
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f api
docker-compose logs -f nginx

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Remove volumes
docker-compose down -v

# Rebuild and start
docker-compose up -d --build
```

## Production Deployment

### Enable HTTPS

1. Obtain SSL certificates
2. Place certificates in `./ssl/` directory
3. Uncomment HTTPS server block in `nginx.conf`
4. Update `docker-compose.yml` to expose port 443

### Scaling

Adjust Gunicorn workers in `Dockerfile`:

```dockerfile
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "--threads", "4", ...]
```

### Resource Limits

Add resource limits in `docker-compose.yml`:

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

## Monitoring

```bash
# Container stats
docker stats

# Service status
docker-compose ps

# API logs
docker-compose logs -f api

# Nginx access logs
docker-compose logs -f nginx
```

## Troubleshooting

### API not responding
```bash
docker-compose logs api
docker-compose restart api
```

### Connection refused
- Check if containers are running: `docker-compose ps`
- Verify network connectivity: `docker network inspect ai_code_for_chat_bot_chatbot-network`

### CORS errors
- Update `CORS_ORIGINS` in `.env`
- Restart services: `docker-compose restart`

## Development

For local development without Docker:

```bash
cd python
pip install -r requirements.txt
python api.py
```

## License

MIT License
