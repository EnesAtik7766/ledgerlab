# PostgreSQL Backup ve Restore Testi

## Yöntem

- pg_dump ile custom format yedek alındı.
- pg_restore --list ile arşivin okunabilirliği doğrulandı.
- Yedek ayrı bir test veritabanına geri yüklendi.
- Test veritabanı işlem sonunda temizlendi.

## Sonuç

| Kontrol | Kaynak | Restore |
|---|---:|---:|
| Hesap sayısı | 2 | 2 |
| Toplam bakiye (kuruş) | 430000 | 430000 |
| Transfer sayısı | 0 | 0 |

API /db-health kontrolü başarılı oldu.

## Sınırlamalar

- Test sırasında transfer kaydı bulunmuyordu.
- Yedek VM üzerindeki geçici dizinde tutuldu.
- Node kaybına karşı harici yedekleme henüz yapılandırılmadı.
