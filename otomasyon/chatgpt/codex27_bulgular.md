# Dalga 27 bulguları

- Kök Makefile'da `bootstrap`, `test-drivers` ve `lint` hedefleri yok.
  Mevcut `build/kemgu`, `build/codegen`, runtime nesne hedefleri ve sürücü
  alt Makefile kullanıldı. Kurulu araçlar sayesinde sudo gerekmedi.
- Bölüm 1 için `mke2fs -d` ile üretilen 1 KiB ve 4 KiB imajlarında
  `debugfs -R 'ls -p /'` ve `stat` bağımsız kâhin olarak kullanıldı.

## C27-001 — İçe aktarılan genel işlevin açık tip argümanı

`build/c27_001_modul.kem` içeriği
`genel işlev kimlik<T>(x: T) -> T { ver x; }`.

```kemgu
kullan build::c27_001_modul::{ kimlik };
işlev main() -> tam32 { ver kimlik::<tam32>(0); }
```

`build/kemgu --check build/c27_001.kem` başarılı.
`build/codegen --check build/c27_001.kem` → `T044 2 45`.
Sürücü çağıranları işlev tipini argümandan çıkarıyor. C ve self-host koşumları
bu biçimle eşleşti.

## C27-002 — Eşleşme bağından yapı dizisi elemanı okuma

`ext2_yol` içinde `tamam(xs)` bağından doğrudan
`değişken g: Ext2Girdi = dizi_al(xs,0);` C'de derlendi. Self-host IR
`kdl_dizi_al_tam` ile `i32` üretip yapı alanına koydu ve Clang kodu reddetti.
Bağı önce `Dizi<Ext2Girdi>` olarak açıklamak iki QEMU turunu da düzeltti.

Yerel dalın tabanı açık Dalga 26 PR'ını (#399, `86ee15ff`) içeriyor.
Dalga 27 değişiklikleri `47dbe7b2..HEAD` aralığında.

## C27-003 — Çıplak metalde metin kırpma sembolü

`metin_kirp` için iki derleyicinin ürettiği `kdl_metin_kirp_r` sembolü
mevcut x86 çıplak metal bağlamasında yok. Kabuk yalnız baştaki ve sondaki
ASCII boşluk/sekme karakterlerini kendi sınır taramasıyla kırpıyor.

## C27-004 — Çıplak metalde genel işlev tanımı paritesi

İlk ara takımda ext2'nin genel okuyucu yordamları için self-host,
özelleştirilmiş sürümlerin yanında sekiz genel IR gövdesi daha üretti.
C yalnız kullanılan özelleştirmeleri yayımladı. Sürücü bir sayısal
okuyucu bağlamı ve tek işlev imzası kullanacak şekilde değiştirildi.
`calistir_baremetal_diff` 42/42 geçti. Derleyiciye ve parite kapısına
değişiklik yapılmadı.

## C27-005 — Kullanıcı ELF'inde metin dilimleme sembolü

x86 kullanıcı ELF'inde `metin_kes` çağrısı derlendi ancak bağlayıcı
`kdl_metin_kes` simgesini bulamadı. Düzenleyici numara sütununu mevcut
bayt tamponuna yazıyor ve sayıyı başlangıç ofsetinden ayrıştırıyor.
İki derleyicinin kullanıcı ELF'i bu yolla bağlandı.

## Çalışma ağacı ve ölçüm

Dalga 26 PR'ı koşum sırasında birleştirildi. `origin/main` işaretçisi
`be429923` ve birleştirme ağacı `86ee15ff` ile aynı. Başlangıçtaki
`47dbe7b2` görev commit'i korundu.

Aynı konakta birden çok ara takım varken ölçülen x86 TSC, TCG zamanlaması
nedeniyle çekişmeden etkilendi. İki ayrı self-host imajının bu koşuldaki
medyanı önce 1380,3 ms, sonra 1372,2 ms, çekişme sayıları 49 ve 52 idi.
Bu ölçüm 420 ms eşiği için karar olarak kullanılmadı.
Dalga 26 profil kâhini önce 131, sonra 103 gerçek zamanlayıcı örneği okudu.

Sürücü bağımlılıkları ARM NVMe ile genişledi. Üretilen satırlar
`tools/kapi/surucu_kapilari.tsv`'ye ayrıldı. Sabit girişler mevcut
`test/kapi_haritasi.tsv` içinden okunuyor. Kapı seçici tazelik denetimi
ve kapı-yüzey denetimi yeni tabloyu doğruladı.
