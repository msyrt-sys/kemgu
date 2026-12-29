# Dalga 171 · H3

29.12.2026, İstanbul, aarch64. Dal `codex/dalga171`, taban `f96319489`.
Başlangıç 17.30. En çok iki make işi. Hazır konak tanımıyla
`-o selfhost/konak.kem` kullanıldı. Her bölümde
`python3 -B tools/kapi/kapi_secici.py --taban f96319489` ile
`test_secili` seçimi çalıştırılmadan okundu. QEMU veya tam takım
seçildiğinde yalnız bölüm kapıları doğrudan çağrıldı.

## A · 17.37

- [Ölçümler](../../docs/drivers/codex171_bulgular.md) önce derleyiciyle
  yapıldı. Dört atamanın sırasıyla yerel ve kaynak çıktıları 2/1, 4/3,
  6/5, 8/8. Üreticinin 46 farklı sözcüğü var. İzin sınırları −1, 0,
  65535 ve 65536 sınandı. 169'dan sekiz çift doğrudan kullanıldı.
- `make -j2 -f Makefile -f tests/drivers/mk/171-kural.mk calistir_kural171`
  4,12 sn. 19 kabul, 17 ret ve ayrı dizinlerde 36/36 ters beklenti
  yakalandı. Konak şemsiyesine 129 ve 150 ile aynı yoldan bağlı.
- Seçimde `calistir_bm_x86_belge15` var. Doğrudan
  `calistir_kural171 calistir_dilkural129 calistir_dil_tanimi calistir_kapi_kayit`
  71 sn, dört kapı geçti. 129 ve 134 alt tarifleriyle 202 örnek
  (mevcut C129-002 bekliyor) ve 121 soru. 40 DT, 123 doğrulama,
  137 çift, 278 hüküm. Kayıt 981 kapı saydı. `calistir_chatgpt_kopru`
  79 sn, kart ve 322 test geçti. Atlama yok.

## B · 17.40

- 9 karar, 12 tam program. 7 kabulden rete geçiş, çıkışı aynı kalacak
  3 tanı değişimi ve 2 değişmemesi gereken örnek. Sürüm notundaki 10
  öneri programın içinde ayrı ayrı denetlendi. Benzetilen yeni sonuçlarda
  tam 10 “bekleyen artık geçerli, satırı taşı” bildirimi alındı.
- Seçimde yine QEMU var. Doğrudan `calistir_kural171` 4,43 sn,
  `calistir_kural169` 6,97 sn (58 geçiş, 41 kitap örneği, 45 ek ölçüm,
  5 bozma), `calistir_belge_baglari` 150 belge. Üçü geçti, atlama yok.

## C · 17.45

- [Karar dizini](../../docs/drivers/codex171_kararlar.tsv) ve
  [düzeltme listesi](../../docs/drivers/codex171_bulgular.md) eklendi.
  32 sayfa, 330 kod bloğu tarandı. 11, 12, 13 için EBNF tanıyıcısı
  üç eski yazımı reddetti ve üç öneriyi kabul etti.
- Diziye yeni değer bağlama, alanın önceki kopyası ve yığın dizisi
  eklenince 22 kabul ve 17 ret oldu. 39 ters beklenti, ayrıca yanlış
  çağıran çıktısı ve iki panik dosyasının yer değiştiren beklentileri
  yakalandı. Geçiş bildirimi 10/10 yeniden sınandı.
- Seçim `calistir_bm_x86_belge15` içeriyor. Bölüm kapıları 19 sn,
  atlama yok. 171 6,58 sn, 169 9,49 sn. Gramer 68 üretim, 406 dal,
  209 ayrı program. 154, belge bağları, dil tanımı, belge kapısı,
  kapı kaydı ve taşınabilir tarifler geçti. İlk üretim denetiminde
  yüzey haritası ile kitap tanı dizini bayat çıktı. Yenileme en sonda.
