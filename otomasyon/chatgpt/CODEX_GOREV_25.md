# CODEX GÖREVİ 25 — Uzun dalga: başarım · dosya sistemi · USB tamamlama · ekran ve girdi · ağ hizmetleri · ARM SMP · belgeler

Dalga 1'in kuralları geçerlidir (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). Ayrıca Dalga 6 (QEMU kâhin kuralı),
Dalga 18 (test altyapısı) ve D7c2 (D-926: yapı alanları varsayılan gizli; başka dosya-modülünden erişeceğin alanı `genel`
yap, aksi hâlde T045; `calistir_u045_tavan` kapsam içinde T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve 127.0.0.1 üzerinde koşar.

**KAPSAM:** senin alanın `test/ornekler/*.kem` (çekirdek ve kabuk kaynakları), `runtime/*.kem`, `runtime/mimari/**`,
`drivers/**`, `tests/**`, `test/kullanici/**`, `tools/**`, `belgeler/**` (kılavuzlar). Kapsam DIŞI: derleyici (`src/`,
`selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex25_bulgular.md`'ye **C25-xxx** yaz), derleyici fikstürleri
(`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex25_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 24 ile aynı)
- Bölümler sırayla, hepsi zorunlu; bitince durma, sonrakine geç. Her bölüm: kapılar + sabotaj + ayrı commit
  (`SURUCU/ALTYAPI/KABUK(codex): Dalga 25 bölüm N — ...`) + `codex25_ilerleme.md` notu.
- **Özelliği gerçekten ekle.** "Mevcut kapsamı kaydettim" bir bölümü bitirmez; çekirdek/kabuk kaynağını değiştirmek gerekiyorsa değiştir.
- Her 5 bölümde bir ara tam takım (önce `build/*.??????` ve `build/kemgu-py.*` artıklarını sil). Aralıklı kırmızıyı tek başına 3× koş.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici (C `build/kemgu`, self `build/codegen`) aynı sonuç.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. Başarım
1. TCP verimi (TCG altında ~1,1 MiB/s): e1000 ve virtio-net TX/RX halkalarını toplu işle, gereksiz kopyaları kaldır; önce/sonra 3× ölçüm; kayıp/sıra kapıları yeşil.
2. FAT32 okuma: büyük dosyada küme önbelleği ve ardışık okuma; 64 MiB okuma süresi önce/sonra.
3. Kabuk başlangıç ve komut gecikmesi: `ls`, `cat`, `cp` için ölçüm ve iyileştirme.

## B. Dosya sistemi
4. Derin dizin yolları (8+ seviye), uzun yol adları, `cd ..`/`.`/göreli yollar; `mtools` kâhini.
5. Dosya taşıma/yeniden adlandırma dizinler arası (`mv`), dizin kopyalama ilerleme göstergesi.
6. Zaman damgaları: oluşturma/değiştirme tarihlerinin RTC'den yazılması ve `ls -l` gösterimi; `mdir` kâhini.

## C. USB tamamlama
7. Hub arkasında sıcak takma/çıkarma (Dalga 24 ek 4 yarım kaldı; `codex/dalga24-yarim` dalındaki `tests/qemu/usb_hub_kahin.py` değişikliğine bakabilirsin, doğrulanmamıştır).
8. USB fare tekerleği ve yatay kaydırma; ekranda kaydırmayla belge/çıktı gezinimi.

## D. Ekran ve girdi
9. Konsol geri kaydırma tamponunda arama.
10. Klavye düzeni değiştirme (`klavye tr|us`) ve kalıcı ayar (`/ev/.kabukrc`).
11. Ekran çözünürlüğü seçimi (`ekran kip`), GOP kipleri listesi.

## E. Ağ hizmetleri (yalnız yerel)
12. Basit DNS önbelleği komutu (`ag dns`), önbellek boşaltma.
13. `sunucu http` için dizin listesi sıralama ve MIME tipleri; `curl` kâhini.
14. Kabuktan iki konuk arası dosya aktarımı (QEMU soket ağı, iki sanal makine) — tamamen yerel.

## F. ARM
15. ARM SMP: dört çekirdekte kullanıcı süreçleri (KVM) ve `top` paritesi.
16. ARM'da USB/ağ komutlarının x86 ile aynı çıktısı (envanter + taşıma).

## G. Teslim
17. Kullanıcı kılavuzu güncellemesi (her örnek bir kapıda koşulur).
18. Sabotaj envanteri; iki ardışık tam takım; `codex25_ilerleme.md`, `codex25_bulgular.md`; draft PR.

## Ek havuz
1. Kabuk: komut takma adları (`takma ad=komut`), kalıcı.
2. Düzenleyici: sözdizimi renklendirme (KEMGU anahtar kelimeleri).
3. `bul` aracına içerik araması ve sonuç sayısı sınırı.
4. Açılış süresi: self-host medyanını daha da düşür.
