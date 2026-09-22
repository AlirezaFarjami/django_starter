# Server Hardening Runbook

Baseline hardening applied to the Ubuntu 24.04 dev/CI server before running any
services. Re-run these on any fresh box. Ordered so you never lock yourself out.

This is the first part of the [server setup sequence](README.md). Before making
an application public, also complete [Nginx, HTTPS and certificate renewal](nginx-https-cdn.md).

**Rule for every SSH/firewall change:** keep your current session open and test
the change in a *second* terminal before trusting it.

---

## 0. Swap (4 GB box)

Prevents OOM kills during builds; keeps swap use low until real pressure.

```bash
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
echo 'vm.swappiness=10' | sudo tee /etc/sysctl.d/99-swappiness.conf
```

Verify: `swapon --show` and `cat /proc/sys/vm/swappiness` (→ `10`).

`vm.swappiness` must live in `/etc/sysctl.d/` — a bare `sysctl` command does not
survive reboot.

---

## 1. Non-root sudo user

Least privilege: operate as an unprivileged user, elevate with `sudo` only when
needed. Removes the universally-known `root` username as a login target.

```bash
adduser deploy
usermod -aG sudo deploy                 # -a APPENDS; without it -G replaces all groups
rsync --archive --chown=deploy:deploy ~/.ssh /home/deploy/   # copy SSH key to new user
```

Verify (second window): `ssh deploy@<host>` logs in via key, `sudo whoami` → `root`.

---

## 2. SSH hardening — keys only, no root login

Disables password auth (defeats brute force) and direct root login (audit trail
via named user + sudo).

**Ordering gotcha:** `sshd` uses the *first* value found for each keyword, and
`Include /etc/ssh/sshd_config.d/*.conf` sits near the top of the main config, read
in lexicographic order. So a `00-` prefixed drop-in wins over cloud-init's `50-`.

```bash
# Remove provider drop-ins that enable password/root login
sudo rm -f /etc/ssh/sshd_config.d/50-cloud-init.conf \
           /etc/ssh/sshd_config.d/99-enable_root_login.conf

sudo tee /etc/ssh/sshd_config.d/00-hardening.conf <<'EOF'
PasswordAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
EOF

sudo sshd -t                                                  # syntax check (silent = ok)
sudo sshd -T | grep -Ei 'passwordauthentication|permitrootlogin'   # confirm resolved values
sudo systemctl reload ssh                                     # reload keeps current session alive
```

Verify (second window): `ssh deploy@<host>` works, `ssh root@<host>` is refused.

---

## 3. Firewall (ufw)

Default-deny inbound; only explicitly opened ports are reachable.

**Ordering gotcha:** allow SSH *before* `enable`, or you lock yourself out.

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing         # box must reach out (GitLab Runner, apt)
sudo ufw allow OpenSSH                   # port 22 — BEFORE enable
sudo ufw allow 80/tcp                    # HTTP (app)
sudo ufw allow 443/tcp                   # HTTPS (app)
sudo ufw enable
sudo ufw status verbose
```

GitLab Runner needs no inbound rule — it polls GitLab outbound.

For host Nginx, bind application container ports to loopback. This starter's
Compose file currently publishes `${WEB_PORT:-8000}:8000` on all interfaces;
replace that mapping in the deployment with `127.0.0.1:${WEB_PORT:-8000}:8000`.
Check the rendered `docker compose config` privately and verify reachability
from another machine. Docker-published ports can bypass ufw's normal filtering.
[Docker firewall guidance](https://docs.docker.com/engine/network/packet-filtering-firewalls/#docker-and-ufw).

A CDN-only origin can further restrict ports 80/443 to the provider's current
published IPv4/IPv6 ranges. Verify the ACME validation route before tightening
these rules; certificate renewal must still reach the origin through the CDN.

---

## 4. fail2ban

Auto-bans IPs that repeatedly fail SSH. Low risk with passwords off, but cuts
brute-force log noise.

```bash
sudo apt install -y fail2ban
sudo tee /etc/fail2ban/jail.local <<'EOF'
[sshd]
enabled = true
maxretry = 4
bantime = 1h
findtime = 10m
EOF
sudo systemctl enable --now fail2ban
```

Override in `jail.local`, never edit `jail.conf` (overwritten on update).
Verify: `sudo fail2ban-client status sshd`.

---

## 5. Automatic security updates

Auto-installs security patches (the #1 real-world breach vector).

```bash
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades      # answer "Yes"
```

Auto-reboot when a patch requires it (dev box — low traffic; pick a time no
pipeline runs):

```bash
sudo tee -a /etc/apt/apt.conf.d/50unattended-upgrades >/dev/null <<'EOF'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "04:00";
EOF
```

Verify: `cat /etc/apt/apt.conf.d/20auto-upgrades` shows both periodic keys = `"1"`.

---

## 6. Final checks

```bash
timedatectl                              # keep UTC — do NOT set a local zone (DST + log correlation)
sudo apt update && sudo apt full-upgrade -y
ls /var/run/reboot-required 2>/dev/null && sudo reboot
```

Servers stay on **UTC**; convert to local time at the application/UI layer.

---

## 7. Publish the application with managed HTTPS

Continue with [Nginx, HTTPS and certificate renewal](nginx-https-cdn.md).
Opening port 443 is not a completed TLS setup: each public hostname needs a
valid certificate, a proven renewal method, and a reload hook. Behind a CDN,
verify both the public edge and the origin connection.

Handoff is complete when the [infrastructure acceptance checks](README.md#handoff)
pass and the project's hostnames, renewal owner, monitoring and rollback are recorded.
