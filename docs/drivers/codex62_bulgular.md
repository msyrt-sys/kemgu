# Dalga 62 bulguları

## C62-001 · Yerel bak ile kaynak.bak

Aşağıdaki dosyayı build/d62/tekrar.kem olarak kaydedip
`bash otomasyon/chatgpt/dogrula.sh build/d62/tekrar.kem` çalıştırdım.
C denetledi, bağladı ve 0 döndürdü. Self denetimi geçti, clang bağlama
adımında Plan dönüşü yerine i32 gördü. Test yardımcısına ornek_plan
adını verince iki derleyici geçti. Derleyiciye dokunulmadı.

```kemgu
kullan test::kullanici::tarayici::kaynak::{ baytlar };
kullan test::kullanici::tarayici::okuma::{ Okuma, oku };
kullan test::kullanici::tarayici::yerlesim::{ Plan };
işlev bak(s: metin) -> Plan {
    değişken a: Dizi<Okuma> = oku(baytlar(s),"https://a/",320);
    ver a[0].plan;
}
işlev main() -> tam32 {
    değişken p: Plan = bak("a");
    ver p.boy-16;
}
```

## C62-002 · Kaydedilen satır sonu

İlk QEMU koşusunda Esc genel masaüstü çıkışını tetikledi. Kayıt onayı
bu koşuldan çıkarıldı. Tekrarda FAT okuyucusu LF yerine iki yazı
karakteri gördü. KEMGU sabitindeki ters eğik çizgi ve n hem testte
hem uygulamada aynı sonucu verdiğinden konak testi bunu kaçırmıştı.
Üretim ve birim testi kod_metin(10) kullanıyor. İmaj kâhini Python
UTF-8 ve LF beklentisini koruyor.

## C62-003 · U+FFFD glifi

QMP beklentisinde soru işareti kullandığım için bozuk UTF-8 ekranı
eşleşmedi. psf_kahin.font_yukle() ile U+FFFD için glif 4, soru işareti
için 63 ölçtüm. Kâhin artık doğrudan U+FFFD glifini çiziyor.

## C62-004 · Dar sütunda kaybolan harf

32 pikselde ABCDEFGHIJKL ile Ş yan yana gelince eski dağıtım ikinci
hücreye kenarlıklar dışında bir harf genişliği bırakmadı. Eklenen
regresyon testi çıkış 7 verdi. Her sütunda en az bir glif için pay
ayrılıyor. Tablo sığmazsa yazı düz akışta kalıyor. Hücre dışındaki
metin ve birden çok açıklama da bu yola alındı.

## C62-005 · Okuyucu araç çubuğu

İlk yük taramasında dalga60-masa rc 2 verdi. Bul ve Kaydet eklenirken
Okuyucu adı kaldırılmıştı. T2 kâhini ilk satırı 15 saniyede bulamadı.
Adı geri koydum. Düğmelerin piksel konumlarını ve iki tıklamayı T4
kayıt sınamasına ekledim. T2 beklentisi ve zaman sınırı değişmedi.

## C62-006 · İlk liste düzeyi

Araç çubuğu onarıldığında dalga60-masa ilk belgenin (25, 113)
pikseline kadar ilerledi. Dış ul için eklenen girinti HTML yazısını
16 piksel sağa taşıyordu. T2 gibi dış im satır başında kalıyor, her
iç liste bir yazı yüksekliği kadar giriyor. Konak testi dış ve iç
konumları birlikte denetliyor.
