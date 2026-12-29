# Dalga 184 ilerlemesi

Yerel dal `codex/dalga184`, görev `b7fdf8848`, kod tabanı `3575b9f33`.
Paralel koşum eki gereği yalnız bölüm kapıları ve ortak denetimler var.
Tam, geniş ve dayanıklılık takımları ile geniş seçici çalıştırılmadı.
Derleme sınırı `make -j2`, aynı anda en çok iki QEMU. Ağ karşı ucu
yalnız dinamik 127.0.0.1 portu. Geçici imajlar bu ağacın build dizininde.

## Konuk araçları ve terminal

- Başlangıçta günlük masa 127 her iki mimaride 30 iş geçti.
- ARM64 için ir_elf kurulumu eski x86 kısıtına takıldı. Kurulu süreçte
  ELF başlığını düzeltmek tek başına yetmedi. Metin yazan küçük program
  139 ile çıktı. Bağlayıcı, ELF ve dizgi adresi artık aynı tabanı kullanıyor.
  Model B yolunun tabanı ayrı kaldı.
- QEMU'da hatalı kaynakta T002, düzeltmeden sonra iki mimaride de
  ekranda deneme ve FAT üzerinde hedef ELF görüldü. ARM64 21712,
  x86_64 22913 bayt. Denetim şablonundaki iki hedef çifti ayrıca sayılıyor.

## Gerçek imajlar ve hata yolları

- a ve b için FAT ilk açılışta dolduruldu. Yalnız b varsa da imaj dolar.
  Dolu disk ve EFI izin hatası için kullanılan ilk yapay dönüşler kaldırıldı.
  Her iki mimaride de üç kaydetme hatası, yer açma, kaydetme ve tekrar
  okuma geçti. Var olan hedef için Dosyalar da ayrıca denetlendi.
- c için doğru metni izleyen komut istemi zorunlu tutulunca ARM64'te
  yanlış kodla çıkış görüldü. Gizli bölge argümanı kaldırıldı, iki konukta
  da program çıktısı ve sonraki satır doğrulandı.
- d için ARM64 ses çıkışındaki eksik hizmet C184-001 olarak kaydedildi.
  x86_64'te gerçek HDA çıkışı WAV dosyasına yazıldı ve ton ölçüldü.
- e için ARM64 çekirdek bellek sınırı C184-002 olarak ayrıldı. İki konukta
  da yarıda kesilen aktarımın ardından aynı oturumda yeniden deneme geçti.
- f için aynı hesaba ikinci parola girişi ve iki ayar baytının doğrulanması
  iki konukta da geçti. Ayarlar değiştirilmeden önceki diğer işler aynı
  veri imajını kullandı. ARM64 ağ işi ayrı imajda koştu.

## Ara kapılar

| Kapı | Sonuç |
|---|---|
| calistir_kullanici_metin | 0 |
| calistir_bm_x86_surec_abi | 0, 10 açılış |
| calistir_bm_x86_boru | 0, 333 sn, konuk derleme ve ret korpusları dahil |
| calistir_arm_masa103 | 0, açılış, klavye, dosya, izleme, 100 pencere turu |
| calistir_gunluk_masa127 | 0, ARM64 806 olay, x86_64 805 olay, her birinde 30 iş |
| calistir_chatgpt_kopru | 0, 322 sınama |
| calistir_kapi_kayit ve calistir_kapi178 | İlk harita desen çakışması giderildi, ikisi de 0 |
| calistir_kapi_butcesi | İlk ayrı sınıf yerine 179 gibi kurulu iki mimari kapısına bağlandı, 0 |
| calistir_kapi_kapsam ve calistir_tarif_tasinabilir | İkisi de 0 |
| calistir_belge154 ve lint | İkisi de 0 |
| calistir_sabotaj158 ve calistir_uretilenler | İlk koşumlar bayat envanter ve yüzey haritasında durdu. Yenileme en sonda. |
