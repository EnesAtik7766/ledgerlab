# LedgerLab

LedgerLab, DevOps ve Kubernetes pratiği yapmak amacıyla geliştirdiğim, örnek para transferi işlemleri sunan bir uygulama projesidir.

FastAPI ve PostgreSQL ile geliştirilen uygulama Docker ile paketlenir. GitHub Actions üzerinden test edilip GHCR'a yayımlanan image, GCP üzerinde çalışan K3s cluster'ında çalışır. Kubernetes kaynakları Argo CD ile Git üzerinden yönetilir.

Projenin odağı uygulamanın geliştirilmesi, dağıtılması, izlenmesi ve işletim süreçleridir.

> LedgerLab eğitim ve portföy amaçlı bir demodur. Gerçek para transferleri için tasarlanmamıştır.

## Özellikler

- Demo hesapların ve bakiyelerin görüntülenmesi
- Hesaplar arasında transfer oluşturulması
- Yetersiz bakiye ve geçersiz transfer kontrolleri
- PostgreSQL üzerinde hesap ve transfer verilerinin saklanması
- HTTP health ve database health endpoint'leri
- Prometheus için uygulama metrikleri

## Kullanılan Teknolojiler

| Alan | Teknolojiler |
|---|---|
| Application | Python, FastAPI |
| Database | PostgreSQL, SQLAlchemy |
| Container | Docker, Docker Compose |
| CI | GitHub Actions, pytest |
| Image Registry | GitHub Container Registry |
| Infrastructure | GCP Compute Engine |
| Orchestration | Kubernetes, K3s |
| GitOps | Argo CD, Kustomize |
| Monitoring | Prometheus, Grafana |
| Alerting | Alertmanager, Internal Webhook |
| Security | Kubernetes Secret, NetworkPolicy |
| Scaling | Horizontal Pod Autoscaler |

## Mimari

![LedgerLab Architecture](docs/screenshots/03-argocd-application.png)

Kubernetes manifestleri `k8s/` altında tutulur. Argo CD, bu dizindeki Kustomize yapılandırmasını GitHub üzerinden takip eder.

- API Pod'ları PostgreSQL'e bağlanır.
- Prometheus, API Pod'larının `/metrics` endpoint'lerini toplar.
- Grafana, Prometheus verilerini dashboard üzerinde gösterir.
- Prometheus alarm kurallarını değerlendirir ve Alertmanager'a gönderir.
- Alertmanager, test bildirimlerini cluster içindeki webhook'a yönlendirebilir.

[Ayrıntılı mimari diyagram](docs/architecture.md)

## Ekran Görüntüleri

### LedgerLab UI

![LedgerLab UI](docs/screenshots/01-ledgerlab-ui.png)

Demo hesapları, transfer işlemleri ve işlem geçmişi.

### Grafana Dashboard

![Grafana Dashboard](docs/screenshots/02-grafana-dashboard.png)

API availability, request rate, error rate ve P95 latency panelleri.

### GitHub Actions

![GitHub Actions](docs/screenshots/03-github-actions.png)

Test, Docker build ve image publish akışı.

## Yerel Kurulum

### Gereksinimler

- Git
- Docker
- Docker Compose

### 1. Repoyu klonla

```bash
git clone https://github.com/EnesAtik7766/ledgerlab.git
cd ledgerlab
```

### 2. Ortam değişkenlerini hazırla

```bash
if [ ! -f .env ]; then
  cp .env.example .env
fi
```

`.env` dosyasındaki değerleri yerel geliştirme ortamına göre kontrol et. Gerçek parolaları Git'e ekleme.

### 3. Servisleri başlat

```bash
docker compose up -d --build
docker compose ps
```

### 4. API'yi kontrol et

Docker Compose yapılandırmasındaki host portunu kullan. Projenin geliştirme ortamında API için `8001` portu kullanılabilir.

```bash
curl http://localhost:8001/health
curl http://localhost:8001/db-health
curl http://localhost:8001/accounts
```

Tarayıcıdan `http://localhost:8001` adresinde demo arayüzünü, `/docs` altında FastAPI Swagger UI'ı açabilirsin.

### 5. Servisleri durdur

```bash
docker compose down
```

Bu komut Compose servislerini durdurur. Veritabanı volume'unu silmek için ayrıca işlem gerekir.

## Testler

Python test ortamını hazırla.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
```

Testleri çalıştır.

```bash
.venv/bin/python -m pytest -v
```

PostgreSQL gerektiren testlerde `DATABASE_URL` değişkenini ayrı bir test veritabanına yönlendir. Canlı veritabanını testler için kullanma.

Testler transfer doğrulamalarını ve metrics endpoint'ini kapsar.

## CI ve GitOps

GitHub Actions, kod değişikliklerinde testleri çalıştırır. Başarılı pipeline sonrasında Docker image GHCR'a commit SHA tag'i ile yayımlanır.

Kubernetes Deployment, `k8s/api.yaml` içindeki image tag'ini kullanır.

Yeni bir image'ı deploy etmek için ilgili tag Git'teki manifestte güncellenir. Argo CD değişikliği takip ederek cluster'a uygular.

Argo CD yapılandırmasında automated sync ve self-healing açıktır. Automatic pruning kapalıdır.

## Kubernetes

Kubernetes kaynakları `k8s/` altında bulunur.

- API Deployment ve Service
- PostgreSQL StatefulSet ve persistent storage
- HPA
- Prometheus ve Grafana
- Alertmanager ve webhook receiver
- API ve PostgreSQL NetworkPolicy

Manifestleri kontrol etmek için

```bash
kubectl kustomize k8s
```

Cluster erişimi olan bir ortamda server-side dry-run yapılabilir.

```bash
kubectl apply --dry-run=server -k k8s
```

K3s sunucusunda gerektiğinde `sudo k3s kubectl` kullanılabilir.

### Cluster kontrolü

```bash
kubectl get pods -n ledgerlab
kubectl get hpa -n ledgerlab
kubectl get networkpolicy -n ledgerlab
```

Argo CD durumu

```bash
kubectl get application ledgerlab -n argocd
```

## Observability

FastAPI HTTP metriklerini `/metrics` endpoint'i üzerinden sunar.

Prometheus, Kubernetes service discovery ile API Pod'larını keşfeder. Grafana dashboard'u kodla üretilir ve ConfigMap üzerinden provision edilir.

Örnek PromQL sorguları

```promql
up{job="ledgerlab-api"}
```

```promql
sum(rate(http_requests_total{job="ledgerlab-api"}[5m]))
```

Alarm kuralları `monitoring/alerts.yml` içinde tutulur.

[Observability detayları](docs/observability.md)

## Yapılan Testler

### HPA

Kontrollü yük testinde API replica sayısı 3'ten 4'e çıktı. Yük sona erdiğinde tekrar 3'e döndü.

Deneyde 3588 başarılı istek ve 0 hata kaydedildi. CPU hedefi deney sırasında geçici olarak %35'e ayarlandı.

[HPA test raporu](docs/hpa-test.md)

### NetworkPolicy

API'nin PostgreSQL'e erişimi doğrulandı. Webhook Pod'undan PostgreSQL'e ve API'ye yapılan bağlantı denemeleri engellendi.

Prometheus'un API metriklerini toplamaya devam ettiği kontrol edildi.

### Alerting

Prometheus'tan Alertmanager'a test alarmı ulaştı.

Alertmanager'ın cluster içindeki webhook'a bildirim göndermesi ayrıca test edildi.

### Backup ve Restore

PostgreSQL yedeği ayrı bir test veritabanına geri yüklendi. Hesap sayısı, toplam bakiye ve transfer sayısı karşılaştırıldı.

[Restore test raporu](docs/restore-test.md)

## Güvenlik

- Veritabanı parolası Kubernetes Secret üzerinden sağlanır.
- API ve PostgreSQL ingress trafiği NetworkPolicy ile sınırlandırılır.
- Servisler ClusterIP olarak tanımlanır.
- Grafana admin parolası Git'te tutulmaz.
- Gerçek kimlik bilgileri ve erişim token'ları repoya eklenmez.

## Sınırlamalar

- Uygulama demo amaçlıdır ve kullanıcı authentication mekanizması içermez.
- PostgreSQL tek instance olarak çalışır.
- `local-path` storage node diskine bağlıdır.
- Prometheus geçici depolama kullanır.
- Harici ve otomatik bir backup sistemi henüz yapılandırılmadı.
- Webhook testi cluster içinde gerçekleştirilir.
- Üretim ortamı için ek güvenlik, veri bütünlüğü ve yüksek erişilebilirlik çalışmaları gerekir.

## Proje Dokümantasyonu

- [Mimari](docs/architecture.md)
- [Observability](docs/observability.md)
- [HPA Testi](docs/hpa-test.md)
- [Backup ve Restore](docs/restore-test.md)

## Projede Gördüklerim

Bu projede uygulama geliştirmesinden Kubernetes işletimine uzanan bir akışı uyguladım.

Özellikle aşağıdaki konularda pratik kazandım.

- CI pipeline ve container image yönetimi
- Kubernetes rollout ve self-healing
- NetworkPolicy ile erişim sınırlandırma
- PromQL ile uygulama metriklerini inceleme
- Alarm oluşturma ve webhook routing
- Argo CD ile configuration drift düzeltme
- PostgreSQL backup ve restore doğrulama

## Sonraki Geliştirmeler

- İzole test ortamında dolu transfer kayıtlarıyla restore testi
- Harici backup ve retention politikası
- Daha kapsamlı authentication ve yetkilendirme
- API image tag güncellemelerinin otomasyonu
