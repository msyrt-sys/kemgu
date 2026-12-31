# Dalga 169 · H2 ve H8

Taban `d2b48446e`, ölçüm aralığı `6e5d5c0c2..d2b48446e`. Saatler 29.12.2026, İstanbul.
Her bölümde `python3 -B tools/kapi/kapi_secici.py --taban d2b48446e` ile
`test_secili` seçimini önce çalıştırmadan sorguladım. Tam takım seçildiğinde
paralel koşum eki uyarınca yalnız ilgili kapıları doğrudan çağırdım.
Koşumlar en çok iki make işiyle, QEMU kullanmadan yapıldı.

1. 15.25 · Farkta 81 ayrı karar, TSV'de 101 gözlem. İki codegen ile 159 depo
   dosyasından başlayıp birleşik retleri ayırdım. 56 küçük örneğin eski yazımı
   kc125 ile kabul, bu ağaçta ret. İlk L001 denetimi rc=1. D-1427'de iki uç da
   42 döndü. Seçim `test_tumu`. Taban kapıları `calistir_kitap calistir_chatgpt_kopru lint`
   rc=0, 78 sn, 129 koşum + 36 ret, kart + 322 test.
2. 15.27 · Yedi derste 56 satırın her birinde eski yazım, gerekçe ve tam
   öneriye bağlantı var. `python3 -IB tests/kural169/ornekler.py /home/msyrt/Desktop/kc125/build/codegen`
   4,93 sn, eski kabul + güncel ret + çıktı 56/56. Tırnaklı metni korumak
   için TSV'de CSV tırnak çözümünü kapattım. Döngüde iki T002 de denetleniyor.
   Seçim `test_tumu`.
3. 15.35 · On derste kapsam tamamlandı. İlk denemede düzyazı denetimi
   ikinci dersteki üç kod için örnek istedi. Açılır ret blokları eklendi.
   `tools/belge/ornek_denetle.py` ile 137 koşum, 68 ret, 0 parça ve
   düzyazı geçti. Seçim `test_tumu`. Tanı dizini sonda üretilecek.
4. 15.36 · Sürüm notunda 56 eski/yeni çifti koduyla birer kez bulundu.
   G006'nın saklamayan alıcı örneği sınırlara eklendi. Satırların kanıt
   yorumları var. Seçim `test_tumu`.
5. 15.38 · `make -j2 calistir_kural169` 5,84 sn. İki işçiyle 56 çift, 40 blok
   ve 45 ek ölçüm. `calistir_dilkural129` (129 ve 134 mk parçaları) rc=0,
   61 sn. `calistir_belge154` (154 mk parçası) bağlantılarla rc=0, 5 sn.
   İlk kayıt, kapsam ve bütçe geçti. Üretilenler sonda yenilenmek üzere bayat.
   Seçim artık dokuz kapı, aralarında QEMU başlatan
   `calistir_bm_x86_belge15` olduğu için topluca çalıştırılmadı.
6. 15.39 · `calistir_kural169` temiz ölçüm 5,45 sn. Bozmalar gerçek
   denetimden geçiyor, kaynaklar geçici dizinde. Beşi de kırmızı oldu.
   * Yanlış tanı → “E002 bekleniyor. Gelen E004, çıkış 1.”
   * Derste yanlış kod → “E004 satırı yanlış.”
   * Notta silinen ret → “E004 geçişi eksik veya yinelenmiş.”
   * Çıktı 43 → “beklenen (0, '43\n'), gelen (0, '42\n')”
   * Ara genişlik 16 → “önerisi başarısız. kontrol rc=1 hata[E004]”
   * Seçim yine dokuz hedef, QEMU içeriyor.
7. 15.43 · İki toplu dosyadan sınırlı boş dizi için T014 ve tek kullanımlık
   işlev argümanı için T001 ayrıldı. Güncel toplam **103 ölçüm, 58 ret çifti,
   41 yeni kitap bloğu, 45 diğer ölçüm**. İki uçta 51/51 örnek kabul.
   `calistir_belge154 calistir_kural169` rc=0, 7 sn. İki uçtaki 58 çift
   ayrıca geçti. Tanım dayanakları ve C169-001…007 bulgularda. Dokuz hedeflik
   seçim QEMU içeriyor.
8. 15.45 · Son durumda 81 karar, 103 ölçüm, 29 farklı ret kodu. İki
   derleyiciyle 58/58 geçiş yeniden doğrulandı. Yeni kapı 5,89 sn,
   beş bozma ve make dahil **6,22 sn**. Dizin okunurken yenilemeden önce
   “Tanı dizininde CP005 için 05-tekkez.md eksik” yakalandı. Tek
   `uretilenler_yenile` koşusu iki dosyayı değiştirdi. Sonraki denetimde
   65/65 güncel. Dizin ve yüzey haritası son ayrı commit'te.
   `test_secili` seçiminde yine QEMU var. Görev dosyasında ek havuz yok.

### Teslim denetimi

Aşağıdaki komutların tümü rc=0. Koşum sırasında tam, geniş ve dayanıklılık
takımları çalıştırılmadı. Kapı kayıt denetimindeki takım sayıları yalnız
Make tariflerinin sayımıdır.

```sh
make -j2 -f Makefile -f tests/drivers/mk/129-dilkural.mk -f tests/drivers/mk/134-dilkural.mk calistir_dilkural129
make -j2 calistir_chatgpt_kopru lint calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_belge_baglari
make -j2 calistir_kural169 calistir_kitap calistir_belge_kapisi calistir_uretilenler calistir_kapi_secici
make -j2 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154
```

* Dil 129 ve 134 toplam 61 sn. 202 örnek ve 121 soru geçti.
  Mevcut C129-002 bekleme kaydı korunuyor.
* Köprü, lint, kayıt, kapsam, bütçe ve bağlar 80 sn. Kart ve 322 test,
  978 farklı kapı. Bütçenin 58 koşucu testinden biri `shellcheck`
  kurulu olmadığı için atlandı.
* Kitap, yeni kapı, belge, üretilenler ve seçici 31 sn. 137 koşum,
  69 ret, 0 parça. Belge 154 son koşusu 5 sn, 109 belge, 26 bozma.
* Yaklaşık 28 dakika. `git diff --check d2b48446e` temiz. Kapsam
  denetiminde 89 yolun tamamı izinli. Dal değişmedi. Push ve PR yok.
