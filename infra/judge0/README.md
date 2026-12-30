# Judge0 CE 1.13.1 Isolated VM Setup (Ubuntu 22.04)

Judge0 CE `< 1.13.1` has critical sandbox-escape CVEs, and `1.13.1` requires **cgroup v1** on Ubuntu 22.04. Run this stack on a dedicated Linux VM — never on Windows, WSL2, macOS, or the main API/DB host.

## 1. Switch Ubuntu 22.04 to cgroup v1

1. Edit `/etc/default/grub` and add `systemd.unified_cgroup_hierarchy=0` to `GRUB_CMDLINE_LINUX`:
   ```bash
   sudo sed -i 's/GRUB_CMDLINE_LINUX="/GRUB_CMDLINE_LINUX="systemd.unified_cgroup_hierarchy=0 /' /etc/default/grub
   sudo update-grub
   sudo reboot
   ```
2. After reboot, verify cgroup v1 is active (`stat -fc %T /sys/fs/cgroup` should print `tmpfs`, not `cgroup2fs`).

## 2. Rotate Secrets and Start Judge0

```bash
cd infra/judge0
./init_conf.sh
docker compose up -d
```

`init_conf.sh` copies `judge0.conf.example` to `judge0.conf` with `chmod 600`, generates unique 64-char hex secrets for `AUTHN_TOKEN`, `POSTGRES_PASSWORD`, and `REDIS_PASSWORD`, and verifies `ENABLE_NETWORK=false` and `ALLOW_ENABLE_NETWORK=false`.

Port `2358` is bound to `127.0.0.1` only (`127.0.0.1:2358:2358`) — never expose it on `0.0.0.0`. Connect from the API host over a private VPC interface, Tailscale, or SSH local port forward (`ssh -N -L 2358:127.0.0.1:2358 <judge0-vm>`).

## 3. Live Containment & Reference Suite Gate (P2-02)

```bash
cd apps/api
JUDGE0_URL=http://127.0.0.1:2358 JUDGE0_AUTH_TOKEN="<AUTHN_TOKEN>" \
  .venv/bin/python -m app.execution.containment --validate-suites ../../content/test_suites
```

This runs all 6 malicious-code containment probes (`fork_bomb`, `memory_bomb`, `infinite_loop`, `network_egress`, `file_flood`, `post_attack_health`) and validates all 30 Python/Java/C++ reference solutions against the live Judge0 VM.

```bash
TOKEN="<your-AUTHN_TOKEN>"
# Language 62 = Java (OpenJDK 13.0.1 in Judge0 CE 1.13.1)
curl -s -X POST "http://127.0.0.1:2358/submissions?base64_encoded=false&wait=true" \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: $TOKEN" \
  -d '{
    "language_id": 62,
    "source_code": "public class Main { public static void main(String[] args) { System.out.println(\"hello judge0\"); } }"
  }'
```

