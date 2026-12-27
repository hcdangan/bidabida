# BidaBida Deployment Runbook

> Operational guide for the BidaBida capstone deployment. The server is an **Alibaba Cloud Simple Application Server (SWAS)**, not an ECS instance. The Workbench CLI does **not** support SWAS; use standard SSH.

## 1. Server details

| Item | Value |
|---|---|
| Product | Alibaba Cloud Simple Application Server (SWAS) |
| Public IP | `47.236.85.46` |
| SSH alias | `alibaba-swas` |
| User | `root` |
| Port | `22` |
| SSH key | `~/.ssh/alibaba_swas` |
| OS | Ubuntu 26.04.1 LTS |
| Hostname | `iZt4n1576okzh2ybrspbn5Z` |
| Docker | Installed (29.10.2); shared Caddy proxy running |

The SSH alias is defined in `~/.ssh/config`:

```sshconfig
Host alibaba-swas
    HostName 47.236.85.46
    User root
    Port 22
    IdentityFile ~/.ssh/alibaba_swas
    IdentitiesOnly yes
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

## 2. Key handling

- The private key is `~/.ssh/alibaba_swas`; the public key is `~/.ssh/alibaba_swas.pub`.
- **Never commit the private key** to Git, a gist, a chat, or a screenshot.
- On Linux/macOS, keep the private key at `600` and the public key at `644`.
- On Windows, the key is protected by the user profile ACL; `chmod` may not change the Windows ACL. Keep the `.ssh` folder private.
- If the key is ever exposed, rotate it in the Alibaba Cloud console and update `~/.ssh/config`.

> The public IP is in this runbook for convenience. If you prefer not to publish it, remove the IP from this file and keep it only in `~/.ssh/config`; the alias still works.

## 3. First-time server setup

```bash
ssh alibaba-swas

# Update the OS (optional; the server is already prepared)
apt update && apt upgrade -y

# Install Docker Engine and the Compose plugin
curl -fsSL https://get.docker.com | sh
systemctl enable --now docker
docker --version
docker compose version

# Firewall: allow SSH first, then HTTP/HTTPS
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
ufw status

# Brute-force protection
apt install -y fail2ban
systemctl enable --now fail2ban

# Project directory
mkdir -p /opt/bidabida
```

## 4. Deploy the application

The app is not built yet; these commands are the target deployment flow.

```bash
ssh alibaba-swas

cd /opt/bidabida
git clone https://github.com/hcdangan/bidabida.git .
chown -R root:root .
chown -R 1000:1000 data
cp .env.example .env
# Edit .env and add the LongCat, DeepSeek, and LangSmith keys
nano .env

docker compose up -d --build
docker compose ps
docker compose logs -f --tail=200
```

## 5. Update a running deployment

```bash
ssh alibaba-swas 'cd /opt/bidabida && git pull --ff-only && docker compose pull && docker compose up -d --build && docker compose ps'
```

## 6. Rollback

```bash
ssh alibaba-swas
cd /opt/bidabida
git checkout <last-good-tag>
docker compose up -d --build
docker compose ps
```

## 7. Secrets

- App secrets (LongCat, DeepSeek, LangSmith) live in `/opt/bidabida/.env` on the server.
- `.env` is git-ignored; never commit it.
- Rotate a key by editing `.env`, restarting the service, and verifying `/health`.
- The SSH private key stays in `~/.ssh`; it is never copied into the repo or the app container.

## 8. Backups

Back up the SQLite database, the rule corpus, the snapshot manifest, and `evals/results/`:

```bash
ssh alibaba-swas
cd /opt/bidabida
tar czf /root/bidabida-backup-$(date +%F).tar.gz data evals docs
```

Copy the archive to Alibaba OSS or another location with `rclone` or `restic`. Test a restore before the demo.

## 9. Uptime and monitoring

- Add `https://<host>/health` to a free external monitor (UptimeRobot or Better Stack).
- LangSmith shows traces and eval results.
- Docker logs provide application logs: `docker compose logs -f app`.

## 10. Troubleshooting

```bash
docker compose ps
docker compose logs --tail=200 app
docker stats --no-stream
ss -tlnp
ufw status
journalctl -u docker --no-pager | tail -50
```

## 11. Security checklist

- SSH key only; disable password authentication for root:
  `PermitRootLogin prohibit-password` in `/etc/ssh/sshd_config`, then `systemctl reload ssh`.
- UFW allows only 22, 80, and 443.
- fail2ban is enabled.
- Containers run as non-root; read-only root filesystem where possible.
- No secrets in the repository, logs, traces, or demo video.
- Prompt-injection and token-abuse controls are enabled in the app.

## 12. Notes

- The Workbench CLI is installed locally but does **not** support SWAS. Use `ssh alibaba-swas` instead.
- The server is Ubuntu 26.04.1 LTS; Docker is installed; the shared Caddy proxy is running; BidaBida is deployed at https://bida.47.236.85.46.nip.io.
- Other projects should follow `DEPLOYMENT.md` and use the shared `proxy` network.
- The app is English-only; the deployment does not need a Filipino summary.
