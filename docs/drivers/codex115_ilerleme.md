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

## Koşum düzeni

Konuklar tek vCPU ile TCG üzerinde çalıştı. G241 için iki vCPU ile KVM
kullanıldı. Her başlatma öncesi 8 GiB kullanılabilir bellek beklendi.
Aynı anda en çok iki konuk, konuk başına en çok 512 MiB, make için
`-j2` kullanıldı. Üretilmiş programlar `~/sinirli.sh` kapsamında çalıştı.
Hazır derleyicileri kullanan denetimlerde `-o build/kemgu -o build/codegen`,
doğrulanmış ARM ürünlerini kullananlarda `D84_ARM_HAZIR=1` verildi.
Tam takım çalıştırılmadı.
