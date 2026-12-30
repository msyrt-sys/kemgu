# Dalga 248 ilerlemesi

Başlangıç 17.40 TSİ. Görev commit'i `0567c4507`, ebeveyni `3043b446a`.
Tam, geniş ve dayanıklılık takımları kullanıcı eki uyarınca entegrasyona bırakıldı.
Seçiciyi her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 0567c4507`
ile önce denetliyorum. Tam takımı seçerse çalıştırmıyorum.

1. 17.49 · ARM çekirdeği ve PC önkoşulları geçti. Dalga 218 girişinde iki
   mimaride 7 pencere ölçüldü. Başlangıçta ikinci çeviri kancası ilkini
   ezince 14 işaret yerine 0 geldi ve ölçüm reddedildi. Ortak geri çağrıyla
   iki konukta sıra 0..14. Boşta ve altı ek pencereyle ARM 1211456 / 2064480,
   PC 1539136 / 2392160 bayt. Seçim `test_tumu`.

2. 17.50 · Taban üretim ELF 1352408 / 1551784 bayt. Esnek terminalde
   geçmişi ilk tuşa bırakınca boşta 1090048 / 1417728 bayt kaldı.
   121408 bayt geri kazanıldı. İki konukta da altı açılış geçti. Erken
   ayırmayı geri getiren taban ölçümü yeni bellek tavanını aşıyor.
   Seçim `test_tumu`. İlk tuş ve geçmiş denetimi kapanışta.

3. 17.52 · Ortak 64 satırlık sunum şeridi 32 satır oldu. Menü 26+6,
   çubuk 24, iz 8 satır. Altı açıkken ARM 1779232, PC 1943072 bayt.
   Izgarayı doğrudan son ölçüde açma denemesinde iki konukta da altı
   uygulama toplamı değişmedi. Açılış başına komut kazancı %3 altında
   kaldığı için çıkardım. Seçim `test_tumu`.
