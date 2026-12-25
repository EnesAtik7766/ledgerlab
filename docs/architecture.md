# LedgerLab Mimarisi

~~mermaid
flowchart TD
    Git[GitHub] --> CI[GitHub Actions]
    CI --> Registry[GHCR]
    Argo[Argo CD] -->|Git fetch| Git
    Argo -->|Sync| K8s[K3s]
    K8s --> API[FastAPI Pods]
    API -->|Image pull| Registry
    API --> DB[(PostgreSQL)]
    Grafana --> Prometheus
    Prometheus -->|Scrape metrics| API
    Prometheus --> Alertmanager
    Alertmanager --> Webhook[Internal Webhook]
~~

## Güvenlik

- PostgreSQL ve API erişimi NetworkPolicy ile sınırlandırıldı.
- Veritabanı parolası Kubernetes Secret üzerinden sağlanıyor.
- Grafana ve Prometheus ClusterIP üzerinden erişilebilir.
- Argo CD otomatik sync ve self-healing kullanıyor.

## Sınırlamalar

- PostgreSQL tek instance olarak çalışıyor.
- Prometheus verileri geçici depolamada tutuluyor.
- Alertmanager bildirim testi cluster içinde gerçekleştirildi.
