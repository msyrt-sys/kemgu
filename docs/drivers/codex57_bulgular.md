# Dalga 57 bulguları

## Öz derleme

İki mimaride de `@kem_bump = internal global i64 0` ilk engel.
Son ölçümde x86-64'te 21.601, AArch64'te 20.933 bayt ofset. ELF₁ yok.
Bu üreticide yazılabilir veri bölümü, `_start` girişi ve yeterli
simge kapasitesi de eksik. [Deney](dalga57_oz_barindirma.md)
ve [ölçümler](dalga57_olcum.md) ilk ret ile sınırlı.

Konuk ön ucunun büyük birimdeki sayfa ve tahsis hataları [C56-003](codex56_bulgular.md)
altında. C56-001, C56-002 ve C53-002 açık. Derleyici çekirdeği,
heap ve tahliye uygulamaları değiştirilmedi.

## Çıktı ve kapsam

Ondalıklı çıktı için KEMGU kaynağında
`yazdir_metin(kesirli_metin(x));` kullanılıyor. Kısa yazdırma
çağrısı doğrudan IR sınamasında denetlendi. Kaynak ön ucuna yeni
işlev veya sözdizimi eklenmedi. [Kapsam](dalga57_kapsam.md) güvenilir
derleyici çıktısını ölçer. Genel ham adres veya asm desteği yok.

## Yük altında yardım

İki yük konuğuyla kılavuz araması ilk turda ve üç tekrarda 15 sn
sınırına ulaştı. UTF-8 akışıyla tek geçişli arama sonrasında aynı
sınırla belge15 geçti. [İlerleme](codex57_ilerleme.md) süreleri
ve tam takım uyarılarını içerir. Bütçeler yükseltilmedi.
