400 modüllü zincirde imza aktarımı 80200'den 400'e, elmasta 80000'den 400'e indi.
41 dönüşümlü çiftte LTO kabuk CPU kazancı %16,14, beş stdlib programında %8,91 ile %21,92 arasında oldu.
Kabuk tepe RSS değeri 89724 KiB'den 106076 KiB'ye çıktı ve bazı sığ grafikler yavaşladı.

# Dalga 130 bulguları

## H0 · Sonuç ve sınırlar

- [Taban](codex130/OLCUM.md) ölçümünde yükleyicinin süreç CPU payı
  stdlib için %80,9, günlük için %28,5, sürücü için %85,3 oldu.
- [Tek öneri](codex130/P130_01.md) bir denetim içinde kaynakları,
  belirteçleri, ağaçları ve hazırlanmış imzaları paylaşıyor. Alıcı
  kendi gölgeleme ve indis kurallarını koruyor. Gerçek sürücü
  grubunda 13114 aktarımın 2909'unda imza hazırlığı gerekti.
- [400 modüllü grafikler](codex130/buyuk.tsv) hızın grafiğe
  bağlı olduğunu gösteriyor. Özellikle yelpazede daha fazla bellek
  ve CPU gerekiyor. Tam sayıma rağmen bütün kipler ve tüm
  girdiler için tek fiziksel okuma veya doğrusal süre kanıtı yok.
- Tek kabuk LLVM denemesinde IR eşleşti. RSS 119628 → 206588 KiB
  oldu. Tip kapısının belleği ön geçişe taşındığı için özellikle
  kısıtlı bellekli sistemlerde ayrıca değerlendirme gerekiyor.
- Kaynağın yerini alan arayüz, göreli yol dönüşümü ve bazı nitelikli
  tipler tekrar işlenebilir. Aynı kovaya düşen adların tam metni
  karşılaştırılır. Benzer adlar arama maliyetini artırabilir.
- 4854 kaynak × üç kipte hem -O0 hem LTO için dönüş kodu ve iki çıktı akışı değişmedi.
  [Doğrulama](codex130/DOGRULAMA.md) ve [uygulama sırası](codex130/SIRA.md)
  aynı yama için geçerlidir.

## C130-001 · Dosya yığını

İlk hızlı kopyada 8 MiB yığınla 400 dosyalı elmas sinyal 11 verdi.
Bu gerileme açık iş yığınlarıyla giderildi. Zincirlerde tabanın da
aynı sınırda düştüğü C126-001 belirtisi tekrarlandı. Teslim kopyası
yedi grafiği iki kipte 8 MiB ile tamamladı. Asıl derleyici kaynakları
değişmediği için bu sonuç yalnız öneriye aittir.

## 1.0 sonrası

H0 dışında bir öneri eklenmedi.
