# Dalga 178 · ilerleme

29 Aralık 2026, başlangıç 19.08 TSİ. Dal `codex/dalga178`, görev commit’i
`f741f580e`, ilk ebeveyn `76dec1c9a`. Kayıtlar `build/kapi178/` altında.
Ayrıntılı sonuçlar [bulgularda](../../docs/drivers/codex178_bulgular.md).

| Bölüm | Yerel commit | Ölçüm ve kapılar |
|---|---|---|
| 1. Eşleştirme | `1c467fe1a` | Ham tabanda çift dil deseni kırmızı. İki kapı birleştirildi. Seçili 4 hedef geçti. Kirli kabul yüzeyi H8.8’i bayat gösterdi, commit sonrası aynı kabul testleri geçti. |
| 2. Eski seçim | `af72376c4` | 9.518 yolun eski seçiciyle karşılaştırması birebir. 71 gölgede, 4 yolsuz. Seçili 4 hedef geçti. Ölçümle 13 sn. |
| 3. Birleşim | `53b9772f8` | 289 genişleme, 0 kayıp. İki kabul aracı örneğinde genel yük kapısı da zorunlu hale geldi. Seçili 4 hedef geçti. Ölçümle 14 sn. |
| 4. Denetim | `1a63a3955` | 20 çift birleşti, 4 yolsuz satır kalktı. Temizlik seçim tablosunu değiştirmedi. Seçili 4 hedef geçti. Ölçümle 18 sn. |
| 5. Kapı | `5721659bb` | Yeni dosyalar dizine alınmadan iki ölü desen yakalandı. Git dizinine alındıktan sonra 10 test geçti ve 4 bozma kırmızı oldu. Dil tanımı 40 kural ve 123 doğrulama, korpus 137 çift ve 278 hüküm. |
| 6. Geçmiş | `7dfb16ef6` | Son 30 birleştirme 1.526 kayıt, ana hat 955 kayıt. Her ikisinde 7 genişleme, 36 ek hedef, 0 kayıp. Ölçüm ve yeni kapı 12 sn. |
| Konak bağımlılığı | `7d57bf66d` | İki hesap programı adaştı. Geçici adları ayırınca hedef131 ve kanıt kapısı 19 sn’de geçti. 243 birim, 98.535 denetim. |

İlk dört bölümde `make -j2 test_secili TABAN=f741f580e` çalıştı. Beşinci
bölümde aynı komut yeni kayıt yüzünden yüzey haritasını bayat buldu.
Köprü 322 test ve dil kartıyla geçti. Altıncı bölümde yedi hedef seçildi.
Kapanışta üreticinin güncellediği Markdown dosyası seçime QEMU gerektiren
`calistir_bm_x86_belge15` hedefini ekledi. Dalga kısıtı nedeniyle bu aşamada
seçimi `python3 -B tools/kapi/kapi_secici.py --taban f741f580e` ile
okuyup izinli kapıları adlarıyla çalıştırdım. Tam, geniş ve dayanıklılık
takımları ile QEMU çalıştırılmadı. Birleştirme ve uzaktan işlem yapılmadı.

## Kapanış

- `kopru.log` 74 sn, rc=0. `calistir_chatgpt_kopru` (kart ve 322 test),
  `calistir_kanit161`, `calistir_senaryo167` (374 betik, 228 senaryo) ve
  `calistir_belge_kapisi` (9/9) geçti. Atlama yok.
- `kapanis.log` 21 sn, rc=0. `calistir_kapi178` (10 sınama 2,028 sn,
  4 bozma yakalandı), `calistir_kapi_kayit` (855 canlı satır, 985 kapı),
  `calistir_kapi_kapsam` (631 çağrı), `calistir_kapi_butcesi`,
  `calistir_kabul155`, `calistir_uretilenler` (65 güncel),
  `calistir_belge_baglari` (150 belge), `calistir_belge154` (373 örnek),
  `calistir_sabotaj158`, `calistir_tarif_tasinabilir` (149 dosya) ve
  `calistir_kapi_secici` geçti. Komut aşağıda.
- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers lint` 10 sn,
  rc=0, uyarı ve atlama yok. Haritanın tamamını ters sırada 9.518 yolda
  ayrıca denedim, değişen seçim yok.
- `calistir_kapi_butcesi` içinde 58 koşucu testinin biri atlandı.
  `tests/kosucu/kurulum_test.py` içindeki `test_shellcheck` için
  `shellcheck` kurulu değil. İndirme yapılmadı. Sabotaj158 envanterinde
  826 kayıt, 102 çözülemeyen kayıt, 0 hata var. Yerel geniş takım kaydı
  olmadığı için yerleşim ve yaş doğrulanmadı.
- Ek konak şemsiyesi ilk denemede hedef131, düzeltmeden sonra kural171
  yüzünden rc=2 döndü. `tek171.log` bağımsız tekrarda da aynı dokuz bayat
  beklentiyi gösteriyor. C178-001 bulgularda kayıtlı. İlgili dosyalar kapsam
  dışında kaldı. Dalga 178 görev metninde ayrıca ek iş havuzu tanımlanmamış.
- Belge envanteri yalnız kök ve `belgeler/` altındaki Markdown dosyalarını
  sayar. Bu dalgada o kümeye yeni belge eklenmediğinden parça yalnız başlık
  içeriyor. Yüzey haritası ve sabotaj envanteri kendi üreticileriyle
  yenilendi, son ayrı commit’e ayrıldı.

```sh
make -j2 --output-sync=target -f Makefile -f tests/drivers/mk/178-kapi.mk \
  -f tests/drivers/mk/155-kabul.mk -f tests/drivers/mk/154-belge.mk \
  calistir_kapi178 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi \
  calistir_kabul155 calistir_uretilenler calistir_belge_baglari calistir_belge154 \
  calistir_sabotaj158 calistir_tarif_tasinabilir calistir_kapi_secici
```

Kapanış 19.27 TSİ, yaklaşık 19 dakika. Altı bölüm tamamlandı.
