# Dalga 96 · Ayrı ve artımlı derleme (H1, H2)

25 Aralık 2026, ARM64 Linux, Clang 18.1.3. Başlangıç 06.22 TSİ.
Dal `codex/dalga96`, taban `origin/entegre/86-90` (cd199437), görev 78d37245.
Bölümlerde `make test_secili TABAN=origin/entegre/86-90` kullanıldı.
Seçicinin sabit -j10 çağrısı yerel MAKE sarmalayıcısıyla -j4'e indirildi.
Tam takımlar paralel koşum eki gereği entegrasyona bırakıldı.

## A · Üreteç

- 06.29 · 962026 tohumuyla 25 tekil ve 300 ikili şeklin her biri için 10 örnek.
  3.250 farklı kaynak kümesi, 2–6 dosya. Python hesabı stdout toplamını ve
  çıkışın 97 ile bölümünden kalanı verir. Numaralar 0–3249.
- Kapsam denetimi ilk zincir + elmas taslağındaki yedinci dosyayı yakaladı.
  Düzeltilmiş kümede 3.250 tek dosya IR üretimi, ilk 25 bağlama ve koşum geçti.
  Son örnek çıkarılınca kapsam denetimi rc=1.
- Seçili altı kapı geçti. K5 66 program ve 198 bağlama, artımlı 6 adım,
  belge 9/9, QEMU belge15 178 komut, kayıt 836 kapı ve seçici.
  Artımlı aracın ATLANDI satırları önbellek isabetidir.

## Devir

Codex oturumu iki kez içerik filtresinde kesildi. Betikleri Claude tamamladı, bulguları düzeltti ve kapıya bağladı
(`calistir_birim96`, geniş hâli `birim96_genis`).
