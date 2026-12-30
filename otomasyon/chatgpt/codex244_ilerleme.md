# Dalga 244 · Linux kurulumu

30 Aralık 2026, İstanbul. Başlangıç 16.05, dalın ilk kaydı b1757894b,
karşılaştırma tabanı h0/k119-onar (f88e6c9c5). Konak aarch64, Clang 18.1.3.
Bölüm denemeleri `/home/msyrt/sinirli.sh python3 -IB tests/kurulum244/kapi.py` altında.
Seçimi önce `python3 -B tools/kapi/kapi_secici.py --taban h0/k119-onar`
ile okudum. Tam takım seçilirse paralel koşum eki gereği çalıştırmadım.
Bozmalar tek eşleşme sayılarak uygulandı, her seferinde özgün baytlar geri kondu.
- [x] 16.07.52 · 1 · İki bağımsız üretim aynı, 62 üye, 50 modül, 1788084 bayt. Geçici yolu sürüme katma ve fft.kem eksiltme ayrı ayrı rc=1. Seçim test_tumu.
- [x] 16.08.35 · 2 · 63 üye. Kurma, tekrar, kaldırma, mevcut dosya ve kırık bağ, değişmiş örnek ile ek not geçti. Kurucu kopyasında dosya reddini kaldırma ve notu silme rc=1. Seçim test_tumu.
- [x] 16.09.21 · 3 · Gerçek Clang 18, eksik Clang, 14.0 ve okunamayan sürüm, eksik LLD. Denetleme Clang olmadan geçti. 15→14 eşiği, eksik araç ve sürüm tanısı bozmaları ayrı ayrı rc=1. Seçim test_tumu.
- [x] 16.10.53 · 4 · Landlock altında 17 kılavuz satırı, 42/42, 1/3, 27/36 ve kaldırma sonrası proje geçti. Yanlış giriş dosyası 1/3/42 ile, dolu ev yalıtım hatasıyla rc=1. Seçim test_tumu. İlk Gün öncesi belge154 atölyede 7 hatayla kırmızı.
- [x] 16.11.49 · 5 · VSIX dosya listesi, dil ve gramer, kullanıcı ayarı, kurulu sunucuyla initialize ve shutdown geçti. Yanlış dil, yanlış yol ve LSP yerine sürüm yanıtı ayrı ayrı rc=1. Seçim test_tumu.
- [x] 16.12.09 · 6 · Sürücü alt yapımından 4,43 sn, 66 üye. tutar.kem adını bozunca make rc=2, eksik yol bildirildi. Harita denetimi kayıt sonrasında.
- [x] 16.14.09 · Harita · Yinelenen İlk Gün ve VSIX desenleri ayrıldı. test_secili TABAN=h0/k119-onar 7 kapı seçti, 8 sn sonra bekleyen yüzey haritasında durdu. Tur 2 · İlk kapının kaçırdığı 3/3 bozma şimdi rc=1. Biçimleyiciyi etkisizleştirme, Clang eşiğini 16 yapma, istemciye --help verme. İlk denemede ver 21 çıkış koduydu, yazdıran ve sıfır dönen örnekle çıktıyı ayrıca ölçtüm.
- [x] 16.15.03 · Tur 3 · Önce 0/3, sonra 3/3 yakalandı. Biçim denetiminin sürekli sıfır dönmesi, sürüm sorgusu hatasını yok sayma ve düzeltme yerine bozuk metin yollama rc=1. Olumlu koşum 6,9 sn. Seçim aynı 7 kapı.
- [x] 16.18.21 · Son okuma · Yardımda eksik bicim komutu ve özeti de yenilenmiş farklı modül baytları rc=1. 50 modül tek tek doğrulandı. Sürüm143 144 sn, 89 ve 8 üye, iki mimari, 34 kurtarma denemesi geçti. İki skipped 0 satırı dışında atlama izi yok.

## Kapanış denetimleri

`/home/msyrt/sinirli.sh` altında seri `make -j1`. İlk saat hedefi ve
lint için `-f tests/drivers/Makefile.drivers`, 143 için
`-f Makefile -f tests/drivers/mk/143-surum.mk -f tests/drivers/mk/153-editor.mk`,
154 ve 178 için kök yapımın ardından ilgili `154-belge.mk` ve
`178-kapi.mk` dosyalarını kullandım. Günlükler bu ağacın
`build/244-*.log` dosyalarında. Süreler saniye, hız kıyası değil.

| Hedef | Sonuç | Ölçüm |
|---|---|---|
| paket244 ve calistir_kurulum244 | 0 | Birlikte 7 sn. 66 dosya, 50 modül, iki bağımsız üretim aynı. |
| calistir_surum143 | 0 | 144 sn. QEMU aarch64 ve x86_64 sıralı. Tek açılış, paket143 ve kapanış. |
| calistir_lsp168 | 0 | 2 sn. 20.000 değişiklik, 101 örnek, 0,00 B/adım. |
| calistir_belge154 | 2 | 6 sn. İlk Gün değişmeden önce ve sonra aynı yedi satır. C244-001. |
| calistir_sabotaj158 | 0 | 3 sn. 1101 kayıt, 374 çözülemeyen, 0 hata. Envanter güncel. Geniş takım yaş kaydı yok. |
| calistir_kapi_kayit | 0 | 3 sn. 1219 canlı satır, 1048 farklı kapı, 94 gerekçeli istisna. |
| calistir_kapi178 | 0 | 3 sn. 10 test ve 4 kırmızı karşı örnek. |
| calistir_kapi_kapsam | 0 | 1 sn. 631/631 çağrı kalıbı. |
| calistir_uretilenler | 0 | lint önkoşulu, 65 dosya güncel. |
| calistir_belge_baglari | 0 | 1 sn. 160 belge. |
| calistir_tarif_tasinabilir | 0 | 211 dosya. |
| lint | 0 | 10 sn. |

İlk Gün zaten 220 envanterinde. Yeni kılavuz araçlar altında olduğu için
kök ve belgeler dizinlerini sayan 244 envanteri yalnız başlık içeriyor.
İlk denemedeki yinelenen kayıt çıkarılınca bağlantılar geçti.
Yüzey haritası yalnız kapanışta `python3 -B tools/kapi/yuzey_haritasi.py --yaz`
ile üretildi. Kayıt sayısı 469'dan 470'e çıktı.

Arşiv `build/kemgu-ilk-1.0.0-aday1-aarch64-linux.tar.gz`, 1794649 bayt.
SHA-256 `515739be7db4fcbb1e1589ab42021656da29820d7a03ee438f799bf84a27964a`.

Son `make -j1 test_secili TABAN=h0/k119-onar` sekiz hedef seçti.
395 sn, rc=2, atlama 0. BELGE15 QEMU'da 8 kaynak ve 178 komut geçti.
`calistir_chatgpt_kopru` kart ve 323 test geçti. 325 CHATGPT_DOGRULA OK
satırı var. Kapı kaydı, seçici ve SENARYO167 (374 betik, 228 senaryo)
geçti. Konak şemsiyesi HIZ175 tablo ölçümünde durdu. Bu yüzden
kurulum244 sonucunu doğrudan koşumdan aldım. HIZ175'i taban ve dal
ile ayrı çalıştırınca iki kez rc=1 ve aynı 0/0/1 sayaçları çıktı.
İki günlük bayt bayt eşleşti. Ayrıntılar C244-002 kaydında.

Tam, geniş ve dayanıklılık takımları koşulmadı. Dal aynı kaldı.
Yalnız yerel kayıtlar oluşturuldu. Kapsam denetimi görev kaydına göre
16 yol, h0/k119-onar'a göre ayrıca Claude'un değişmeyen görev dosyası.
Toplam 21 ayırt edici bozma kırmızı. Derleyici ayrışması gözlenmedi.

Kapanış 16.27 TSİ, yaklaşık 22 dakika.
