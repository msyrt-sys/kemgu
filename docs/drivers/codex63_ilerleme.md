# Dalga 63 · G6 ve Okuyucu T5

Spark, 19.12.2026. Bölüm seçicileri git'in geçici dalsız kopyalarında,
önceki bölümün commit'ine göre çalışır. İlk taban d1160843.

## 1 · 16.10

QMP ve ESP ile iki x86 derleyicisi geçti. ARM64 iki derleyicide yüksek ve düşük BAR üzerinden 1024 bayt, sıfır yazma ve aygıtsız durum geçti. Üst 32 biti sıfırlayınca BAR geri okuma hatası ve kapı rc 1.

## 2 · 16.11

16 KiB, 8 GiB, G6 adresi, bozuk üst yarı, hizasız adres ve delikli maske iki derleyicide sınandı. Üst yarı sınırını kaldıran mutasyon çıkış 5 verdi. Q35 geçti.

## 3 · 16.13

Kılavuz ve yardım dizini yenilendi. İki çekirdeğin ESP raporu QMP ile karşılaştırıldı. Yüksek yerine düşük yazınca 0xc040004000 için rc 1.

## 4 · 16.14

Linux eşlemesi uygulamadan önce yazıldı. Yerel Linux başlıkları kullanıldı, tam kaynak yok. CRST, STATESTS ve durdurulmuş halka işaretçileri iki QEMU turunda doğrulandı. CORB kapalı mutasyonu rc 1.

## 5 · 16.15

RUN onayı yapay olarak geciktirildi. İki derleyicide ikişer ses denemesi geçti. Kurtarmayı kapatınca HDA akis SRST zaman asimi ile rc 1. İlk kâhin kapanışta denenen komutları beklenen günlüğe eklemiyordu, tam satır denetimi eklendi.

## 6 · 16.17

ses rapor komutu ve yardım eklendi. Gerçek hda-duplex 0, kimlik 1af40022, yol 3 2. STATESTS deneyinde 2 yanıt vermedi ve iki derleyicide ses dene geçti. Eksik yanıt satırı rc 1.

## 7 · 16.19

G6 seri hattı ve diğer HDA aygıtları için çekirdek günlüğü ayrıldı. QEMU seri tanı deneyinde 7 adım ve 1001,95 Hz, genlik 7000 iki derleyicide geçti. Yanlış adım numarası rc 1.

### 6 ve 7 için yardım düzeltmesi

Kılavuz dizini güncellendiğinde ayrı kabuk yardım verisi eski kaldı. Bölüm 6 seçicisi belge15 ile rc 2 verdi. dalga27_yardim.py --yaz ile ürettim. 5. bölüm tabanından iki bölümü yeniden ölçüyorum.

## 8 · 16.21

DET 0/4 boş, DET 1 en çok 100 yoklama, DET 3 bağlı. Ortak blok kaynağı değiştirilmedi. QMP ile tüm boş portlar ve çalışan kabuk iki derleyicide doğrulandı. DET 0 çıkarılınca rc 1.

## 9 · 16.23

Seyrek 1 GiB ESP ve 237 GiB ext4 ile iki çekirdek açıldı. PANIK satırı normal tahsis. QMP sıfır yazma, imaj bölgeleri aynı. tanınmadı etiketi silinince rc 1.

## 10 · 16.24

BPB bit 0 ile FAT[1] bit 27 ayrı denetlendi. Temiz ve yalnız FAT kirli imajlar C ve self üzerinde geçti. Temiz kapanış bitini ters yorumlayınca temiz imaj rc 1.

### Bölüm seçicileri

Bölüm | Taban | Kapı | rc
---|---|---|---
1 | d1160843e0 | 8 | 0
2 | 0cf0021d12 | 6 | 0
3 | d87107dcca | 4 | 0
4 | 941ec401f3 | 4 | 0
5 | 93ed102899 | 6 | 0
6 | 46a671c033 | 6 | 2
7 | 4553c5f2f0 | 6 | 2
8 | 69d3cd702f | 7 | 0
9 | 9b1eea9248 | 6 | 0
10 | af883c2d12 | 6 | 0
6 ve 7 düzeltme | 46a671c0 | 6 | 0

6 ve 7 için eski yardım dizini belge15 kapısını kırdı. Dizin yenilendi ve ortak seçici geçti. dalga55-cavs kapısı artık yedi yeni seri satırı QMP adresleriyle denetliyor. C ve self geçti.
