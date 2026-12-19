# Dalga 64 ilerleme günlüğü

Spark (aarch64), GNU Make 4.3, başlangıç 19 Aralık 18.29. Dalga 63 üzerine bırakılan 6a8043e5 korundu.
Seçici her adımda önceki bölümün son commit’ine göre çalışır. Seçili koşularda kullanıcı ELF önbelleği açık.
Bölüm test komutu `make -f tests/drivers/Makefile.drivers test-dalga64`. Sayılar seçicinin doğrudan hedef sayılarıdır.

1. **Profil.** Dalga 63 ham kaydından 25 hedef, gerçek Spark koşusu, süreç türüne göre süreler [profilde](codex64_profil.md). İki birim testi. QEMU sınıfını diğer yaptığımda sınıflandırma testi rc=1. İlk başlatmada Python döngü değişkeni ayrılmış kelimeydi, düzelttim ve ölçümü baştan aldım.

- **1** · 25 hedef ve önkoşulları rc=0 · Seçici 5 hedef, rc=0 · 18.49

- **2** · 21 dizin, 1.406 tekrar. Tek dosya özeti değişince küme eşitliği bozuldu · Seçici 2 hedef, rc=0 · 18.51

- **3** · 12 uyku noktası, eksik çağrı sayımı reddedildi · Seçici 2 hedef, rc=0 · 18.53

- **4** · GNU Make 4.3 ile gerçek önkoşul gecikmesi ve küçük örnekte gecikmeyi geri getiren boş tarif iptali ölçüldü · Seçici 2 hedef, rc=0 · 18.55

- **5** · 26 boş tarama tarifi. Sekiz hedefin birinde kasıtlı hata ile 8/8 çalıştı, rc=2. Tarama üretimi kapatılınca birim testi rc=1. Takım ölçümü aşağıda · Seçici 4 hedef, rc=0 · 18.57

- **6** · İki program × iki derleyici, kapalı 2,254 sn, boş 2,220 sn, isabet 0,291 sn. Aynı boydaki kaynağı değiştirince iki derleyici yeniden üretti. Birleşik girdi anahtardan çıkarılınca yanlış isabet, rc=1 · Seçici 8 hedef, rc=0 · 19.00

- **7** · QMP bağlantısı ve stream yanıtı aynı 10 sn içinde. 7 tur medyan TCG 118→97 ms, ARM KVM 135→133 ms. Beklenen 60 baytın içeriğini kaydırınca paket denetimi kırmızı · Seçici 4 hedef, rc=0 · 19.03

- **8** · 640×480 karşılaştırma, 15 tur medyan. Tek fark 42,88→4,45 ms, tam fark 45,34→4,89 ms, eşit kare 4,45→3,51 ms. Mavi kanalı çıkarınca fark testi rc=1. ARM önkoşulunda 5 üst bellek bildirimi 7. bölümün 1 GiB yapılandırmasına ait · Seçici 7 hedef, rc=0 · 19.06

- **9** · 219 kök, en uzun bağımlılık zinciri. 14 koşucu testi. Zincir hesaptan silindiğinde seri ve paralel sırası yanlış, rc=1 · Seçici 5 hedef, rc=0 · 19.08
