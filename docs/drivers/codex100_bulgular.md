# Dalga 100 · H6 boşluk ölçümü

Taban `5638dc5e`. Kod değişikliğinden önceki inceleme. **Eksik** sözcüğü doğrulanmamış işi gösterir. X = `calistir_x86_kabul89`, E = `calistir_x86_ek89`. Bunlar QEMU kanıtıdır. H5 donanım, ağ ve uzun oturum kabulü bu dalın dışındadır.

| H6 maddesi | Var olan kapı ve kanıt | Ölçmediği iş |
|---|---|---|
| GOP ve seri kayıt | `calistir_x86_masaustu_pxe` hazır satırı, dört RGB özeti, `masa89_8s` tam HD | Eksik · 1366 genişlik ve dolgulu fiziksel satır, aynı kuraldan çevrimdışı karşılaştırma |
| Pencereler | `dalga42-cizim`, `dalga45-doseme` kenar ve köşeler, `calistir_arm_girdi89` iki giriş yolu | Eksik · x86'da on pencere, yüz kapanışın boş çerçeve farkı |
| Terminal | X echo, `dalga45-secim` girdi seçimi | Eksik · geçmişten panoya, kesme ve Türkçe sarılmış çıktının yeniden dizilmesi |
| Dosyalar | `dalga42-dosyalar` RAM'de taşıma ve silme, E diskte dolu ve iptal | Eksik · klasör oluşturma komutu yok, çakışma ve taşıma sonrası FAT doğrulaması |
| Düzenle | X Türkçe kayıt, `dalga43_masaustu.py` içindeki duzenle_kos ve duzenle_kapanis_kos değişim ve uyarı | Eksik · aynı dosyanın değiştir, geri al, yinele ve uyarı sonrası baytları |
| Görüntüleyici | X PNG, `dalga43-galeri` PNG, JPEG ve gezinme | Eksik · dosyadan açılan görüntüleyicide iki biçim için yakınlaştırma ve komşu dosya |
| Ayarlar | X ölçek ve kip iptali, E bozuk ayar, `dalga43-ayarlar` kalıcılık | Eksik · bütün değiştirilebilir satırlar için etki, ret ve ikinci açılış birlikte |
| Görev yöneticisi | X kendi PID reddi, `dalga43-gorev` çocuk sonlandırma ve grafik | Eksik · kabuk sayılarıyla aynı ölçümün karşılaştırması |
| Uygulama piksel kâhini | X altı başlık ve PSF kesitleri, PNG matrisi | Eksik · yukarıdaki işlerin ara ve son kareleri |
| Sekiz saat | `masa89_8s`, `calistir_x86_masaustu_dayanim_uzun` | Kısa tur sekiz saat kanıtı vermez. Uzun takım entegrasyona bırakıldı. |

## GOP ve seri kayıt

OVMF, 1366×768 için BILGI 5–8 alanlarında 1366, 768, 5464 ve 1 döndürdü. İlk denemede uygulama, Ayarlar menüsündeki altı kipte bulunmayan bu boyutu kullanmadı. Başlık doğru olsa da duvar ve çubuk yanlıştı. Başlangıç artık çizicinin desteklediği sınırlar içinde gerçek GOP boyutunu alıyor.

Bu makinedeki QEMU std VGA, 1366 isterken 1360 genişlik ve 5440 bayt adımla tarıyor. QMP ekran dökümü bu adımda aynı video belleğiyle eşleşti. Yerel 1366 kipinde dört özet GOP belleğini doğrular. Görünen tam 1366 alan için ek EFI deneyinde OVMF'nin gerçek 1920×1080 tamponunda ilk 1366×768 alanı kullandık. Satırın 554 piksellik kalanı dolgu. Bu deneyde hem QMP ekran dökümü hem GOP belleği modelle eşleşti. Fiziksel ekran sınanmadı.

`python3 -B tools/kapi/ekran100.py --uret` bağımsız PSF çiziminden üç kipin ilk karelerini hesaplar. `--gunluk DOSYA` tek açılışın çevrimdışı seri kaydını aynı hesapla karşılaştırır. Saat, ağ, pil ve bellek göstergeleri çubuk örneğinin dışında kalır. Çizim bölgeleri ve RGB sırası `tests/qemu/masa_ozet.py` içindedir.
