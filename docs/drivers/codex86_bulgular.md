# Dalga 86 bulguları

## C86-001 · Alan referansında farklı LLVM temsili (H3)

Önem orta. Dizi içeriği değişiyor, alanın kendisine yeni değer atanmıyor. Görevdeki
IR eşitliği varsayımı yapı alanına referansta geçerli değil. Kaynakları ayrı ayrı
`build/kemgu --llvm ornek.kem` ile derleyip ilet gövdesini karşılaştır.

```kemgu
yapı Alan { xs: Dizi<tam32>; }
yapı Durum { alan: Alan; }
işlev yaz(a: &Alan) { dizi_yaz(a.xs,0,1); }
işlev ilet(d: &değişken Durum) { yaz(&d.alan); }
işlev main() -> tam32 { ver 0; }
```

İkinci sürümde `&Alan` ve `&d.alan` yerlerine `&değişken Alan` ve
`&değişken d.alan` koy. Beklenen aynı IR. İkisi de rc 0. İlkinde alan
load, alloca, store ile geçici yapıya kopyalanıyor. İkincisinde getelementptr
sonucu doğrudan geçiyor. Bu, dizi tanıtıcıları paylaşıldığında da görülebilen
bir temsil farkı. Alanı yeniden atayan genel durumda adres ve kopya farklı
davranabilir. Derleyici değiştirilmedi.

UEFI kabuk çekirdeğinde `UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem
bash test/bm_x86_uefi_harness.sh` ile doğrudan alan geçişi önceki
`aea5e61b2b9c69e4a50c0dae568cdbe573f13fe6271c9e1cd349d775f3e97feb` yerine
`9eede9ef1cbab889ce94752d590cc3cd4419bed6f7806089a2521c264dc6f9ee` üretti.
IR farkı yalnız blok_hmac_hesap ve blok_hmac_temizle içinde.

## Taban kapısı

x86 PVH kapısının UART denetimi yardımcı işleve taşınan port erişimini görmüyor.
Taban ve değişiklik sonrası aynı hata. Entegrasyon sırasında Dalga 84 sonucuyla karşılaştır.
Açık yerel yapı kopyalarıyla üçüncü derlemede de karma farklıydı
(`e66ae472201153dc242264170fd14c02a4e278227c42b4ecff7e235417af1162`).
Bu deneme geri alındı. Doğrudan değişken alan referansı korundu.

## Ürün ve ölçüm

- H5 sırasında sıfır baytlık PNG için BMP hatası alındı. CSV boş tabloyu
  başarılı sayıyordu. Boş veya kesik UTF-8 metin görüntüleyicide tuş bekleme
  yoluna girebiliyordu. Artık bu yollar hatayla dönüyor. Düzeltme
  görüntüleyiciye özgü, metin düzenleyicide boş belgeye izin veriliyor.
- Kayıt denetiminin Dalga 84 sürümü runtime/kem_ag_arm.kem yolunu reddetti.
  Görev 86 için ayrı yol listesi ve içerik karması denetimi eklendi. Dalga 84
  ayrı çalışırken önceki listesi aynen geçerli. Yasak 16 yol ayrı ayrı denendi.
- A aşamasında gözlenen x86 UART denetimi Dalga 84 birleşiminde de değişmedi.
  Makefile'da kapı zayıflatılmadı. Yardımcıya gerçek denetim akışını ve
  yardımcının içindeki iki port işlemini birlikte doğrulamak gerekir.
- H4'te ölçülen sınırlı geçici büyüme dışında turla orantılı birikim
  görülmedi. H5'te panik görülmedi. C86-001 dışında yeni bir derleyici
  veya çalışma zamanı kusuru saptanmadı.

## Ek havuz

G73 için x86_64 KVM karşılaştırması eksik. Bu ARM64 konakta x86_64
TCG kullanılabiliyor. Yerel koşucuya iki bağlantı denemesi de zaman
aşımına uğradı. 21 NBD kilidinde eski 50 ms yoklamanın nominal gecikmesi
LOOP'taki 70 sn farkı açıklamıyor. KVM'de açılış, NBD ve sync sayaçları
yeniden ölçülmeli. Beş uzun kapıdaki uyku ve olay süreleri ilerleme
günlüğünde. Klavye testinde toplam süre yaklaşık aynı kaldı.

## 1.0 sonrası

Kapsam dışı fikir uygulanmadı. Birden çok fiziksel ekran ve kullanıcılar
arasında pencere taşıma bu dalganın konusu değil.

## Önerilen LOOP metni

Dalga 86 — H3 imza taraması 1.019 dosyada sıfır, 74 kullanıcı ELF'i eşit.
UEFI alan referansları için C86-001 açık. H6 RAMFB altı uygulama, kilit,
ad araması ve bozuk PNG sonrası geçerli resim. H4 x86_64 TCG aynı konukta
6 pencere ve 17 kabuk uygulaması, ayrı /ev konuğunda 34 ek uygulama.
3→12 tur net fark sıfır. 11 programda yalnız kullanım veya hata yolu. H5 /ev 14 biçim
ve 56 bozuk örnek. Geniş takım ve tam takım entegrasyona bırakıldı.
