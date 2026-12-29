# Dalga 202 · Derleyici ve çalışma zamanı bulguları

Depo kökünde `python3 -B tests/lig202/incele.py` dört küçük örneği iki
yerel girişle LLVM'e çevirir, çıktıları karşılaştırır ve ARM64
komutlarını sayar. `git apply --check docs/drivers/codex202_yamalar/*.patch`
iki çalışma zamanı taslağının metin bağlamını doğrular. Taslaklar
uygulanmadı, bunlar için bir hızlanma iddiası yok.

## C202-001 · Mantıksal maskede genişletme

```kem
işlev maske(b: Dizi<tam8>) -> mantıksal {
    değişken v: vektör<tam8, 64> = vektor_yukle(b, 0);
    değişken h: vektör<tam8, 64> = vektor_doldur(90);
    değişken m = vektor_esit(v,h);
    ver vektor_veya_azalt(vektor_alt(m) | vektor_ust(m));
}
```

`icmp eq <64 x i8>` sonucunun her şeridi i32'ye genişliyor. Ardından
iki `shufflevector <64 x i32>` ve `llvm.vector.reduce.or.v32i1`
geliyor. Clang -O3 ARM64 gövdesinde 12 cmeq, 12 ushll, 4 ushll2 ve
bir umaxv sayıldı. Aynı aramayı önce baytları bölerek yazınca 8 KiB
indeks denemesi 686 ns'den 311 ns'ye indi. İki farklı koşum olduğu
için farkın tamamı bu komutlara yüklenemez.

Öneri, karşılaştırma sonucunun yalnız alt ve üst yarılarının VEYA
indirgemesine gittiği durumda doğrudan özgün i1 maskesini indirgemek.
Şeritler saklanıyorsa veya başka kullanıcı varsa i32 gösterimi korunur.
Ayırt edici testler yalnız 31, 32 ve 63. şeritte eşleşen girdilerdir.

## C202-002 · Üçlü birleştirme ve tekrar

```kem
işlev uc(a: metin, b: metin, c: metin) -> metin {
    ver metin_birlestir(metin_birlestir(a,b),c);
}
```

```llvm
%6 = call ptr @kdl_metin_birlestir_r(ptr %rho, ptr %4, ptr %5)
%8 = call ptr @kdl_metin_birlestir_r(ptr %rho, ptr %6, ptr %7)
```

Eşit uzunlukta üç metin için iki tahsis, sonlandırıcılar hariç
5n bayt yazım var. [Yardımcı taslağı](C202-002.patch) önce ara
boyu, sonra toplamı denetler ve tek tahsise 3n bayt yazar. Bu
yardımcı tek başına çağıranı değiştirmez. Üreticide yalnız aynı
bölgeye giden, iç sonucu başka yere kaçmayan ve üçüncü girdisi
önceden hesaplanmış çağrılar birleştirilmeli. Böylece yan etki ve
panik sırası korunur. Tekrar için aynı yardımcı üç eş parça alabilir.
Genel n için ayrıca geniş boy çarpımı, ilk taşmada aynı ileti ve
boş girdide sabit maliyet gerekir. Değişkenle biriktirme denemesi
ikinci çağrıda yerinde büyümeyi garanti etmedi.

## C202-003 · Satır okurken bayt başına ekleme

```kem
işlev sat(h: DosyaTutamacı, d: Dizi<dtam8>) -> tam32 {
    ver dosya_parca_oku(h,d,65536,doğru);
}
```

`call i32 @kdl_dosya_parca_oku(ptr %rho, i64 %3, ptr %4, i32 65536, i32 1)`
çağrısının son argümanı LF kipini seçer. Bu kolda her baytta
`KDL_DOSYA_BAYT` ve `kdl_dizi_ekle_tam` çalışır. 8192 baytlık
satırda 8192 ekleme var. [Kapasite içi yazım taslağı](C202-003.patch)
büyümeyi eski işleve bırakır. LF sonrasını tüketmez. Ayrı ölçümde
65535–65537 bayt, CRLF, ardışık iki okuma, NUL sonrası hata ve EOF
sınanmalı. Toplu okuma için okunmuş fazlayı tutamaçta saklamak ve
diğer okuma girişlerine aynı sırayla aktarmak gerekir.

## C202-004 · Bayt dizisi sahipliği

```kem
işlev bayt(s: metin) -> Dizi<tam8> { ver metin_baytlari(s); }
```

`call ptr @kdl_metin_baytlari_r(ptr %rho, ptr %2)` arkasında
`strlen`, dizi kapasitesi ayırma ve `memcpy` var. 8192 baytlık
aramada C doğrudan okurken kitaplık aramaya başlamadan aynı 8192
baytı kopyalıyor. Bu örnekte dizi dışarı döndüğü için kopya
zorunlu. İç kullanımda yalnız okumaya giden ve adresi kaçmayan
geçici diziler için üretici, metin ömrü boyunca salt okunur
bir dizi başlığı kullanabilir. Yazma, bilinmeyen çağrıya geçirme
veya geri döndürme bu dönüşümü engellemeli. Özellikle
`degistir_ilk` için özel kopya kalmalı.

Dosya yerleşiği `Dizi<dtam8>` doldurur. Metin kurucusu
`Dizi<tam8>` alır. Dönüşümün tek tüketicisi bu kurucuysa ve
sınırlar kanıtlıysa çalışma zamanındaki bir bayt genişliği
kontrolünü koruyarak doğrudan kaynak aralığını kopyalamak ara
tamponu kaldırır. NUL denetimi ve çağıranın bölgesi değişmemeli.
