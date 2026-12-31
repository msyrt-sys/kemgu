# Dalga 282 · Birikmiş derleyici bulguları
5.789 kaynakta kabul, ret, tanı kodu ve konumu değişmedi.
Örnek programın metin bölümü 15.848 bayt küçüldü. Tamamlama isteğinin komut sayısı %31,11–47,72 azaldı.
Yerel okumalar üst düzey ad değişikliğinden ayrıldı. Üç tanı ailesinde 19 örnek ve dört adaş modül çifti doğrulandı.
İki yama donuk beklentilere bağlı. Tip, sahiplik ve bellek kuralları karar listesinde kaldı.

## 1 · Öneri taraması

Başlangıç f577e24ab, görev 4beba9545. [Tarama tablosu](codex282_yamalar/tarama.md)
185–281 arasındaki raporları ve yinelenen kayıtların ortak tanıklarını
sınıflandırıyor. [Küçük örnekler](codex282_yamalar/taniklar.md)
C282-001…010 için uygulanan değişiklikleri ve ertelenen önerileri gösteriyor.

## 2 · Sonuçlar

| Bulgu | Taban | Son durum |
|---|---|---|
| 001 · İthal kapanış | Boş main 76.393, paralel ithalatıyla 92.241 bayt | İkisi de 76.393 bayt. Adresi dönen örnek -O0 ve -O3 ile 42 |
| 002 · Tamamlama | İstek başına 1 konum dizini | 0 dizin, aynı ham JSON-RPC yanıtı |
| 003 · Yerel bağ | Dört yerel okuma üst düzey düzenlemede | Hiçbiri düzenlemede yok. Yeni adı yakalayan yerel bağ varsa istek reddediliyor |
| 004 · T012 | Eksik alanın adı yok | Yapı ve alan adı, desene ekleme veya değer verme önerisi |
| 005 · T049 | Yöntem ya da uyuşmayan bölüm belirsiz | Yöntem ve ayrışan ilk bileşen. Parametre sırasına alıcı dahil |
| 006 · M001 | Eksik kol adı yok | İlk eksik kurucu, iç içe tek yükte yol |
| 009 · Adaş modüller | 005 ve 006'nın ilk sürümünde 4 iç ad | 4 kaynak adı, 4 geçerli onarım |

Konak ARM64 Linux. Boy için iki sürüme aynı Clang -O3 ve kdl_runtime.o
uygulandı. Ölçülen değer size aracındaki text sütunu. Dinamik LLVM komutları
245'in blok sayacıyla ölçüldü. Bir açılış ve kapanışın maliyeti aynı belgeye
tek istek eklenen oturumdan çıkarıldı. Bu oranlar duvar süresini ölçmüyor.

| Yorum satırı | Önce | Sonra | Azalma |
|---:|---:|---:|---:|
| 100 | 667.545 | 459.870 | %31,11 |
| 1.000 | 4.531.226 | 2.469.578 | %45,50 |
| 10.000 | 43.168.182 | 22.566.570 | %47,72 |

## 3 · Kalan kararlar

[Tek sayfalık karar listesi](codex282_yamalar/karar.md) aynı örnekte farklı
kuralların sonucunu ve öneriyi veriyor. Özellikle G412 ve G422'de ön yüz
kabulü geçerli nesne üretimi anlamına gelmiyor. Bu girdilerde imza ve
yerleşim kararı gerekli. C282-007 ve C282-008'in [sözcük](codex282_yamalar/C282-007.patch)
ve [T040](codex282_yamalar/C282-008.patch) yamaları yalnız geçici bir
derleyicide denendi. Ürüne alınmaları için kapsam dışındaki testlerin
beklentileri birlikte ele alınmalı. C282-010'daki LSP beklentisi tabanda da
eski. Ek LSP karşılaştırmasında iki sürüm de 57/58.

## 4 · Benzer yollar ve ek havuz

[269'un 5/6 kalan beş örneğinde](codex269_bulgular.md) eksik ayrıntı 0/5 → 5/5.
Sekiz komşu ret ile ilk tur 13/13 oldu. [İkinci ve üçüncü tur](../../tests/kusur282/ek.py)
aynı üç tanı ailesine döndü. Sırasız alan, Türkçe yöntem ve iç sonuçtan
sonra Türkçe desen, üçüncü parametre ve üç basamaklı yol sınandı. Her turda
0/3 → 3/3. Toplam 19 örnekte terminal ve dil sunucusu aynı notu gösterdi.
Düzeltilen kaynaklar IR üretti ve açık belgenin tanısı temizlendi.
Bu ölçü ayrıntı sayısıdır. 269'un donuk başlık puanı yeniden hesaplanmadı.

Ayrıca eşleşme kolunun komşu kola etkisi, kapanış parametresi, ilk değer,
döngü koleksiyonu, UTF-16 sütunu ve yeniden adlandırma çakışması denendi.
Altın çıktıdaki bir iç ad, iki modülün aynı tür adını kullandığı dört
ek örneğe götürdü.

## 5 · IR ve tanı karşılaştırması

İki ikili de aynı çalışma ağacındaki izlenen kaynakları aldı.
3.503 kabul, 2.286 ret. Retlerden 27'sinde yalnız insan iletisine not eklendi.
3.450 IR birebir aynı. [46 dosyada](codex282_ir.tsv) değişen 95 satırın
tamamında lambda tanımına internal eklendi. Çağrı yerleri, gövde ve
başka simgeler değişmedi. Bu dosyalarda arm64 ile x86_64-none için
92 karşılaştırma da birebir. Kaynağı değişen derleyicinin kendi kurulum
IR'ı ayrıca iki kuşak arasında karşılaştırıldı.

Yedi üretim reddi iki sürümde de aynı kaldı. cg_korpus altında
cg_red_kurucu_alici, cg_red_yarim_sonuc ve cg_red_yarim_sonuc_iki,
inceleme altında 5/t27_d1260_full_ok, 7/t05_deger_sonuc,
8/t13_yarim_sonuc_dizi ve 8/t27_yarim_sonuc_arg_hata.
Altın çıktıdaki 20 değişikliğin hepsi insan kipinde ret → ret.
Altın sonuç tablosu değiştirilmedi.

## 6 · Kapı ve tekrar

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kusur282
/home/msyrt/sinirli.sh python3 -IB tests/kusur282/eslik.py build/282/taban build/codegen
/home/msyrt/sinirli.sh python3 -IB tests/kusur282/olcum.py build/282/taban build/codegen
```

İkinci ve üçüncü komutlar 60 saniyelik kapının dışında. Yeniden ölçmek
için değişiklik öncesi build/codegen ile build/codegen.ll kopyalarını
build/282/taban ve build/282/taban.ll olarak saklayın.
Kapı geçici kaynakta dış simgeyi, gereksiz dizini, ad karışmasını,
eksik notları ve iç adları geri getirerek 26 kırmızı tanık arıyor.
[İlerleme notu](../../otomasyon/chatgpt/codex282_ilerleme.md) kapı
sonuçlarını içeriyor. [Belge envanteri](codex282_belgeler.tsv) başlıkla
sınırlı. Kökte veya belgeler altında yeni okur belgesi yok.
