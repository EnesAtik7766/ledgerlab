# Observability

## Mimari

FastAPI Pods → Prometheus → Grafana

Prometheus, Kubernetes service discovery ile API Pod'larını keşfeder.
Her Pod'un /metrics endpoint'inden 15 saniyede bir veri toplar.

## Dashboard

- API Availability
- Request Rate
- HTTP 5xx Error Rate
- P95 Latency

Dashboard, Python scripti ile üretilir ve Kubernetes ConfigMap üzerinden provision edilir.

## Doğrulama

- Üç API Pod'u Prometheus tarafından keşfedildi.
- Üç target için up=1 doğrulandı.
- Grafana Dashboard açıldı ve grafikler veri gösterdi.

## Sınırlamalar

- Prometheus verileri geçici depolamada tutuluyor.
- Grafana PVC'si local-path kullanıyor.
- Cloud Shell Preview erişimi için ortama özel root URL ve CSRF hostname ayarı gerekiyor.
