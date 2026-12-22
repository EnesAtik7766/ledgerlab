# LedgerLab

LedgerLab, hesap bakiyelerini ve para transferlerini simüle eden bir öğrenme projesidir.
Gerçek bir bankaya veya ödeme sağlayıcısına bağlanmaz ve gerçek para kullanmaz.

## Özellikler

- Demo hesap bakiyelerini görüntüleme
- Demo hesaplar arasında transfer simülasyonu
- Yetersiz bakiye durumunda transferi reddetme
- Transfer geçmişini bellekte tutma
- API davranışlarını pytest ile kontrol etme
- Push ve pull request sonrasında GitHub Actions ile testleri çalıştırma

## Mimari

```mermaid
flowchart LR
    Browser[Tarayıcı arayüzü] -->|HTTP istekleri| API[FastAPI]
    API -->|Demo verisi| Memory[(Bellekteki veri)]
    CI[GitHub Actions] -->|pytest çalıştırır| Tests[API testleri]
    Tests --> API
```

## Windows'ta yerel çalıştırma

Python 3.14 gereklidir.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Demo arayüzünü `http://127.0.0.1:8000/` adresinde aç.

Etkileşimli API dokümantasyonu:
`http://127.0.0.1:8000/docs`

## Testleri çalıştırma

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## API endpoint'leri

| Method | Endpoint | Açıklama |
| --- | --- | --- |
| GET | `/health` | API'nin yanıt verdiğini kontrol eder |
| GET | `/accounts` | Demo hesapları ve bakiyeleri listeler |
| POST | `/transfers` | Transfer simülasyonu yapar |
| GET | `/transfers` | Simüle edilen transferleri listeler |

Transfer tutarları tam sayı kuruş olarak gönderilir. Örneğin `10000`,
`100 TL` anlamına gelir.

## Mevcut sınırlamalar

Bu proje bir öğrenme simülatörüdür. Demo verileri uygulama belleğinde tutulur;
sunucu yeniden başladığında bakiyeler ve transfer geçmişi sıfırlanır.
Authentication yoktur ve gerçek finansal işlemler için uygun değildir.

PostgreSQL, deployment, networking, observability ve daha güçlü transfer
garantileri projenin sonraki aşamalarında ele alınacaktır.
