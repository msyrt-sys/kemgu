# Dalga 120 ilerleme kaydı

28.12.2026, İstanbul. Çalışma dalı `codex/dalga120`. İlk commit `dbfd0239`, üstü yalnız görev metniyle ayrılan Dalga 116 tabanı `b20592e1`. Bölüm seçimi için `make -j1 test_secili TABAN=dbfd0239`. Tam takım ve geniş takım çalıştırılmadı. Fiziksel bağlantı yok.

## A · H6

- Üründe `ks_masa_muhurle` imzalı `KEMGU/MASA.CFG` içinden otomatik açılışı seçer. `ksv_masa_hazir` boyutu ve `ksv_masa_bolgeleri` RGB karmalarını bildirir. `ksv_kayit_komut` olayları kuyruğa koyar. `tools/g6/kabul.py` açılışta kabuğu, `tools/kosucu/kabul87_kos.py` isteğe bağlı seri olayları izler. `tools/yuk/masa107.py` iki terminali karşılaştırır. Altı uygulamanın bağımsız beklentileri, sıralı iletim ve kayıp kararı eksikti.
- Yalnız geçici kabul derlemesinde bu kuyruğa olay eklenir. Okuma, masaüstü tekrar olay bekleyene dek ertelenir. İç disk ve USB yazma girişimleri blok sayacından sonra reddedilir. İmzalı kök salt okunur. Ürünün kaynak ve derleme tarifleri değişmedi. [Fiziksel prova tarifi](codex120_g6_kosu.md).
- 15.16 · `make -j1 calistir_masa_kabul120` 112,30 sn. q35 OVMF, e1000e, xHCI, PXE, 1 vCPU 800×600 ve 6 vCPU 1024×768. Her açılışta 21 gerçek GOP bölgesi ve ayrıca konuk belleğinde 4 boyut × 2 biçim, satır başına 13 dolgu pikseli. QMP iki açılışta da NVMe 5, USB 19 okuma, yazma 0. Karma, odak sırası, Türkçe glif ve yazma sabotajları sağlaması yenilenince kırmızı. Satır kaybı, bozuk sağlama ve yarım kayıt ölçülmedi.
- 15.17 · Bölüm seçimi 5 hedef. Köprü 322 test, kayıt 930 kapı, QEMU belleği 248 kapı. Koşucu 58 birim testinde bir koşullu atlama. Seçim güncellenmemiş iki haritada durdu (rc 2). Üretilenleri en sonda yenileme kuralı nedeniyle kapanışta tekrarlanacak.
