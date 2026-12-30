# Dalga 230 ilerleme

30.12.2026, 12.39 TSİ. Taban 699d706f7 (h0/k119-onar), görev b778dbaed.
Yerel çalışma, TCG, tek QEMU, make -j1/-j2, sinirli.sh (8 GiB).
Seçiciyi çalıştırmadan önce --taban 699d706f7 ile inceledim. Tam takım,
geniş takım ve dayanıklılık koşulmadı. Teslim takımını entegrasyon koşacak.

- 1 · İki mimaride 6 paket ve 11 kayıt penceresi geçti. Taban x86 VirtIO
  16 MiB/yön + 1000 kısa bağ, al/yaz 4,5401/7,4243 komut/bayt, düşen 0.
  Yerel x86 Linux imajı yok. Karşılaştırma için Dalga 213'ün kayıtlı Linux
  konuk ölçümü kullanıldı. Seçici yeni dosyalar için test_tumu seçti, koşulmadı.
