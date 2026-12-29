# CODEX GÖREVİ 171 — Onaylanan dil kararlarını dil tanımına yazmak

**1.0 ölçütü: H3** (dil tanımı derleyiciyle aynı şeyi söyler).

**Neden:** Kullanıcı 29.12'de aşağıdaki 20 kararı onayladı. Derleyici kuralları ayrı dalda (`h3/kararlar`) uygulanıyor; bu dalga yalnız METNİ ve belge sınamalarını yazar.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". `docs/drivers/codex169_bulgular.md` ve `docs/drivers/codex134_bulgular.md`yi oku.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `tests/qemu/**`, `test/kullanici/**`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `tools/belge/tani_nedenleri.tsv` (dalga 170'te). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga171` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam ve geniş takım yok.
**KAPSAM:** `belgeler/dil/**`, `belgeler/` içindeki dil kitabı ve sürüm notları sayfaları, `tests/kural169/**`, `tests/kural171/**`, `tests/drivers/mk/171-*.mk`, `docs/drivers/codex171*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/171-*.tsv`, üretilen haritalar.

## A. Derleyicinin BUGÜN yaptığı (önce ölç, sonra yaz)
1. Parametreye, `eşleş` ve `için` ile bağlanan adlara ve dizi öğesinin alanına atama serbesttir. Atamanın çağıranı/kaynağı değiştirip değiştirmediğini ölç ve yaz.
2. Sınırı belirtilmemiş `T` üzerinde alana yazma ve işlem yasaktır.
3. Karakterler `<` ile sıralanmaz.
8. Ham adres tahliyeden sonra geçersiz kalabilir: `güvensiz` bölümüne programcının uyması gereken kural olarak.
10. Panikte yalnız önceden diske boşaltılmış veri güvencededir; fiziksel diske kalıcılık iddia etme.
14. Anahtar kelime sayısı 46 (eski sayı 41); bütün belgelerde tutarlı, sayı üreticiden doğrulansın.
16. Yerel adres, onu saklayabilecek tipte bir alıcıya verilirse gövde yalnız okusa bile reddedilebilir (C169-001).
17. Her adımda yeni bir tip gerektiren, sonsuz büyüyen tip T050 (C169-002).
18. Yükünün tipi belirlenemeyen değerde açıklama gerekir (C169-003).
19. Sabit izin değeri 0…65535 (C169-004).
20. Gizli kısa devrenin sağında panikleyebilen sabit ve gizli yükü sabit desenle sınama CT001 (C169-005).
Her biri için en az bir ret ve bir kabul örneği, derleyiciyle sınanan.

## B. Yeni kurallar (derleyicide henüz yok; ayrı dalda geliyor)
4. Kapanışta değerle yakalanan sayıya atama ret.
5. Tamsayı üzerinde `eşleş`te kapsayıcı kol zorunlu.
6. Desende var olan sabitin adı ret.
7. Aynı çağrıda aynı değere iki değiştirilebilir başvuru, sözdiziminden açık olduğunda ret; farklı alanlar serbest, değişken indis serbest.
9. `tekkez` alanlı yapıda bütün yapı tüketilir kuralı aynı; ileti kalan bağı söyler.
11. Boş tip listesi `işlev f<>()` ret. 12. Varyantlar arasında virgül zorunlu. 13. `hiç::V` deseni ret. 15. `&&S` alıcısında metot çağrısı T007.
Metnini ve örneklerini yaz, ama örnekleri `tests/kural171/bekleyen.tsv` içinde tut: her satır program, beklenen eski rc, beklenen yeni rc. Sınama iki durumu da bilir; derleyici yeni kuralı uygulayınca "bekleyen artık geçerli, satırı taşı" diye açıkça bildirir. Bekleyen kuralı şimdiden yürürlükteymiş gibi gösterme: sürüm notunda ayrı başlık.

## C. Bağlama
- Kitapta, gramerde ve öteki sayfalarda bu kararlarla çelişen her cümleyi ve örneği bul (ör. `_` kolu olmayan tamsayı `eşleş`), düzelt; liste ver.
- Dilbilgisi değişiklikleri (11, 12, 13) gramer sayfasına işlensin; üretilen bölümler üreticisiyle yenilensin.
- `docs/drivers/codex169` "kabul → ret" sayfasına yeni ret getiren kurallar için taşıma örnekleri (önce/sonra) ekle.
- Üslup: `docs/drivers/codex136/kural.md`; kısa, düz Türkçe. Derleyicinin yapmadığı şeyi iddia etme; ölçemediğini `C171-xxx` olarak yaz.
- Bozma: A'daki her örneğin beklenen sonucu ters çevrilince kapı kırmızı.
- `calistir_kural171` hedefi (2 dakikadan kısa). `codex171_ilerleme.md`, `docs/drivers/codex171_bulgular.md`, belge envanteri `docs/drivers/codex171_belgeler.tsv`.
- Yeşil: `calistir_kural171 calistir_kural169 calistir_kitap calistir_gramer150 calistir_dilkural129 calistir_belge154 calistir_belge_baglari calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_tarif_tasinabilir lint` (`git fetch` yapma).
