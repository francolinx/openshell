#!/usr/bin/env bash
# Everything this project needs, on one Linux machine with Docker and a kernel that has Landlock v3 or newer.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"

echo "== OpenShell CLI and gateway (0.0.111)"
pip install --quiet "openshell==0.0.111"
docker pull ghcr.io/nvidia/openshell/gateway:0.0.111
docker pull ghcr.io/nvidia/openshell/supervisor:0.0.111
id=$(docker create ghcr.io/nvidia/openshell/supervisor:0.0.111)
sudo mkdir -p /opt/openshell-bin
docker cp "$id":/openshell-sandbox /opt/openshell-bin/openshell-sandbox && docker rm "$id"
sudo chmod 755 /opt/openshell-bin/openshell-sandbox

echo "== gateway, with mutual TLS"
mkdir -p ~/.config/openshell
openshell-gateway generate-certs --output-dir ~/.local/state/openshell/tls --server-san host.openshell.internal
cat > ~/.config/openshell/gateway.toml <<TOML
[openshell]
version = 1
[openshell.gateway]
compute_drivers = ["docker"]
[openshell.drivers.docker]
supervisor_bin = "/opt/openshell-bin/openshell-sandbox"
TOML
(OPENSHELL_LOCAL_TLS_DIR=~/.local/state/openshell/tls openshell-gateway --config ~/.config/openshell/gateway.toml &)
sleep 3
openshell gateway add https://127.0.0.1:17670 --local --name openshell
openshell status

echo "== the sandbox image the agent runs in"
docker build -t column-sandbox:1 "$HERE/sandbox"

echo
echo "Ready. Run the comparison:"
echo "  python3 -m column.run --openshell      # the AI-written skill inside OpenShell"
echo "  python3 -m column.run --no-openshell   # the same file, nothing enforcing"
echo "  python3 -m column.report               # the table"
