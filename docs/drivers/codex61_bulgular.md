# Dalga 61 bulguları

## Görev ve taban

Görev dosyasında 12 ana madde ve üç ek var. Kullanıcının istediği
17 bölüm için son iki teslim maddesinin denetimlerini ayırdım.
T2 zaten style gövdelerini topluyor ve yer imleri için iki tarayıcının
ortak bir dosya yolu var. Bu iki yolu temel aldım.

## Karma içerik uyarısı

İlk C QEMU denemesinde GET ve POST doğru ulaştı. Uyarı açıldıktan sonra
Esc ile iptal denetimi 15 saniyede zaman aşımına uğradı. Masaüstünün
genel Esc dalı, girdi ve panel kapalıyken uygulama tuşuna gelmeden
çıkıyordu. Bekleyen HTTP onayını bu koşula ekledim. Kâhin iptalden
sonra sunucuda hiç istek olmamasını ve ayrı bir onaydan sonra tam bir
istek gelmesini denetliyor.

## Ölçekleme denetimi

3 → 5 genişliğinde x*3/5 ve x*3/6 tam bölmeleri aynı diziyi verir.
İlk mutasyon sessiz kaldı. 3 → 6 genişliğinde x=2 için doğru indis 1,
payda bir artınca 0. Bu ikinci örnek aynı bozmayı çıkış 5 ile yakaladı.
