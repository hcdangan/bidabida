# Deployment Guide — Shared SWAS Host

This guide is for anyone deploying an application on the shared Alibaba Cloud Simple Application Server (SWAS) that also runs BidaBida. The goal is to add a project **without affecting BidaBida or any other project**.

## 1. Server

| Item | Value |
|---|---|
| Product | Alibaba Cloud Simple Application Server (SWAS) — not ECS |
| Plan | 2 vCPU / 2 GB RAM / 40 GB ESSD, ~$8/month |
| Public IP | `47.236.85.46` |
| SSH alias | `alibaba-swas` |
| User / port | `root` / `22` |
| SSH key | `~/.ssh/alibaba_swas` |
| OS | Ubuntu 26.04.1 LTS |
| Reverse proxy | Shared Caddy (`/opt/proxy`) |
| Shared network | `proxy` (external) |

## 2. Architecture

```
Internet
   │
   ▼
Caddy (80/443)  ← only published service
   │
   ├── bidabida-app:8000   (BidaBida)
   ├── project2-app:3000   (another project)
   └── project3-app:5000   (another project)
```

- Each project is its own Docker Compose project.
- Each project has its own directory, `.env`, volumes, and resource limits.
- Only Caddy publishes `80`/`443`; project containers do not publish ports.
- Caddy routes by hostname and obtains Let's Encrypt certificates automatically.

## 3. Directory layout

```
/opt/
├─ proxy/
│  ├─ docker-compose.yml
│  ├─ Caddyfile
│  └─ caddy_data/ caddy_config/   (named volumes)
├─ bidabida/
│  ├─ docker-compose.yml
│  ├─ .env
│  └─ data/
├─ project2/
│  ├─ docker-compose.yml
│  ├─ .env
│  └─ data/
└─ backups/
```

## 4. Rules — do not affect BidaBida

1. **Use a separate Compose project name**: `docker compose -p <project>`.
2. **Use a separate directory** and a separate `.env`.
3. **Use the shared `proxy` network** with a unique alias (`<project>-app`).
4. **Do not publish `80`/`443`** from any project; only Caddy does.
5. **Do not modify `/opt/bidabida`** or its `data/` volume.
6. **Do not stop or remove the `proxy` project** unless you are changing the shared proxy.
7. **Do not run `docker system prune`** without checking what it will remove; prefer `docker system df` first.
8. **Do not remove another project's Caddy block**; add your block, don't rewrite the file.
9. **Set `mem_limit` and `cpus`** for your project; leave headroom for the OS and other projects.
10. **Use separate databases/volumes**; do not share a database between projects.
11. **Do not run a second Caddy** on `80`/`443`.
12. **Do not commit `.env` or keys** to Git.

## 5. Add a project

### Step 1 — Create the directory

```bash
ssh alibaba-swas
mkdir -p /opt/<project>/data
cd /opt/<project>
```

### Step 2 — Write the Compose file

```yaml
name: <project>

services:
  app:
    image: <image>          # or build: .
    env_file: .env
    networks:
      proxy:
        aliases:
          - <project>-app
      backend:
    restart: unless-stopped
    mem_limit: 512m
    cpus: 1
    pids_limit: 128
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp:size=64m,mode=1777
    volumes:
      - ./data:/app/data
    healthcheck:
      test: ["CMD", "curl", "-fsS", "http://127.0.0.1:3000/health"]
      interval: 30s
      timeout: 5s
      retries: 3

networks:
  proxy:
    external: true
  backend:
    internal: true
```

Adjust the healthcheck to the project's own health endpoint. If the image has no `curl`, use a Python or shell check.

### Step 3 — Write `.env`

```bash
cat > .env <<'EOF'
# project-specific settings
EOF
chmod 600 .env
```

Never commit this file.

### Step 4 — Add a Caddy block

Edit `/opt/proxy/Caddyfile` and add:

```caddy
<hostname> {
    reverse_proxy <project>-app:<port>
}
```

Example:

```caddy
project2.47.236.85.46.nip.io {
    reverse_proxy project2-app:3000
}
```

Do not remove the BidaBida block. Validate and reload:

```bash
docker compose -p proxy exec caddy caddy validate --config /etc/caddy/Caddyfile
docker compose -p proxy exec caddy caddy reload --config /etc/caddy/Caddyfile
```

### Step 5 — Start the project

```bash
cd /opt/<project>
docker compose -p <project> up -d
docker compose -p <project> ps
docker compose -p <project> logs -f --tail=100
```

### Step 6 — DNS and TLS

- Add an `A` record for `<hostname>` → `47.236.85.46`.
- Caddy obtains a Let's Encrypt certificate automatically.
- For testing without a domain, use `nip.io`: `<project>.47.236.85.46.nip.io`.

### Step 7 — Test

```bash
curl -I https://<hostname>/
curl -fsS https://<hostname>/health
```

From the server, you can test the proxy routing without DNS:

```bash
curl -H 'Host: <hostname>' http://127.0.0.1/health
```

### Step 8 — Backups and monitoring

- Add the project's data directory to the backup script.
- Add its public URL to the uptime monitor.
- Watch `docker stats` and `docker compose -p <project> logs`.

## 6. Resource limits

The server has 2 GB RAM. Budget roughly:

| Component | RAM |
|---|---|
| OS + Docker | 250–300 MB |
| Caddy | 50–128 MB |
| BidaBida | 500–800 MB |
| Other projects | remaining 700–1,000 MB |

Set `mem_limit`/`cpus` per project. If the total exceeds ~1.7 GB, consider a 4 GB plan. Watch `docker stats` and the OOM killer in `dmesg`.

## 7. Shared proxy operations

```bash
# Status
docker compose -p proxy ps

# Logs
docker compose -p proxy logs -f --tail=100 caddy

# Validate the Caddyfile
docker compose -p proxy exec caddy caddy validate --config /etc/caddy/Caddyfile

# Reload without restarting
docker compose -p proxy exec caddy caddy reload --config /etc/caddy/Caddyfile

# Restart (only if necessary)
docker compose -p proxy restart caddy
```

Do not remove the `proxy` project unless you are intentionally taking down all public routes.

## 8. Networking

- `proxy` is a user-defined bridge network created by `/opt/proxy`.
- Every web-facing project attaches to `proxy` with a unique alias.
- Each project can have its own `backend` internal network for databases/caches.
- Caddy resolves the aliases by DNS on the `proxy` network.
- No project should publish ports other than Caddy's `80`/`443`.

## 9. Secrets

- Each project has its own `.env` in `/opt/<project>/.env`; keep it `600`.
- Never commit `.env`, keys, or tokens.
- BidaBida's `.env` is separate; do not copy it into another project.
- Rotate a key by editing the project's `.env`, restarting that project, and verifying its health.

## 10. Backups

Back up each project's data directory and Compose file:

```bash
tar czf /root/<project>-$(date +%F).tar.gz /opt/<project>
```

Copy the archive to Alibaba OSS or another location with `rclone` or `restic`. Test a restore before relying on it.

## 11. Monitoring

- `docker stats` for live memory/CPU.
- `docker compose -p <project> logs` for application logs.
- External uptime checks for each public hostname.
- LangSmith for BidaBida traces/evals.
- Optional: central logs with Loki/Grafana if the server has room.

## 12. Troubleshooting

| Symptom | Check |
|---|---|
| 502 Bad Gateway | The app is not healthy; `docker compose -p <project> logs` |
| 503 Service Unavailable | The app container is stopped; `docker compose -p <project> ps` |
| TLS error | DNS points to the server; ports 80/443 open in the security group |
| 404 from Caddy | Wrong hostname or alias; check the Caddyfile block |
| Caddy won't reload | `caddy validate` first; check the Caddyfile syntax |
| OOM | `docker stats`, `dmesg | grep -i oom`; reduce limits or add RAM |
| Can't reach the server | UFW/security group; `ufw status`; `ss -tlnp` |

## 13. Examples

### Static site

```yaml
services:
  web:
    image: nginx:alpine
    networks:
      proxy:
        aliases: [site2-app]
    volumes:
      - ./site:/usr/share/nginx/html:ro
    restart: unless-stopped
    mem_limit: 128m
```

```caddy
site2.47.236.85.46.nip.io {
    reverse_proxy site2-app:80
}
```

### FastAPI app

```yaml
services:
  api:
    build: .
    env_file: .env
    networks:
      proxy:
        aliases: [api2-app]
      backend:
    restart: unless-stopped
    mem_limit: 512m
```

```caddy
api2.47.236.85.46.nip.io {
    reverse_proxy api2-app:8000
}
```

### Database (not public)

```yaml
services:
  db:
    image: postgres:16-alpine
    env_file: .env
    networks:
      - backend
    volumes:
      - ./pgdata:/var/lib/postgresql/data
    restart: unless-stopped
    mem_limit: 256m
```

Do not attach the database to the `proxy` network. Only the application that needs it should be on both `proxy` and `backend`.

## 14. Do not

- Do not publish `80`/`443` from a project.
- Do not modify `/opt/bidabida` or its data.
- Do not stop the `proxy` project for a routine project update.
- Do not run `docker system prune` without checking.
- Do not remove another project's Caddy block.
- Do not share a database or volume between projects.
- Do not commit `.env` or keys.
- Do not run a second Caddy on `80`/`443`.
- Do not deploy without a backup and a health check.
