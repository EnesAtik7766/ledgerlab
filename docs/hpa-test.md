# HPA Load Test

## Deney

- API başlangıç replica sayısı: 3
- Maksimum replica sayısı: 4
- Deney sırasında CPU hedefi: %35
- Normal CPU hedefi: %60
- Test süresi: yaklaşık 120 saniye
- Endpoint: GET /accounts

## Sonuç

- Başarılı istek: 3588
- Hatalı istek: 0
- Scale-up: 3 → 4
- Yük sonrasında CPU kullanımı: %3–4

Scale-down başarılı. HPA, 4 replikadan 3 replikaya döndü.

## Sınırlamalar

Bu deney HPA davranışını doğrulamak için yapıldı.
Üretim kapasitesini veya ideal CPU hedefini belirlemek için yeterli değil.
