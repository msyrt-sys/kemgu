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
