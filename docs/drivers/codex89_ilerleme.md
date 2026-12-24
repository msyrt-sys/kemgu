# Dalga 89 ilerleme günlüğü

24 Aralık 2026 23.17 TSİ. Taban codex/dalga86 (32937de5), görev 510d7bf4.
Kullanıcının paralel koşum eki gereği en çok iki QEMU. Seçici -j10
istediği için yerel MAKE sarmalayıcısı alt çağrıyı -j1 ile sınırlar,
yasak toplu hedefleri çalıştırmadan rc 77 döndürür. Tam takım yok.

## A · H6 · 23.17–23.27

- Başlangıçta calistir_arm_masa_eslik ve calistir_x86_masaustu_temel geçti.
  Uygulama ve ölçüm ayrıntıları [kabul tablosunda](codex89_kabul.md).
- calistir_arm_kabul89 ve calistir_x86_kabul89 geçti. Altışar uygulama,
  3+3 tam tur, sıfır atlama. ARM KVM ve x86 TCG. Eski ARM kapısı yeniden
  geçti. _dalga43-gop altı kip, önizleme iptali, zaman aşımı (1561 tık),
  yeniden açma, bozuk ayar geçti. calistir_kapi_kayit 821 farklı kapı.
- ayarlar_test.kem dogrula.sh yeşil. Kabul edilen yüksekliği 1442 yapınca
  derlenmiş test exit 29, geri yüklemede yeşil. İlk RAMFB deneyi ve bellek
  sınırı [bulgularda](codex89_bulgular.md).
- make test_secili TABAN=codex/dalga86 tam takımı seçti, engellendi.
  Kök Makefile açık liste kullandığından sadece 89-masaustu.mk include eklendi.
