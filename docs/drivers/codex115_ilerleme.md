# Dalga 115 çalışma kaydı

28 Aralık 2026, İstanbul. Dal tabanı `f695c28b`. Hedef belgesinde H4 bellek,
H6 masaüstü ve sekiz saatlik dayanıklılık. ARM64 için H7 ile ilgili sonuçlar
yalnız QEMU'yu kapsıyor. Madde 7 bu teslimden çıkarıldı.

- 10.52–11.00 · Devralınan x86_64 günlüğü `build/uzun115.log` 45 tur.
  Konuk sonlandığı için bu turları yeni oturumun sayacına eklemedim.
  ARM64 tek konukta 1.000 tur, G56 sekiz geçiş ve ilk tuşu yutan karşı
  örnek, G241 eski çekirdek ölçümü önceki kayıtlardan alındı.
- 11.02 · Beş ölçüm dosyası `5561ec2a` ile kaydedildi. Yeni kesintisiz
  x86_64 oturumu `build/es115.log`. TCG simge dökümleri aynı günlüğün
  ilk satırındaki dizinde, `ana/pxe/<tur>.json` altında.
- 11.05 · ARM64 üretim imajı ve dört çekirdekli `calistir_arm_yanki109`
  geçti. Girdi işlevi çıkarılınca AP sırasında 0, üretimde 33 yankı.
  `calistir_arm_uyku115` iki çekirdekte normal ve sabote edilmiş imajda geçti.
  Kayıtlar `build/yanki115.log` ve `build/ipi115.log`.
- 11.06 · Bağımsız PXE kopyasında bir ek ekran özeti yaklaşık 9,45 milyon
  komut. 1,97 milyarlık tura yaklaşık %10 eklemek için 21 özet seçildi.
  Ölçüm kaydı `build/ayar115.log`.
- 11.07 · `git merge origin/main` zaten günceldi. H6 kapısının dakika
  döngüsü, iki kopma ve komut sayacı için `saat115.py --dakika 3` başlatıldı.
- 11.09 · `uretilenler_yenile` iki haritayı yeniledi. Tablolar ayrı
  commit'te. `tools/kosucu/bellek.py` 242 QEMU kapısını doğruladı.
  `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam
  calistir_belge_baglari calistir_paylasim_denetimi lint` geçti.
  Ayrıntılar `build/kapi115.log` içinde.
- 11.11 · Üç dakikalık QEMU provasında iki kopma ve üç tur tamamlandı.
  Ardından önceki sızıntı karşı örneği kırmızı oldu. İlk artışı 10.
  turda verdiği için üç örneği hiç değiştirmemişti. Kısa prova için
  her turda artış ekledim. Ölçümü tekrarlamadan `build/saat115.log`
  satırlarını düzeltilmiş karar ve sızıntı denetiminden geçirdim.
  Eski 480 satırın kaynak hesabı ve on turda bir sızıntı denetimi de
  geçti. Sonuçlar `build/tekrar115.log` içinde. Yeni sekiz saatlik
  kapı baştan sona koşulmadı. Dalga 109 kaydında komut sayacı yok.
- 11.16 · x86_64 100. turda 1.978.896.760 komut. 443. turda canlı
  heap 65.584 bayt arttı. 480. turda 1.981.268.142 komut.
- 12.30 · x86_64 480 tur, ardından 60 çift bitti. Yaşlı eksi taze
  +308,99 ms, komut farkı +%0,101. İki güven aralığı da sıfırı içerdi.
- 12.34 · `calistir_arm_yas115` geçti. Kayıt `build/armes115.log`.
  480 tur ardından eşli test, iki taze konuk ve %10 ek iş için 60'ar
  çift. Tek konukta 1.000 turluk eski kaydı tekrarlamadım.
- 12.55 · x86_64 iki taze konukta 60 çift −%0,036. Ek iş kontrolünde
  ilk 16 çift +%10,07. `git fetch origin main` ve `git merge origin/main`
  sonucunda `d1728817` zaten dalın atasıydı. Taban dalından devralınan
  değişiklikler için yeni commit oluşturulmadı.

- 13.08 · `build/kontrol115.log` tamamlandı. 60 çiftte ek komut
  +%10,311. Üç günlükten alınan 360 çiftin her grubunda sıra dengesi
  30/30 ve çift numaraları 1–60. ARM64'te tekil satırların kol
  etiketinde üst dizin görünüyordu. Tablo çift içindeki 0 ve 1
  anahtarlarından üretildi. Sonraki tekil kayıtların etiketini düzelttim.

## Koşum düzeni

Konuklar tek vCPU ile TCG üzerinde çalıştı. G241 için iki vCPU ile KVM
kullanıldı. Her başlatma öncesi 8 GiB kullanılabilir bellek beklendi.
Aynı anda en çok iki konuk, konuk başına en çok 512 MiB, make için
`-j2` kullanıldı. Üretilmiş programlar `~/sinirli.sh` kapsamında çalıştı.
Hazır derleyicileri kullanan denetimlerde `-o build/kemgu -o build/codegen`,
doğrulanmış ARM ürünlerini kullananlarda `D84_ARM_HAZIR=1` verildi.
Tam takım çalıştırılmadı.
