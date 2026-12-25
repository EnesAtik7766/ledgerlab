from pathlib import Path
from textwrap import indent

manifest = Path("k8s/prometheus.yaml")
rules = Path("monitoring/alerts.yml").read_text().rstrip()

content = manifest.read_text()
marker = "\n---\napiVersion: apps/v1\nkind: Deployment"

if content.count(marker) != 1:
    raise SystemExit("Deployment başlangıcı bulunamadı.")

head, tail = content.split(marker, 1)

if "\n  alerts.yml: |" in head:
    head = head.split("\n  alerts.yml: |", 1)[0]

if "    rule_files:" not in head:
    anchor = "    scrape_configs:"
    if anchor not in head:
        raise SystemExit("scrape_configs bulunamadı.")

    head = head.replace(
        anchor,
        "    rule_files:\n"
        "      - /etc/prometheus/alerts.yml\n\n"
        + anchor,
        1,
    )

head += "\n  alerts.yml: |\n" + indent(rules, "    ")
manifest.write_text(head + "\n" + marker.lstrip("\n") + tail)

print("Prometheus manifesti güncellendi.")
