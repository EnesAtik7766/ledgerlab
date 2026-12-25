import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
datasource = {"type": "prometheus", "uid": "ledgerlab-prometheus"}

requests = 'rate(http_requests_total{job="ledgerlab-api"}[5m])'
errors = 'rate(http_requests_total{job="ledgerlab-api",status="5xx"}[5m])'

definitions = [
    ("API Availability", 'sum(up{job="ledgerlab-api"})', "short"),
    ("Request Rate", f"sum({requests})", "reqps"),
    (
        "Error Rate",
        f"(sum({errors}) or vector(0)) / clamp_min(sum({requests}), 0.000001)",
        "percentunit",
    ),
    (
        "P95 Latency",
        'histogram_quantile(0.95, sum by (le) '
        '(rate(http_request_duration_seconds_bucket{job="ledgerlab-api"}[5m])))',
        "s",
    ),
]

panels = []

for index, (title, query, unit) in enumerate(definitions):
    panels.append({
        "id": index + 1,
        "title": title,
        "type": "stat" if index == 0 else "timeseries",
        "datasource": datasource,
        "gridPos": {
            "x": (index % 2) * 12,
            "y": (index // 2) * 8,
            "w": 12,
            "h": 8,
        },
        "targets": [{
            "refId": "A",
            "expr": query,
            "datasource": datasource,
        }],
        "fieldConfig": {
            "defaults": {"unit": unit},
            "overrides": [],
        },
    })

dashboard = {
    "uid": "ledgerlab-overview",
    "title": "LedgerLab API Overview",
    "schemaVersion": 39,
    "timezone": "browser",
    "refresh": "15s",
    "time": {"from": "now-1h", "to": "now"},
    "panels": panels,
}

dashboard_json = json.dumps(dashboard, indent=2) + "\n"
(root / "dashboards/ledgerlab.json").write_text(dashboard_json)

provider = """apiVersion: 1
providers:
  - name: LedgerLab
    type: file
    disableDeletion: true
    editable: false
    options:
      path: /etc/grafana/provisioning/dashboards
"""

configmap = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {
        "name": "grafana-dashboard-files",
        "namespace": "ledgerlab",
    },
    "data": {
        "provider.yaml": provider,
        "ledgerlab.json": dashboard_json,
    },
}

(root / "k8s/grafana-dashboard-configmap.json").write_text(
    json.dumps(configmap, indent=2) + "\n"
)

print("Dashboard ve ConfigMap oluşturuldu.")
