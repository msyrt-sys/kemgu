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
