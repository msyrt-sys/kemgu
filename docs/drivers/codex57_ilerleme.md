# Dalga 57 ilerleme kaydı

18 Aralık 2026, Spark, TSİ. Başlangıç 13.10. Ölçüm günlükleri yerel
`build/d57/` altında. Görev dosyasındaki 15 bölüm ve üç ek iş izleniyor.
Dalga 56 kayıtları tarihsel başvuru olarak korundu.

## 1. Başlangıç ölçümü · 13.14

[Ölçüm](dalga57_kapsam.md) iki araçta 192/384. İlk denemede eksik
bm_x86 nesneleri saptandı, oluşturulup yeniden koşuldu (once2.log).
Köprü 236 test, qtest iki araçta geçti. Self-host satırı çıkarılınca
rapor AssertionError ile durdu (m1.log). İlk engeller 18 yapı tanımı,
12 insertvalue ve 11 yetki tahsisi. Yapılardaki kesirli alanlar ilk hedef.

## 2. Kesirli sayılar · 13.20

İki araçla x86 ve ARM64 üzerinde 7 yeni program geçti (fp, fparm,
fparms). İşlem paketi SSE2 ve ARM FP kullanıyor. Dilim başına FXSAVE64
ve FXRSTOR64, 500.000 adımlı kesirli döngü. 10.205 ondalık örnekte
hem kısa hem dönüşlü biçim, 4.096 mantis denendi. x86 üzerinde doğrudan
IR 15 çalışma ve 16 ret, eski korpuslar 12 + 40 olumlu, 36 panik
(fpiro, fpreg). Önceki float retleri olumlu örneklere taşındı.
Çarpma yerine toplama iki konukta da 42 yerine 13 verdi (m2).
Kısa yazdırma doğrudan IR ile sınandı. Kaynakta kesirli_metin kullanılıyor.

## 3. İşlev değerleri · 13.32

İki araçta x86 15 program, ARM64 sekiz yeni program, x86 44 panik,
15 doğrudan IR ve 22 ret geçti (cl3, cla3, clneg2). F5 ret satırı
iki QMP ekranında doğrulandı (clf5). Ortam adını bir bayt kaydırmak
iki konuğun da 52 döndüren kapanışı derleme aşamasında reddetmesine
yol açtı (m3). cg_kapanis_golge ve cg_ciplak_islev_degeri ayrıca görev
başlatma gerektiriyor. Görevler kapsam ölçümünde reddedilmeye devam ediyor.
Dalga 18'in sekiz ortak kapısı ilk koşuda geçti (ilk18). Bu koşu sırasında
değişen x86 çekirdeği ayrıca tam takımda denetlenecek.
