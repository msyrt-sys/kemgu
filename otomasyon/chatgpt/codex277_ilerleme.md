# Dalga 277 · Yerel ölçüm

31 Aralık 02.38 TSİ. Taban h0/k121 (e27680137), görev 261344753.
ARM64 Linux, sinirli.sh, en çok -j2. Seçiciyi her bölümde önce
tools/kapi/kapi_secici.py --taban h0/k121 ile denetliyorum. Tam takımı
seçtiğinde paralel koşum eki gereği test_secili çalıştırılmıyor.

- [x] 1 · 02.40. Tohumun yeniden ürettiği IR mevcut yapımla eşit.
  38 girdide yedi evre, sayaçlı ve asıl ikilinin IR ve tanıları eşit.
  Seçici test_tumu. calistir_lig276 geçti.
- [x] 2 · 02.40. 39 × 10 sıra. Tekil 37 girdinin toplamı ve ayrıca
  birleşik lig. Derleyici toplamına bir komut eklenince sıralama
  reddedildi. Seçici test_tumu.
- [x] 3a · 02.41. Tek işaretsiz sınama ve alt bayt. 38 eşlik geçti. Derleyicide lex 2.041.612.404 → 1.825.227.806.
- [x] 3b · 02.41. Boşluk ve yorumda ilk baytı yeniden kullanma. 38 eşlik geçti. Derleyicide lex 1.825.227.806 → 1.495.387.945.
- [x] 3c · 02.42. Kimlik ilk baytı ve ASCII aralığı. Derleyicide lex 1.495.387.945 → 1.314.356.930. 38 eşlik geçti.
- [x] 3d/e · 02.42. Dörderli ad özeti ve ham yazım. 38 eşlik geçti.
  Kabukta fh_ozet 812.512.952 → 611.405.257. Birleşik ligde aynı
  işlev 230.839 komut arttı. Lig yaz_str ve yb 8.985.906 → 6.198.191.
  Seçici test_tumu. Tohumla bütün ara adımlar kuruldu.

- [x] 4 · 02.47. Yapım 268 sn. Sabit nokta 16 sn, 377.772 satır,
  754 tanı (624 hatalı). CPU 18, altı RSS örneğinin en yükseği.
  Kabuk 126.808 → 126.796 KiB, derleyici 102.980 → 102.816 KiB.
  Seçici test_tumu. derhiz250 ve lig276 geçti.
- [x] 5 · 02.48. 20 satırda --check, 100 dönüşümlü çiftin en kısası
  380.165 → 368.965 ns. %2,95 eşik altında. CPU 19'da üç ek seri.
  tani269 ve altin_cikti geçti. Seçici test_tumu.
- [x] 6 · 02.50. calistir_derhiz277 3 sn, sınır 60 sn. Beş gerçek
  bozma ve altı tek komut aşımı yakalandı. Tüm tavanlarda eşitlik
  geçti. İlk ölçümde LTO henüz bağladığı dosyayı çalıştırmaya izin
  vermedi. Ayrı geçici dizinde tabanla ölçtüm. Yapım bitince asıl
  kapı da geçti. Seçici test_tumu.
- [x] Ek havuz · Sobel, kümeleme ve Sudoku. İkinci tur ikili,
  üçüncü tur sekizli. Üç iş ve birleşik ligde 12 eşlik geçti.
  Komut sayısı hiçbirinde dörtlü sürümün altına inmedi. İki aday elendi.
  Kısa adlardaki artışı ayırmak için yalnız d uygulanmış ikiliyle 38
  girdi tekrar ölçüldü. Son yapımın evre ve işlev dökümleri ilk son
  ölçümle birebir eşleşti. Seçici test_tumu.

[Ölçümler ve tekrarlama komutları](../../docs/drivers/codex277_bulgular.md).

## Korpus

256 ayrı bayt için --token eşliği geçti. 5.789 izlenen kaynakta
--check sonuçları eşit, 3.503 kabul ve 2.286 ret. İlk IR tarama
çağrısında eski betik -I ile komşu olc modülünü bulamadı. -B ile
yeniden başlatılan tarama aşağıdaki 17.367 çiftin tamamını bitirdi.
Çıkış kodu, stdout ve stderr karşılaştırıldı. Fark ve atlama yok.

| Hedef | Aynı IR | Aynı ret |
|---|---:|---:|
| Konak | 3.496 | 2.293 |
| arm64 | 3.496 | 2.293 |
| x86_64-none | 3.482 | 2.307 |

## Kapanış

16 kapının her biri tek hedefli make -j1 ile geçti. Günlüklerde
atlama yok. Altın sonuç kapısında bu çalışma ağacının x86 QEMU
çağrılarını flock ile tekilleştirdim. Liste yalnız koşulan hedefleri
içeriyor. Kapı kayıt denetimi diğer takımların tanımlarını da okuyor.

| Kapı | sn | Sonuç |
|---|---:|---|
| calistir_codegen_bootstrap | 16 | İki kuşak aynı |
| calistir_derhiz250 | 22 | 5 tavan, 25 kanca bozması |
| calistir_lig276 | 1 | 102 satır, 24.000 girdi, 80 panik |
| calistir_tani269 | 7 | 264 ret, 40 onarım, 39 bozma |
| calistir_altin_cikti | 5 | 4.634 satır, sıfır fark |
| calistir_altin_sonuc | 86 | 4.092 satır, 5 üyelik ve 7 sonuç bozması |
| calistir_chatgpt_kopru | 77 | Kart ve 323 test |
| calistir_derhiz277 | 3 | 6 tavan, 2 IR, 1 tanı |
| calistir_tarif_tasinabilir | 1 | 247 dosya |
| calistir_kapi_kapsam | 1 | 631 çağrı kalıbı, 631 giriş |
| calistir_belge_baglari | 1 | 163 belge |
| calistir_sabotaj158 | 3 | 1.230 kayıt, statik çözülemeyen 501, sıfır hata |
| calistir_kapi_kayit | 3 | 1.425 canlı satır, 1.084 kapı, 94 istisna |
| calistir_kapi178 | 3 | 10 test ve 4 bozma |
| calistir_uretilenler | 6 | 65 dosya güncel |
| lint | 10 | Uyarısız |

Harita satırının kaynakları önce commit edildi. İlk salt okuma
denetiminde sabotaj envanteri ve kapı yüzey haritası bayattı.
python3 -B tools/sabotaj/denetle.py --yaz ve make -j1 uretilenler_yenile
ile yenilendi. Yeni dolaylı bozma satırı statik olarak çözülemedi.
Beş bozma ayrıca derlenip çalıştırıldı. Sabotaj158 geniş koşum kaydı
olmadığını bildirdi. Yerleşim ve kayıt yaşı doğrulanmadı. Paralel
koşum eki gereği tam, geniş ve dayanıklılık takımları koşturulmadı.

31 Aralık 02.52 TSİ, yaklaşık 14 dakika. Görev commit'inden sonra 23
yolun tamamı kapsam içinde. h0/k121 farkında ek olarak Claude'un
görev dosyası var. Bu dosyada değişiklik yok. Dal codex/dalga277.
Yalnız yerel commit. Birleştirme, rebase, push, PR ve ağ erişimi yok.
