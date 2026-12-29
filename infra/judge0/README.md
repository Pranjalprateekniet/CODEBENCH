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

## 2. Configure and Start Judge0

```bash
cd infra/judge0
cp judge0.conf.example judge0.conf
# Edit judge0.conf and replace AUTHN_TOKEN, POSTGRES_PASSWORD, and REDIS_PASSWORD
docker compose up -d
```

Port `2358` is bound to `127.0.0.1` only (`127.0.0.1:2358:2358`), so it is unreachable from the public internet. Tunnel or restrict access to the backend host via private VPC/SSH.

## 3. Smoke Test (Hello-World Java)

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

