# Dalga 213 TCP aktarım ölçümü

Kapı `calistir_aktarim213`, araç [olc213.py](../../tests/aktarim213/olc213.py).
Aynı QEMU q35, TCG, tek vCPU, `restrict=on` yerel sunucu. Her yönde 16 MiB,
16 yankı, 1000 kısa bağ. al ve yaz bayt başına, tur ileti başına, kisa bağın
iki yönü başına konuk komutudur. Kullanıcı programının denetimi dahildir.

| Ölçü | VirtIO önce | VirtIO sonra | Linux VirtIO | E1000 önce | E1000 sonra |
|---|---:|---:|---:|---:|---:|
| al | 53,57 | 4,81 | 4,10 | 53,54 | 4,84 |
| yaz | 10,49 | 8,11 | 9,26 | 10,34 | 8,01 |
| tur | 10830 | 9796 | 18320 | 12330 | 11508 |
| kisa | 80080 | 67134 | 92559 | 85217 | 84158 |

Önce ve Linux sütunları Codex'in aynı gün aynı araçla aldığı ölçümdür.
Linux E1000 konuğunda ağ aygıtı açılmadı (SIOCSIFADDR), o sütun yok.
Bu yol yalnız x86-64'tedir, ARM64 aktarımı bu dalgada değişmedi. KVM süresi
yok, konak ARM64.

## Ne değişti

- Alınan kesit tek geçişte hem kopyalanır hem toplanır. Denetlenen bayt,
  kopyalanan bayttır. Sağlaması bozuk kesit yine bağa ulaşmadan atılır.
- Uygulama bağının alım halkası sıkışık (öğe başına bir bayt). Okuma,
  doğrulanmış kullanıcı aralığına doğrudan halkadan kopyalar. Halka 131072
  bayt ve sabit. DMA tamponu kullanıcıya eşlenmez.
- VirtIO bir bildirimde hazır bütün alımları toplar ve krediyi birlikte verir.
- Pencere veya cwnd veriyi MSS ortasında keserse kalan bekler (RFC 1122
  4.2.3.4). Uçuşta veri yoksa küçük kesit yine gider.

[sina.py](../../tests/aktarim213/sina.py) yeni kopyayı eski sağlamayla
1.000.000 rastgele boy, hizalama ve sarımda karşılaştırdı, hepsi eşit. Kapı
her koşuda 50.000 tanesini yineler.

## Kalanlar

- Alımda Linux yüzde 17 önde. Paket başına sabit giderin bir bölümü bağ
  yapısının kopyalanıp geri yazılması. Yerinde güncelleme denendi, dil
  ham gösterici üzerinden değiştirilebilir başvuruyu T022 ile yasaklıyor.
- Onay gecikmesi ve alım penceresi kuralına dokunulmadı, yeni iş yapılmadı.
