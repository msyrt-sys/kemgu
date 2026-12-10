# CODEX GÖREVİ 34 — Uzun dalga: HTTP olgunluğu · GIF/JPEG · metin araçları · sistem izleme · hesap tablosu · ARM

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve QEMU'nun yerel sanal ağı / 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex34_bulgular.md`'ye **C34-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**

**Derleme belleği:** `calistir_derleme_olcum` tavanını YÜKSELTME (Claude D-936 ile self-host belleğini düşürdü).
**Çıplak işlevi işlev DEĞERİ olarak kullanma** (C33-001 açık; ham işaretçi gerekiyorsa mevcut `sinyal_kaydol` deseni).
**Yeni yerleşik `bölge_bu()`** (D-938) var: x86 sistem çağrısı vekili kabuk bölgesini kullanıyor; çekirdeğin
`ksv_bolge_adresi` akışını bozma.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex34_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-33 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex34_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`,
  sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga34`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. HTTP olgunluğu (yerel)
1. `indir`: `Transfer-Encoding: chunked` ve `Content-Encoding: gzip` (Dalga 28 inflate); kâhin konakta Python HTTP sunucusu.
2. `sunucu http`: istemci `Accept-Encoding: gzip` gönderirse sıkıştırılmış yanıt (sabit Huffman yeterli); kâhin `curl --compressed`.
3. `sunucu http` için aralık isteği (`Range: bytes=a-b`, 206) ve `indir --devam` (kaldığı yerden).

## B. Görüntü biçimleri
4. GIF (87a/89a) çözücü: LZW, global/yerel palet, ilk kare; `goster`; kâhin Python PIL ile üretilen GIF + screendump.
5. JPEG temel (baseline, Huffman, 4:2:0 / 4:4:4) çözücü; kâhin PIL ile üretilen JPEG, piksel farkı eşiği ölçülerek seçilir.

## C. Metin araçları (konak GNU araçları kâhin)
6. `tee`, `herbiri` (xargs benzeri, `-n`), `sirala -u`, `tekil -d`.
7. `degistir` (sed benzeri: `s/desen/yeni/g`, satır aralığı, Dalga 27 regex); kâhin GNU sed aynı girdilerde.
8. `awk` benzeri küçük alan işlemcisi `alanla` (`{print $2}`, `-F`, toplam); kâhin GNU awk basit ifadeler.

## D. Sistem izleme
9. `iz komut`: süreç sistem çağrısı izi (ad, argüman, dönüş) — kâhin bilinen sistem çağrısı dizisi.
10. Çekirdek günlük halkası ve `gunluk` komutu (açılış iletileri, sürücü hataları, düzey süzgeci).
11. Masaüstünde sistem izleyici penceresi: CPU/bellek/ağ grafikleri (son 60 sn); screendump kâhini.

## E. Uygulamalar
12. `tablo`'yu hesap tablosuna genişlet: hücre formülleri (`=A1+B2`, `TOPLA(A1:A5)`), CSV kaydet/aç, döngüsel başvuru hatası.
13. `kelime_avi`: harf ızgarasında kelime bulma oyunu (özgün; rastgele tohumlu ızgara, klavye seçimi, skor).

## F. ARM
14. ARM'da HTTP gzip/chunked ve aralık isteği paritesi.
15. ARM'da GIF/JPEG ve sistem izleyici paritesi.

## G. Teslim
16. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
17. Sabotaj envanteri; iki ardışık tam takım; `codex34_ilerleme.md`, `codex34_bulgular.md`; draft PR.

## Ek havuz
1. PNG kodlayıcı (`resim kaydet png`) — kâhin PIL ile açma.
2. `degistir` için geri başvurulu gruplar (`\1`) — regex yakalama grupları (D-463) ile.
3. `iz` için süre/sayaç özeti (`-c`).
4. Hesap tablosunda grafik (sütun grafiği) penceresi.
5. JPEG ilerlemeli (progressive) — olmuyorsa ölçerek yaz.
