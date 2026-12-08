# Dalga 24 bulguları

## Başlangıç

Çalışma dalı `codex/dalga24`, görev commit'i `6fd7d8c3` ve çalışma tabanı
`d25a9296`. Taban, Dalga 23 entegrasyonunu ve D-926'yı içeriyor. Konak
`aarch64` ve 20 işlemcili. x86 konukları TCG, ARM konukları KVM kullanabilir.
Normal kullanıcıyla yalıtılmış ağ alanında yalnızca loopback arayüzü açıkken
KVM başlatması doğrulandı.

Kökte `bootstrap`, `test-drivers` ve `lint` hedefleri bulunmuyor.
`make -j10 build/kemgu build/codegen` ile iki derleyici hazırlandı.
`make -f tests/drivers/Makefile.drivers drivers_test` iki mevcut sürücü
testini geçti. `calistir_chatgpt_kopru` 174 testte C/self-host
karşılaştırmasını geçti. Kapı kayıt, bütçe ve seçici denetimleri de geçti.

Yerel `origin/main` referansı `3e469e7c` iken görev commit'inin farkı
121 yol içeriyordu. `AGENTS.md` sürücü izin listesinin dışında kalan
87 yol tabandan geliyor. Bunlar arasında `src/tip_kontrol.c`,
`selfhost/codegen.kem` ve `stdlib/regex.kem` var.

## Bölüm 1 — TCP yeniden iletim sayısı

`calistir_bm_x86_tcp_kayip` pcap'i S5 ile QEMU süreci kapandıktan sonra
okuyor. Etkin daldaki kapı konuk ve pcap sayılarını yan yana yazıyor.
Kayıt sayacı, yük taşıyan paketlerin yalnızca birebir başlangıç sıra
numaralarını karşılaştırıyor. Konuk, SYN ve FIN tekrarlarını da sayıyor.
Bir ACK pencere içindeki verinin bir bölümüne geldiğinde yeniden iletim
önceki bir paketin başlangıcı yerine o paketin içinden başlayabiliyor.

| Yük turu | Derleyici | Konuk | Eski pcap | Yeni pcap | Kayıt |
|---:|---|---:|---:|---:|---|
| 4 | C | 132 | 130 | 132 | `nic.MzMKFI.pcap` |
| 4 | self-host | 137 | 136 | 137 | `nic.yljpQw.pcap` |
| 5 | C | 133 | 132 | 133 | `nic.0oMitr.pcap` |
| 8 | C | 133 | 132 | 133 | `nic.VXni1s.pcap` |
| 10 | C | 131 | 130 | 131 | `nic.QucyRt.pcap` |
| 10 | self-host | 131 | 130 | 131 | `nic.9cDsBZ.pcap` |

18 CPU işçisi altında 10 çift koşum 147,78–166,79 sn sürdü.
Mevcut kapı 10/10 rc=0 verdi. 20 derleyici kaydının 6'sında eski
pcap sayacı konuk sayacının gerisinde kaldı. Aynı 20 pcap yeni
sayımla konuk sayacıyla tam eşleşti.

Yeni kapının aynı yükle yaptığı 10 bağımsız çift koşum
149,82–168,97 sn sürdü. 20/20 doğrulama geçti ve atlama olmadı.
Beşinci turun C kaydında eski sayaç 135, konuk 136, yeni sayaç
135 veri ve 1 FIN olmak üzere 136 verdi.

`nic.MzMKFI.pcap` kaydında 49152 portundaki 193 ve 194 numaralı
çerçeveler aynı FIN'i taşıyor. 49153 portunda 1589 numaralı ACK
göreli 981486 sıra numarasını onaylıyor. Ardından 1590 numaralı çerçevenin
`[981486, 982946)` sıra aralığı, 1583 ve 1584 numaralı iki eski çerçevenin
aralıklarına yayılıyor. Aynı kayıt başlangıcı ölçütü ikincisini de
kaçırıyordu. İkinci turun self-host kaydında iki yeni çerçeve ters sırada
kaydedildi ve aralıkları çakışmadığı için ikisi de yeni veri olarak sayıldı.
Tablodaki kalan beş farkın her biri bir FIN tekrarından geliyor.

Kontrollü yerel eş, ikinci bağlantının ilk FIN'ini bir kez alıp onaylamadı.
Her iki derleyicide konuk **5**, eski pcap **4**, yeni pcap **5**
yeniden iletim saydı. Kayda geçen çerçeveler dört veri ve bir FIN tekrarını
gösterdi. Ayrı kopyada FIN sayımını kaldıran değişiklik her iki kayıtta
rc=1 verdi. Yalnız birebir sıra başlangıcını sayan değişiklik
`nic.MzMKFI.pcap` kaydında `konuk=132 pcap=131` ile rc=1 verdi.
Son FIN'i kayıttan çıkaran negatif deneme `TCP FIN kayıtta yok`
tanısı verdi. Değişiklikler ölçüm aracı kopyalarına uygulandı.

Tam 4 MiB aktarım için ek kapı
`make -f tests/drivers/Makefile.drivers calistir_tcp_kayip_pcap`.
Mevcut SHA-256, kaynak kullanımı ve S5 denetimlerini çalıştırır.
Kapanmış kayıttaki SYN, veri ve FIN tekrarlarını konuk sayacıyla
eşitlik üzerinden sınar. Kapı ayrı sürücü Makefile'ında bulunuyor.
Ham günlükler ve pcap'ler `build/dalga24/` altında.
