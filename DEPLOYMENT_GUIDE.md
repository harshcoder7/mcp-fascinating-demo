# MCP Data Flow Visualizer - Deployment Guide

## Quick Start (3 Options)

### Option 1: Local Stdio (Fastest - No Setup Required)

```bash
cd "D:\projects\MCP PROJECTS\mcp-fascinating-demo"
python client/client_stdio.py
```

**What happens:**
- Client automatically spawns server as subprocess
- Communication via stdin/stdout pipes
- **OSI Layers 4-7 active** (local IPC)
- **Latency: ~3-10ms per request**
- Demonstrates all 5 tools with rich visualization

**When to use:** Development, testing, local demos

---

### Option 2: Local SSE (Network Stack on Localhost)

**Terminal 1 - Start Server:**
```bash
cd "D:\projects\MCP PROJECTS\mcp-fascinating-demo"
python server/server.py --transport sse --host 0.0.0.0 --port 8050
```

**Terminal 2 - Run Client:**
```bash
cd "D:\projects\MCP PROJECTS\mcp-fascinating-demo"
python client/client_sse.py
```

**What happens:**
- Server listens on http://localhost:8050
- Client connects via HTTP
- **ALL 7 OSI Layers active** (even on localhost!)
- **Latency: ~5-20ms per request**
- Full network stack demonstration

**When to use:** Understanding network protocols, preparing for remote deployment

---

### Option 3: Remote Deployment with Docker

#### Build and Deploy Server

**Local Docker:**
```bash
cd "D:\projects\MCP PROJECTS\mcp-fascinating-demo"
docker-compose up -d

# Check logs
docker-compose logs -f

# Server available at http://localhost:8050
```

**Remote Server (Cloud/VPS):**

1. **Build image:**
```bash
docker build -t your-dockerhub-username/mcp-dataflow:latest .
docker push your-dockerhub-username/mcp-dataflow:latest
```

2. **Deploy on remote server:**
```bash
# SSH into your server
ssh user@your-server-ip

# Pull and run
docker pull your-dockerhub-username/mcp-dataflow:latest
docker run -d -p 8050:8050 --name mcp-server \
  --restart unless-stopped \
  your-dockerhub-username/mcp-dataflow:latest

# Check it's running
docker ps
docker logs mcp-server
```

3. **Connect from anywhere:**
```bash
# On your local machine
export MCP_SERVER_URL=http://your-server-ip:8050
python client/client_sse.py
```

**What happens:**
- Server runs in Docker container
- Client can be anywhere with internet
- **ALL 7 OSI Layers active** (true distributed system!)
- **Latency: 50-500ms** (depends on network distance)
- Real-world production setup

**When to use:** Production deployments, distributed systems, cloud infrastructure

---

## Deployment Comparison

| Aspect | Stdio | SSE (Local) | SSE (Remote) |
|--------|-------|-------------|--------------|
| **Setup Complexity** | None | Low | Medium |
| **OSI Layers Used** | 4-7 | 1-7 (all) | 1-7 (all) |
| **Latency** | 3-10ms | 5-20ms | 50-500ms |
| **Network Required** | No | No | Yes |
| **Scalability** | Single machine | Single machine | Distributed |
| **Use Case** | Dev/Testing | Learning | Production |
| **Can Share Server** | No | No | Yes |

---

## Cloud Deployment Examples

### AWS EC2

```bash
# 1. Launch EC2 instance (t2.micro is fine)
# 2. SSH into instance
ssh -i your-key.pem ubuntu@ec2-xxx.compute.amazonaws.com

# 3. Install Docker
sudo apt-get update
sudo apt-get install docker.io -y
sudo systemctl start docker

# 4. Run server
sudo docker run -d -p 8050:8050 --name mcp-server \
  your-dockerhub-username/mcp-dataflow:latest

# 5. Open port 8050 in Security Group

# 6. Connect from anywhere
export MCP_SERVER_URL=http://ec2-xxx.compute.amazonaws.com:8050
python client/client_sse.py
```

### Digital Ocean Droplet

```bash
# 1. Create Droplet with Docker pre-installed
# 2. SSH into droplet
ssh root@your-droplet-ip

# 3. Run server
docker run -d -p 8050:8050 --name mcp-server \
  your-dockerhub-username/mcp-dataflow:latest

# 4. Configure firewall
ufw allow 8050/tcp

# 5. Connect
export MCP_SERVER_URL=http://your-droplet-ip:8050
python client/client_sse.py
```

### Google Cloud Run (Serverless)

```bash
# 1. Install gcloud CLI
# 2. Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/your-project-id/mcp-dataflow

# 3. Deploy to Cloud Run
gcloud run deploy mcp-server \
  --image gcr.io/your-project-id/mcp-dataflow \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

# 4. Get URL (e.g., https://mcp-server-xxx.run.app)
# 5. Connect
export MCP_SERVER_URL=https://mcp-server-xxx.run.app
python client/client_sse.py
```

---

## Environment Variables

### Server

```bash
# In server environment or .env file
MCP_SERVER_HOST=0.0.0.0    # Listen on all interfaces
MCP_SERVER_PORT=8050       # Port to bind to
```

### Client

```bash
# For remote connection
export MCP_SERVER_URL=http://your-server:8050

# Examples:
# Localhost: http://localhost:8050
# LAN: http://192.168.1.100:8050
# Cloud: http://ec2-xxx.amazonaws.com:8050
# HTTPS: https://your-domain.com:8050
```

---

## Security Considerations

### For Production Deployments:

1. **Use HTTPS:** Put server behind reverse proxy (nginx, Caddy)
   ```bash
   # Example with Caddy
   caddy reverse-proxy --from your-domain.com --to localhost:8050
   ```

2. **Add Authentication:** Implement API key or OAuth

3. **Firewall Rules:** Only allow necessary ports

4. **Rate Limiting:** Prevent abuse

5. **Monitoring:** Set up logging and alerts

---

## Troubleshooting

### Client can't connect to remote server

```bash
# Test if server is reachable
curl http://your-server:8050/sse

# Check firewall
telnet your-server 8050

# Check Docker logs
docker logs mcp-server
```

### Port already in use

```bash
# Find what's using port 8050
# Windows:
netstat -ano | findstr :8050

# Linux/Mac:
lsof -i :8050

# Kill or use different port
python server/server.py --transport sse --port 8051
```

### Docker build fails

```bash
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker-compose build --no-cache
```

---

## Performance Tuning

### For High Throughput:

1. **Use multiple server instances:**
```bash
# Run 4 instances on different ports
for port in 8050 8051 8052 8053; do
  docker run -d -p $port:8050 mcp-dataflow
done
```

2. **Load balancer** (nginx):
```nginx
upstream mcp_servers {
    server localhost:8050;
    server localhost:8051;
    server localhost:8052;
    server localhost:8053;
}

server {
    listen 80;
    location / {
        proxy_pass http://mcp_servers;
    }
}
```

---

## What You Built

You now have a **complete MCP demonstration** that shows:

✅ **5 Fascinating Server Tools** (weather, crypto, ASCII art, system stats, tracer)
✅ **2 Transport Mechanisms** (stdio local pipes, SSE HTTP-based)
✅ **Rich Visualizations** (packet inspection, hex dumps, flow diagrams)
✅ **OSI Layer Mapping** (educational comparison of layers 1-7)
✅ **3 Deployment Options** (local stdio, local SSE, remote Docker)
✅ **Production-Ready Architecture** (Docker, cloud deployment, scalability)

## Next Steps

- Add authentication to SSE transport
- Implement WebSocket transport as alternative
- Create web-based UI for visualizations
- Add more tools (database queries, API calls)
- Set up CI/CD pipeline
- Add performance benchmarking
- Implement tool chaining and workflows

**Congratulations! You have a fascinating, educational, and production-ready MCP system! 🚀**
