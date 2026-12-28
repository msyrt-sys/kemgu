# Dalga 127 · İlk masaüstü oturumu

Taban f6a99864, görev 8616f725. Tam takım entegrasyona bırakıldı.
Başlangıçta kemgu-te113w etkin olduğu için QEMU çalıştırılmadı.

## A1 · Envanter

`python3 -B tools/codex/envanter127.py > build/envanter127.tsv` güncel kaynak konumlarını
ve kılavuz satırlarını çıkarır. “sınanmadı” doğrudan gözlem saptanmadığını,
“belgelenmedi” metnin birebir bulunmadığını gösterir. Özellikle birleşik
kısayollar ve dinamik iletiler için sonuç ihtiyatlıdır. Fare dalları kaynak
koşuluyla, tanınmayan tuşlar ham koduyla görünür. Metin taraması sabit
etiketleri ve ileti parçalarını da içerir. Kapı adı deneyin adresidir,
o koşumun geçtiği anlamına gelmez.

## A2 · İşler

Kılavuzda 01–30, son on iş hata/iptal. İlk tarama 963 aday satır.
Seçici f6a99864 üzerinde artık tam takım seçmiyor. A sonundaki
`test_secili` QEMU'lu belge15 istediğinden etkin servis bitene ertelendi.

**Koşum kuralı ihlali** · ARM hazırlığında 18.19 civarında servis etkin iken
yanlışlıkla çağrılan calistir_kem_os_arm derlemenin ardından beş QEMU
deneyi çalıştırdı (build/hazir127.log, 57,6 sn toplam). Bunlar kabul
ölçümüne sayılmadı. Sonraki komutlarda yerel PATH koruması eklendi.

## B3 · Konak

`make -j2 calistir_gunluk_konak127` 2,57 sn, 56 koşul. Python'un
UTF-8 bayt konumları, sözcük aralıkları, posixpath ve merkez ölçek
hesabı karşılaştırıldı. İlk pikselde 1× yerine 2× sabotajı derlendi ve
çalıştırmada 10 ile reddedildi. İmzasız bayt karşılaştırması için iki
taraf da 0–255 aralığına alındı.
