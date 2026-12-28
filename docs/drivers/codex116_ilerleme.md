# Dalga 116 ilerleme

28 Aralık 2026, İstanbul saati. Taban `5e50d3b8`, dal `codex/dalga116`. A bölümü başka çalışmaya ayrıldı. Geniş koşum için yalnız `kc114/build/g116` altındaki tablo ve günlükler okundu.

## B · Kabuk eşliği

- 11.22 · G200 için ARM64’teki `ael_cocuklari_ayir` ve `av_oksuz_adim` ile G242 için `av_kesme` zaten vardı. `ael_dilimler` değişmedi.
- 11.26 · Aynı `surec108.kem` zinciri ARM64’te geçti. Eski x86_64 imajında A, B’yi bekledi, C’nin kaydı `3 bitti surec108.elf 2` olarak kaldı. A’nın beş saniyelik sınırı doldu ve çıkış 14 oldu. Öksüz biti ve havuz iadesi birlikte denetlenerek hem çocuk önce hem ebeveyn önce bittiğinde kayıt toplanıyor.
- 11.27 · Eski x86_64 imajı HTTP 200 döndürdü fakat seri 0x03 sonrasında 60 saniye içinde istem dönmedi. Ön plan bekleyişine seri iptal eklendi. Kabuğun arka plan beklemesi 130, kesilen ön plan 143 döndürüyor.
- 11.30 · ARM64 komut zinciri için ortak `kb_zincir` kullanıldı. Betik hatalarının kaynak satırı, x86_64’teki `boru_kahin.py` ve deneme dosyalarının satırlarıyla denetlendi. Boruda x86_64 için `cat` adı `kedi.elf` ile çözüldü. İki konukta da aynı statik QEMU kullanıcı ağı ayarlandı.
- 11.35 · QMP ile komut başına örneklemede x86_64 ilk DNS yüklemesinde 44.715 → 44.710 boş çerçeve görüldü. `ag_dns_s_kur` ilk yüklemede beş çerçeve ayırıyor. İkinci açılış ve kapanış eklendi. G200 ve G242 sonlarında 44.710 → 44.710 ölçüldü.
