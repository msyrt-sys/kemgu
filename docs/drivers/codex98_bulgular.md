# Dalga 98 · Derleyici ölçümleri

## A · Düzenleme ve ilk tanı

Tohum 98. `--check` ile bağımsız geçen 150 cg programı, kitapta çalıştırılan 60 kod kutusu, 30 stdlib ve 60 örnek. İlk altı işlem özgün kaynak üzerinde. 118 dosyada `]` vardı. Kalan 182 dosyada yalnız bu işlem için küçük, geçerli bir dizi işlevi eklendi ve karşılaştırma tabanı yeniden ölçüldü. Belirteçlerin bayt aralıkları gerçek `--token` çıktısından geliyor. Bir kesme, silme, yineleme, komşu takası ve her türden bir kapatma ayracı silme uygulanıyor.

`build/girdi98-a-*/` altında özgün ve ekli ölçümler, değişiklik başına kaynak, `duzenleme.jsonl` ve `yagmur.jsonl` oluşur. Duvar süresi µs, tepe RSS KiB. İlk ölçümde süre 11 kez 5 katı aştı. Üç yeni eşli ölçümde medyanı 5 katı aşan olmadı. Bellek 3 katı hiç aşmadı. İlk ölçümler saklanıyor. 1.500 tek belirteç değişikliğinde 11 kabul, 939 tek tanı, 162 iki, 51 üç, 54 dört, 59 beş tanı. Geri kalan 224 girdide en az altı tanı var.

### C98-001 · Orta · Silinen dönüşten önce T047

`işlev f()->tam32{` satırından sonra `0;}` geliyor. İkinci satırdan `ver` silindiğinde beklenen konum ikinci satır veya sonrası. `--check` ilk satır 13. baytı veriyor. Üç örnekte fark −4, −2 ve −30 satır. `sonuna_ulasir` doğru sonuca varıyor ama `sekil_hata(p, rtn, "T047")` dönüş tipine bağlanıyor. Dil tanımındaki ret doğru, dalganın konum ölçütü sağlanmıyor.

### C98-002 · Orta · P318 açıklaması

`işlev f(a:Dizi<>){ }` için ilk ileti boş tip listesini açıklamalı. On örnekte olduğu gibi `hata[P318]: P319` geliyor. `tani_metni` P318 dalında doğrudan P319 dizgisini döndürüyor.

### C98-003 · Orta · Eksik süslü ayraçta zincirleme tanı

`işlev f(){` ardından `işlev g(){}`. İkinci bildirime gelince eksik kapatma için bir tanı beklenir. Gözlenen P010, P101, P101, P071. `parse_blok` ilerleme olmadığında bir belirteç atlıyor. Sonraki işlevi üst düzeye geri vermeyince `parse_ifade_veya_atama` yeni bildirimi deyim gibi okuyor. Üst düzeyde `panik_senkron` noktalı virgül ve kapanış ayraçlarında ilerliyor. Tabloda ilk kodlara göre olası toparlanma noktası yer alıyor. Fazlalık ilk tanıdan sonraki sayı.

| Kaynak | Satır | İşlem | Tanı | Fazla | Olası toparlanma |
|---|---:|---|---:|---:|---|
| `stdlib/opsiyonel.kem` | 194 | SAG_SUSLU  | 81 | 80 | `parse_blok` |
| `stdlib/kesir.kem` | 96 | SAG_SUSLU  | 76 | 75 | `parse_blok` |
| `stdlib/kripto.kem` | 134 | SAG_SUSLU  | 73 | 72 | `parse_blok` |
| `stdlib/kripto/egri25519.kem` | 334 | SAG_SUSLU  | 67 | 66 | `parse_blok` |
| `stdlib/kripto/hkdf_sha256.kem` | 11 | SAG_SUSLU  | 67 | 66 | `parse_blok` |
| `test/ornekler/programlar/fark/lcs.kem` | 12 | yinele METIN | 54 | 53 | `bekle_k` |
| `stdlib/sirali.kem` | 83 | SAG_SUSLU  | 50 | 49 | `parse_blok` |
| `stdlib/istatistik.kem` | 116 | SAG_SUSLU  | 49 | 48 | `parse_blok` |
| `test/cg_korpus/cg_yerlesik_deger.kem` | 7 | yinele SAG_PAREN | 44 | 43 | `panik_senkron` |
| `stdlib/obek.kem` | 95 | SAG_SUSLU  | 44 | 43 | `parse_blok` |
| `stdlib/arama.kem` | 64 | SAG_SUSLU  | 40 | 39 | `parse_blok` |
| `test/cg_korpus/cg_generic_yapi_eleman.kem` | 19 | SAG_SUSLU  | 39 | 38 | `parse_blok` |
| `stdlib/dizi.kem` | 165 | SAG_SUSLU  | 39 | 38 | `parse_blok` |
| `test/ornekler/programlar/fark/lcs.kem` | 35 | SAG_SUSLU  | 37 | 36 | `parse_blok` |
| `test/ornekler/06_secimlik.kem` | 38 | yinele SOL_SUSLU | 33 | 32 | `parse_blok` |
| `test/ornekler/lru90.kem` | 54 | SAG_SUSLU  | 33 | 32 | `parse_blok` |
| `stdlib/tablo.kem` | 117 | yinele TANIMLAYICI | 32 | 31 | `parse_parametre` |
| `test/cg_korpus/cg_dizi_literal_baglam.kem` | 9 | sil SAG_SUSLU | 31 | 30 | `parse_blok` |
| `test/ornekler/programlar/sikistir/ana.kem` | 59 | SAG_SUSLU  | 27 | 26 | `parse_blok` |
| `test/ornekler/programlar/satranc/ana.kem` | 148 | yinele TANIMLAYICI | 27 | 26 | `bekle_k` |
