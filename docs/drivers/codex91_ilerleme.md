# Dalga 91 · H2 ve H3

25 Aralık 2026, İstanbul. Başlangıç 02.07. Taban `origin/entegre/86-90` (f06bd676), görev d83efd00. ARM64 Linux. Son paralel koşum kuralıyla tam ve geniş takımlar entegrasyonda. Seçiciyi her aşamada `python3 -B tools/kapi/kapi_secici.py --taban origin/entegre/86-90` ile denetledim. Eşleşmeyen yol tam takımı seçiyor, çalıştırma yolu ayrıca sabit -j10 kullanıyor. Bu nedenle seçimin yerine bölüm kapılarını doğrudan koştum.

## A · Üretici (02.07–02.12)

- 24 özgün program, 30 işlem, 435 sırasız çift. 5 birim testi geçti. Her işlemi tek başına ve her girdiyi geniş iç diziyle derleyip çalıştırdım. İlk denemede yazma hedefi ve iki farklı genişliğin toplanması geçersizdi. Yapı alanı ve açık tip ile düzelttim. Eş adlı tipler ayrıca inceleniyor.
- Sabotajda üst bit 33 yerine 32 olduğunda ayırt edici test 8589934593 değerini bulamadı. İlk kopyanın yolu yanlıştı, bu koşumu kanıt saymadım. Dil kartı ve 320 köprü testi geçti. Seçim tam takım.
- Varsayım gereği yalnız son ifadesi tek bir tam32 değeri olan belirli girdiler dönüştürülür. İlk değer bir kez hesaplanır. Eklenen pozitif fark çıkarılır, çıkarma öncesinde bütün bitler sınanır. Girdilerin çıkışı 253 olamaz. Görev başlatma hatası sıfır üretir ve denetimi düşürür.

### Dil tanımıyla gerekçe

| İşlemler | Kural | Değişmeyen özellik |
|---|---|---|
| modul, takma, secili, yildiz, bol, esad | DT-MOD-001/002/003, DT-TIP-004 | Her dosya kendi özel tipini ve alanını kullanır. Dışarıya yalnız açık işlev ve skaler sonuç geçer. |
| genel, acik, genel_yapi | DT-TIP-006 | Tek somut T hem giriş hem çıkış tipidir. |
| sar, bagla, alan, liste, varyant | DT-TIP-004/005/011 | Yalnız bir sayı yakalanır. Kapanış aynı kapsamda tek kez çağrılır. |
| secimlik, sonuc, cesit, zincir | DT-TIP-007, DT-SOZDIZIM-002 | Doğru yük açılır. Zincirde yan etkisiz aynı ad ve ayrık sabitler şarttır. |
| kisa, blok | DT-TIP-007, DT-SOZDIZIM-002, DT-BEL-001 | Tek çağrı aynı yazılabilir alanı günceller. |
| tip, tipsiz, ara, dogrudan, golge | DT-TIP-002, DT-MOD-001, DT-CAL-001 | Sağ tarafın tipi bellidir. İç bağ dış sıfırı değiştirmez. |
| dongu, alici, odunc | DT-SOZDIZIM-002, DT-TIP-006 | İlk turda dönüş yapılır. Metot yalnız değer alanını okur. |
| gorev | DT-ES-001 | Kopyalanabilir sayı yakalanır, başarılı görev tek kez birleştirilir. |
| genis, icdizi | DT-TIP-002/003/004, DT-BEL-005 | Açık genişletme ve dinamik iç dizide geçerli indis kullanılır. Daraltma öncesi yüksek bitler denetlenir. |
