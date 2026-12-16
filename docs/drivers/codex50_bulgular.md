# Codex Dalga 50 bulguları

## C50-001 — Kapanmış TCP akışına ikinci pencere ilanı

Dalga 49 taramasındaki `codegen` kırmızısı ve güncel dalda CPU 8–9'a
sabitlenen `kemgu` kırmızısı aynı paket dizisini üretti. Bağımsız pcap
okuyucusu iki yönde de 1.048.576 bayt ve FIN doğruladı. Son paketler
aşağıda. Süreler QEMU pcap damgasıyla sunucu FIN'inden itibaren µs.

| Paket | Dalga 49 `codegen` | Dalga 50 `kemgu` | TCP penceresi |
| --- | ---: | ---: | ---: |
| SLIRP son verisi ve FIN | 0 | 0 | 65535 |
| Konuğun FIN ACK'si | 2081 | 814 | 864 |
| Konuğun aynı sıra ve onayla pencere ilanı | 2726 | 1447 | 4960 |
| SLIRP RST | 2729 | 1449 | 0 |

Uygulamanın alım halkasını boşaltması FIN onayından sonra yeni bir
pencere ilanı çıkarıyordu. SLIRP kapanmış akıştaki bu ilana RST ile
yanıt verdi. Konuk `TIME_WAIT` durumunda RST'yi `-104` olarak
uygulamaya bildirdi. İki QEMU koşusu da USB klavyeliydi ve konuk FIN
onayını en geç 2,081 ms içinde gönderdi. C47-003'ün kesmesiz PS/2
tekrarındaki işlenmemiş RX halkası bu paketlerde görülmedi.

TCP, alım FIN'inden sonra pencere ilanı üretmiyor. `TIME_WAIT`
sırasında gelen RST, uygulamanın veri sonunu hata durumuna çevirmiyor.
Açık bağlantıda geçerli RST hâlâ `-104` veriyor. İki denetimin
ayrı ayrı kaldırılması, her iki derleyicide sırasıyla test çıkış
`15` ve `16` üretti. Paket kayıtlarının kopyası
`build/dalga50/pcap/` altında.
