# Dalga 93 · İlerleme

Taban `origin/entegre/86-90` (66ae80ac), görev a500e61d. Linux ARM64
üzerinde en çok iki yerel QEMU, en çok dört make işi. 25 Aralık ekine
göre tam takımlar entegrasyonda. Saatler İstanbul saatidir.

## A · H4, H5 ve H6

- 04.05'te ayrı kaynak kopyalarıyla ilk denemeler. Masaüstünün beşinci
  turunda Ayarlar kapanışı eşitlik denetimi durdu. HLT koşulu eklenince
  kısa prova 24 tur ve 62,426 saniye, 94.141 boş çerçevenin tümü geri
  geldi. Hizmetin üç dakikalık ön kaydı, ek QMP alanlarından önceki
  biçimde. Ön kayıtlar kabul süresine katılmadı.
- 04.09'da kullanıcı systemd birimleriyle iki ayrı 480 dakika başlatıldı.
  Her birinin kaynakları, araçları, imajları ve günlükleri kendi build
  dizininde. İki kopyada da k.elf SHA-256
  `a582aa945a89256ec15a9753944d886055376fb2d24df7b0963e4dd17e91957d`.
  H6, `make -j1 masa89_8s` için kopyalanan kemgu ve codegen'i kullandı.
  Hizmet `tools/kosucu/kabul87_kos.py --dakika 480` ile yalnız
  127.0.0.1 üzerindeki üç test eşine erişti.
- 04.12 · `make -j1 calistir_kabul_egilim calistir_kapi_kayit calistir_kapi_secici`
  rc 0. Yedi yeni ve altı mevcut sınama, 833 kayıtlı kapı, 104 gerekçeli
  istisna. Artış denetimini kapatan geçici kopyada test_sayaclar rc 1.
  İki yığında ayrı ayrı +64 bayt/dk yapay kayıt gerçek CLI'da rc 1.
  Seçici 10 dakikalık hizmet ve masaüstü istediği için iki QEMU yuvası
  boşalınca koşulacak. Seçicinin sabit -j10 çağrısı yerel MAKE
  sarmalayıcısında -j1 ile sınırlandı.
- 04.22 · 65 güncel dosya ve 321 köprü testi, atlama 0. 12.11 · iki
  koşu da 480/480. Hizmet 28.800,234 sn. İlk masaüstü 11.001 tur,
  28.801,535 sn. Sonraki kabukta echo 1 → 4 farkı −65.632 bayt
  olduğundan masa89_8s rc 2. HLT koşulunu kabukta da uygulayınca
  12.14 kısa provasında her iki net değer 7.728.288 bayt, iade tam.
  12.14'te yeni bağımsız 480 dakika başladı.
- Seçicinin ilk denemesinde taban dalı 44 commit ilerlemişti. Tam
  takım seçildi ve başlamadan reddedildi. Karşılaştırmalar oturum
  başındaki taban 66ae80ac ile sürüyor.
