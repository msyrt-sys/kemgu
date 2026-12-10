# CODEX GÖREVİ 33 — Uzun dalga: paylaşılan klasör (9P) · poll · pencereli masaüstü · disk şifreleme · kabuk · ARM

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve QEMU'nun yerel sanal ağı / 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex33_bulgular.md`'ye **C33-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (Claude C26-011'i araştırıyor).

**Derleme belleği:** `calistir_derleme_olcum` self-host'un kabuk çekirdeğini derlerken tepe belleğini ölçer ve tavana yakın
(Dalga 32'de aşıldı, içe aktarma sırasıyla düşürüldü). Tavanı YÜKSELTME. Yeni kod aşıma yol açarsa kodu modüllere böl ya
da gereksiz içe aktarmayı kaldır; çözülmezse `codex33_bulgular.md`'ye ölçümle yaz (Claude derleyici tarafında çalışıyor).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex33_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-32 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex33_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`,
  sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım aynı commit'te güncellenir.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. Paylaşılan klasör ve G/Ç
1. virtio-9p (9P2000.L) istemcisi: QEMU `-virtfs local,security_model=none` ile konak dizini; `bagla 9p <etiket> /paylasim`;
   okuma, dizin listeleme; kâhin konak dosyaları.
2. 9P yazma, oluşturma, silme, yeniden adlandırma; konakta bayt karşılaştırması.
3. `bekle_coklu` (poll benzeri) sistem çağrısı: soket + boru + klavye kümesinde hazır olanı döndürür; zaman aşımı; kâhin iki
   istemcili yankı sunucusu tek süreçte.

## B. Pencereli masaüstü (GOP)
4. Basit pencere yöneticisi: çerçeveli pencereler, odak, sürükleme (fare), kapatma; screendump kâhini.
5. Pencere içinde terminal (kabuk oturumu) — iki terminal penceresi bağımsız.
6. Görev çubuğu: saat, açık pencereler, tıklayınca odak.

## C. Depolama
7. Blok düzeyi şifreleme (AES-128-XTS, `stdlib` dışı sürücü kodu): `sifreli ac <bölüm>` parola ile anahtar türetme (PBKDF2-
   HMAC-SHA256); kâhin konakta Python `cryptography` yoksa saf Python AES ile bilinen test vektörleri (IEEE 1619 XTS vektörleri).
8. Şifreli bölüm üzerinde FAT32/ext2; yanlış parolada bağlama reddi.

## D. Kabuk
9. İstem özelleştirme (`ISTEM` değişkeni: kullanıcı, dizin, saat, son çıkış kodu) ve renkli `ls` (tür/izin renkleri).
10. Betik kütüphaneleri: `kaynak` ile işlev kitaplığı, `yerel` kapsam, özyinelemeli işlevler (derinlik sınırı ve anlamlı hata).
11. Kabuk içinde basit hesap genişletmesi: kayan nokta `$(( ))` yerine `hesap` ile; `printf` benzeri `bicimle`.

## E. Uygulamalar
12. `notlar`: başlık/etiket, arama, ext2'de saklama.
13. `takvim etkinlik ekle/listele` ve hatırlatma (zamanlanmış iş altyapısıyla).

## F. ARM
14. ARM'da 9P ve `bekle_coklu` paritesi.
15. ARM'da ext3 günlüğü, dosya kilitleri ve sinyaller paritesi.
16. ARM'da masaüstü (RAMFB üzerinde pencere yöneticisi; fare virtio-tablet/USB).

## G. Teslim
17. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
18. Sabotaj envanteri; iki ardışık tam takım; `codex33_ilerleme.md`, `codex33_bulgular.md`; draft PR.

## Ek havuz
1. 9P için `stat`/zaman damgaları ve izinler.
2. Masaüstünde pencere boyutlandırma ve en üste getirme.
3. Şifreli bölüm için parola değiştirme (anahtar sarmalama).
4. `notlar` için tam metin arama dizini.
5. Görev çubuğunda ağ ve pil/güç simgesi (ACPI durumu).
