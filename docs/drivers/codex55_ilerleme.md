# Dalga 55 ilerleme kaydı

Spark, aarch64, yerel x86_64 TCG. Başlangıç 18 Aralık 2026 03.47 TSİ.
Günlükler bu çalışma ağacının build/d55 dizinindedir. Mutasyonlar
geri alındı. ELF önbelleğinin anahtarı birleşik kaynağı içerir.

## 1. IR ve denetim akışı

Dalga 54 tabanı iki derleyiciyle 3 doğru dönüş, 3 ret (base.log).
İşlev, sekiz parametre, yerel, dallar, eşzamanlı phi, tam32/tam64,
karşılaştırma, dönüşüm, bölüm/kalan ve sıfır paniği eklendi.
dalga54-elf ve dalga55-ir iki derleyicide geçti (1.log). İkinci
kapıda 6 çalışma ve 2 ret var. Kalanı bölümle değiştirmek iki
konukta da EBOB sonucunu 42'den 66'ya çevirdi (m1.log). 03.53.

## 2. Kullanıcı çalışma zamanı

Yazma ve çıkış çağrıları ELF içinde çözülüyor. Sabit UTF-8 metin,
satır sonu, işaretli tamsayı ve hata akışı destekleniyor. Ret tanısında
konum ve IR satırı var. Yazma yalnız başarılı bağlamadan sonra başlar.
dalga54-elf ve dalga55-ir iki derleyicide geçti (2.log). Sayılardan
sonra satır sonunu kaldırmak her iki konukta -23 ile 0'ı birleştirdi,
bayt karşılaştırması reddetti (m2.log). 03.55.
