# Codex Dalga 47

## 1. Intel ağ kapıları

Aynı anda soğuk başlayan iki alt make aynı `build/codegen.ll` üzerinden
çalıştı. İlk koşumda `build/codegen` bağlanırken `main` bulunamadı
(`build/dalga47/01-ilk.log`). Her iki kapıya ortak derleme önkoşulu
bağlandı. Test betiklerinin aygıt ve ağ kâhinleri korundu.

Önceki koşumda ortak önkoşula rağmen igb, seri kabuk girişi sırasında
`tahliye: kopya tahsis edilemedi` ile kesildi
(`build/dalga47/01-son.log`). Seri yankı her tuşta satırın bütün ara
UTF-8 öneklerini ayırıyordu. Yankı artık düzenleyicideki kod noktalarını
sırayla gönderiyor. QEMU'da paralel e1000e ve igb kapılarının iki derleyicideki
dört aygıtlı ve dört aygıtsız koşumu geçti. Ayrı seri kapısının iki
derleyicideki COM1, COM2, geçersiz ayar ve aygıtsız koşulları geçti.
Kayıtlar `build/dalga47/01-seri-duzeltme.log` ve
`build/dalga47/01-seri-kapisi.log` altında.
