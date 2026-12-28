# Dalga 134 ilerlemesi

28 Aralık 2026, İstanbul. Başlangıç 22.23, taban `feb93dd5`, dal `codex/dalga134`.
Linux aarch64, Clang 18.1.3. Hazır konak derleyicisini kullandım. `make -j2 -o selfhost/konak.kem`
var olan konak tanımını yeniden üretmez. Her derleme grubu öncesi kullanılabilir belleği kontrol ettim.

- A1 · 22.26 · 53 program ve dört metin sorusunun 12 yanıtı yazılı.
  Taban dilkural129 geçti (315 cümle, 179 örnek, 51,45 sn). C129-002 mevcut bekleyen kayıt.
- A2 · 22.29 · 41 program üç kipte (123 yürütme), 16 kaynak reddi.
  38 soruya 30 cümle. Dil tanımı 40 kural, 117 doğrulama, 137 çift, 278 hüküm.
  Köprü kart + 322 test geçti. Atlama yok.
- Kapı seçimi · `python3 -B tools/kapi/kapi_secici.py --taban feb93dd5` ile seçim önizlenir.
  Yeni test dizini için seçim tam takıma düşüyor. Belge seçimi de QEMU kullanan
  `calistir_bm_x86_belge15` hedefini içeriyor. Bu yüzden paralel koşum ekine göre
  doğrudan bölüm ve teslim kapılarını çalıştırdım. Tam takım ve QEMU çalıştırmadım.
- A3 · Beş kararı ve C134-001 ile C134-002'yi ayrı kaydettim.
- B4 · 22.32 · 55 ek soru ve dokuz karşı örnek. 57 kabul × 3 kip, yedi ret.
  B44 için eksik matematik kitaplığı bağını düzelttim. Dil tanımı tekrar geçti.
  İlk kitap çağrısı üretim önkoşulunda iki bayat harita bildirdi. Harita yenilemeyi
  kapanışa bıraktım ve örnek denetleyicisini doğrudan çalıştırdım.
- B5 · 22.33 · Doğrudan kitap denetimi 108 koşum, 32 ret, 0 parça.
  Beş ders ile yerleşik anlam tablosunda altı satır güncellendi.
- C6 · 22.35 · 42 yeni cümlenin her birine en az bir program bağlandı.
  Envanterdeki `check,dump` satırları için 134 kapısı hem ön yüz sonuçlarını
  hem çalışabilen programların üç kipteki sonuçlarını sınar. Önceki 315 kaydın
  numaraları ve içerikleri korunur. Üretilmiş envanter son commit'e ayrıldı.
- C7 · 22.36 · `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_dilkural129`
  iki dalgayı birlikte çalıştırır. Yeni genel kapı yok. 134 önce programları ayrı
  geçici dizinlerde derler. LLVM işlevlerine ASan özniteliği eklenir, C çalışma
  zamanı ASan ve UBSan ile ayrıca derlenir. Retler LLVM üretiminden önceki
  denetimlere ait olduğundan onlar için yürütülebilir dosya beklenmez.

## D8 · Sabotaj sonuçları

Her satırda ayrı ve temiz geçici dizindeki programı veya bellekteki tabloyu değiştirdim.
Değişen kaynaklar derlendi. Kırmızıya düşen programlarda ilk farkta duruldu.
Kalıcı kaynaklarda ve derleyicide sabotaj yapılmadı.

| Soru | Değişiklik | Beklenen → gözlenen |
|---|---|---|
| B02 | İlk iki argümanı değiştir | 3120 → 132−4 |
| B03 | Alanları bildirim sırasına al | 211 → 121 |
| B05 | Sağ yanı önce hesapla | 133 → 313 |
| B06 | Yöntem argümanını 4 yap | 123 → 145 |
| B10 | Sonraki öğe yerine öncekine yaz | 18 → 12 |
| B14 | Kopyayı yeni yapıyla değiştir | 1 → 8 |
| B15 | İkinci diziyi ayrı kur | 7, 3 → 1, 2 |
| B19 | Önce dizi adını yeniden bağla | 4 → 1 |
| B23 | Başarı yükünü 6 ile kur | 1, 1 → 6, 6 |
| B25 | Varyanta yeni dizi koy | 6 → 1 |
| B50 | Açık tampon boşaltmayı kaldır | 616263 → boş dosya, panik aynı |
| B61 | Satır sonu ekleyen çağrı kullan | `42` → `42\n` |
| S11 | Ham bellek çağrısını sayı yazmayla değiştir | G001 → kabul |
| B64 | Son satırı sil | Kaynak sayısı tablo boyunu aştı |
| B30 | Bağı TIP-005.09'a taşı | TIP-005.10 örneksiz kaldı |
| B23 | Kimliği B22 yap | Eksik veya çift kimlik reddedildi |

## Teslim kapıları

22.36.52–22.40.15 arasında aşağıdaki birleşik çağrı 0 döndü.
Kök dosyada olmayan 129 ve lint tarifleri için sürücü alt yapımı da yüklendi.

```sh
make -j2 -k -o selfhost/konak.kem -f Makefile -f tests/drivers/Makefile.drivers \
  calistir_dilkural129 calistir_dil_tanimi calistir_kitap calistir_uretilenler \
  calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint
```

| Kapı | Sonuç |
|---|---|
| calistir_dilkural129 | 134 bölümü 158,13 sn, 121 soru, 23 ret ve 294 yürütme. Eski bölüm 43,68 sn, 357 cümle, 179 örnek. Önceden kayıtlı C129-002 sürüyor. |
| calistir_dil_tanimi | 40 kural, 117 doğrulama, 137 çift, 278 hüküm |
| calistir_kitap | README ile 109 koşum, 32 ret, 0 parça. Yalnız kitapta 108 koşum ve 32 ret. |
| calistir_uretilenler | 65 güncel, 0 değişiklik |
| calistir_kapi_kayit | 940 farklı kapı, 94 gerekçeli istisna |
| calistir_kapi_kapsam | 631 çağrı kalıbı, 631 giriş |
| calistir_belge_baglari | 136 belge, 58 tarihsel veya dış ad, 40 açıklanmış kısa ad |
| lint | Uyarı yok |
| calistir_chatgpt_kopru | Ayrı kök çağrısında kart ve 322 test geçti. Dalga 99 önkoşulu da geçti. |

Atlanan kapı yok. Kayıt denetimi takım adlarını ve sayılarını listeler,
takımları çalıştırmaz. S36'nın bekleme tanığı üç kipte de görüldü.
ASan kipinin LLVM işlevlerinde `sanitize_address` ve çalışma zamanı
nesnesinde `__asan_init` ile `__ubsan_handle_*` simgeleri görüldü.

D8 · 22.44 · 16 sabotajın tamamı yakalandı. Taban ile son sürüm arasında
tanım 51.205 → 54.287 bayt (%6,02), 315 → 357 cümle. Sonuçlar ve iki bulgu
[inceleme notunda](codex134_bulgular.md). Görevde ayrıca adlandırılmış ek
havuz yok. 40 soru eşiğinin üzerinde 24 ek soru ve karşı örnek var.

Kapsam denetimi `git diff --name-only feb93dd5` üzerinden yapıldı.
134 alt yapımı paralel koşum ekindeki 3. madde uyarınca ayrı dosyada.
Tabanda bayat olan iki harita, yerleşik dizini ve cümle tablosu birlikte
son üretim commit'ine ayrıldı. Derleyici veya çalışma zamanı kaynağı
değişmedi. Dal değişimi, fetch, push, PR, birleştirme ve rebase yapılmadı.
