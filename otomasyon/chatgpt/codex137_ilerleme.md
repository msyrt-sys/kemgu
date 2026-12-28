# Dalga 137 · ilk gün kılavuzu

28 Aralık, 22.54 · Temiz taban `275a7aa0`, dal `codex/dalga137`. ARM64 konakta
x86_64 konuk, tek QEMU, seri make. Yalnız build altındaki geçici imajlar.
Tam takım ve uzak işlemler yok. Seçimi çalıştırmadan önce tabana göre
`python3 -B tools/kapi/kapi_secici.py --taban 275a7aa0` ile kontrol ettim.

## A · 23.02

- Aynı adlı dosyayı hem /ev hem /ram altında ikinci kez yazdım. İlk içerik
  korundu. FAT32 ve RAM hata metinleri farklı. Seri örneğe ikinci yazmayı ekledim.
- Kurulu konukta iki kilit tuşuyla da kilitledim ve örnek hesapla geri döndüm.
  US ardından Ctrl+Boşluk ile “iş” yazdım. Ctrl+Alt+Boşluk ile US, TR-F,
  TR-Q etiketlerini okudum. Masaüstünde F7 çöp, F4 klasör. Tam ekranda F7
  sonrasında FAT dizini ve cd başarılı. Pencereli bağımsız kip kaynak incelemesi.
- Tek komut ve girdi tablolarını teknik başvuruda tuttum. Sürücü belgesindeki
  ikinci uygulama listesini bağlantıyla değiştirdim. Dalga 27 örnek, yardım
  ve belge iddiaları geçti. Soğuk taban calistir_kilavuz 35 yanıtı eşleştirdi,
  218,9 sn duvar / 192,3 sn işlemci ile eski 180 sn sınırını aştı.
- `make -j1 test_secili TABAN=275a7aa0` belge bağlantılarını geçti,
  calistir_uretilenler altı bayat çıktı bildirdi. Türevler son ayrı commit
  için bekliyor. Yeni kapı dosyalarını eklerken eşlenmeyen yolun tam takım
  seçtiğini gördüm. Harita parçasını bu nedenle erkenden ekledim.

## B2 · 23.04

İlk gün sayfasını teknik başvurudan ve seri oturum ekinden ayırdım.
README ve kurulumdan doğrudan bağlantı verdim. Eski başvuru yolu
konuk dizini ve kabuk yardımının kaynağı olarak kaldı. 137 belge
envanteri ve bağlantılar geçti. İlk sayfa provasındaki USB imajında
Terminal 1, Düzenle, Kaydet: ve Kaydedildi pikselleri ile dosya okuması geçti.

## B3 · 23.07

14 sayfa, en uzunu 174 sözcük. Altı uygulamada ekran kesitleri, ayrı
hesap, ağ, saklama, ayarlar ve kapanış adımları, altı sorun. Türkçe
büyük İ ile başlayan iki bağlantı ilk kontrolde düştü. Çapaları
düzeltince 137 belgenin bağlantıları geçti. Donanıma yazılmadı.

## B4 · 23.09

Küçük USB'de 7/7 adım. Açılış, seçili menü satırı, başlıklar, yazı,
kayıt alanı, bildirim, kabuğa dönüş, notun bağımsız okuması ve temiz
kapanış geçti. Yerel derleme denemelerinin tümü 10 GB üstünde başlatıldı.
B sonunda aynı test_secili altı bekleyen türevde durdu.

## C · 23.11

Yedi bulgu, her biri için bugünkü yol ve küçük öneri. Gerçek tuşlarla
iki klasör arasında Ctrl+C ve Ctrl+V sonrası boş hedefi FAT üzerinden
doğruladım. F5 sonrası kopyayı okudum. UTC farkı +180, süreç seçimi
ve Kapat sonrası çalışan kabuk geçti. C sonunda test_secili aynı altı
türevde durdu. Kaynak ve konuk deneyi ayrımı bulgularda.
