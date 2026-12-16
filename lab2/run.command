#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
[[ -x "$chrome" ]] || { echo "Для снимков и PDF нужен Google Chrome."; exit 1; }
docker info >/dev/null || { echo "Запустите Docker Desktop и повторите запуск."; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export ANSIBLE_NOCOLOR=1
if ! docker compose up -d --build --wait; then
    docker compose logs --tail 50 server >&2
    exit 1
fi
server() { docker compose exec -T -e ANSIBLE_NOCOLOR=1 server "$@"; }
server ansible my_servers -m ping | tee "$tmp/ping.txt"
server ansible-playbook file_demo.yml --diff | tee "$tmp/file.txt"
server test ! -e /tmp/adm-lab2-demo.txt
echo 'test ! -e /tmp/adm-lab2-demo.txt -> OK' >> "$tmp/file.txt"
server ansible-playbook caddy_deploy.yml | tee "$tmp/deploy.txt"
server ansible-playbook caddy_deploy.yml | tee "$tmp/repeat.txt"
grep -Eq 'changed=0[[:space:]]' "$tmp/repeat.txt"
server cat /var/lib/caddy/data/caddy/pki/authorities/local/root.crt > "$tmp/root.crt"
url=https://localhost:8443/
curl --retry 5 --retry-connrefused --cacert "$tmp/root.crt" -fsS -D "$tmp/headers.txt" "$url" -o "$tmp/page.html"
grep -qi '^X-Lab-Number: 2' "$tmp/headers.txt"
grep -Fq 'Hello world!' "$tmp/page.html"
server tail -1 /var/log/caddy/access.log > "$tmp/access.json"
python3 -c 'import json,sys; e=json.load(open(sys.argv[1])); assert e["status"]==200 and e["request"]["uri"]=="/" and e["request"]["tls"]' "$tmp/access.json"
# Trust only this server key for the temporary Chrome profile.
pin=$(openssl s_client -connect localhost:8443 -servername localhost </dev/null 2>/dev/null | openssl x509 -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | openssl base64 -A)
python3 report/build.py "$tmp" "$chrome" "$pin"
echo "Готово: lab2/Ansible_Caddy_Lab2.pdf"
