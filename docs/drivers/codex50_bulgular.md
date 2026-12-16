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

## C50-002 — Ağ aracı kâhini arka işin yarım satırını okuyordu

TCP düzeltmesinden sonraki ilk yüklü taramada bir koşu kapanış
karşılaştırmasına kadar ulaştı. `nc` arka işi çerçeveleri iade etmişti.
Kâhin seri çıktıyı kopyaladığında `[1] nc.elf bitti cikis=0` satırının
satır sonu henüz yayımlanmamıştı. QEMU temiz kapandı ve eksik bayt
kapanış kaydında göründü. `build/dalga50/01-kapanis-yarisi.log` iki
çıktıyı da içeriyor.

Aynı beş saniyelik bekleme, çerçeve iadesiyle birlikte arka işin tam
başarı satırını bekliyor. Yakalanan yarım satır ve çıkış kodu 1 olan
şekil reddedildi. Gerçek tam satır kabul edildi.

## C50-003 — ARM SMP yükünde doğruluk ve ilerleme

İki CPU ve iki TCG yük konuğuyla yapılan üç taban turunda SMP PPI
oranı, aşırı abonelik kilidi ve paralel asal hızlanması üçer kez
kırmızıydı. Bilet kilidi matrisi iki turda kırmızıydı. Örneğin KVM
sekiz vCPU koşusunda kayıp 0 iken sekiz çekirdeğin yerel toplamı ve
ortak sayaç 10.461'de buluştu. İşçi başına 2.048 hedefinin bir kısmı
konukta ölçülen 12 saniye içinde tamamlanmadı.

`codegen` TCG sekiz vCPU örneğinde bir vCPU 1.573 ms çalıştı ve
5.660 ms koşulabilir olarak bekledi. Aynı örnek 16.384 işi ve FIFO
sırasını tamamladı. Üç `codegen` KVM örneğinde de yerel ve ortak
sayaçlar 16.384, kayıp 0 oldu. Paralel asalın tüm parçaları Python
eleğiyle eşleşti. Dört süreç hızlanması yük altında `kemgu` ile
1,190 ve `codegen` ile 1,290 ölçüldü.

Taramada `ilerleme` sütunu PPI bandını, asal hızlanmasını ve bilet
süresi sınırını bildiriyor. Bilet süresi dolduğunda kısmi sonucun
kabulü için pozitif ilerleme, kayıpsız sayaç eşitliği ve yazılmış
biletlerin tam FIFO sırası QMP belleğinden doğrulanıyor. Tamamlanan
koşulun ikinci FIFO evresi ve normal takımın süre sınırları korunuyor.

## C50-004 — Erken tarama kopyasında ABI 60 uyuşmazlığı

Dalga 49 taramasındaki üç ARM fd kırmızısı, x86 `surec_listesi`
dağıtıcısını üç argümanlı okuyan ortak ABI denetiminden geldi.
`929ed656` ile güncellenen denetim, `origin/main` (`1c722842`) üzerinde
belge, sarmalayıcı ve dağıtıcıda iki argüman okuyor.

Geçici bir kopyada belge üç argüman olarak yazılınca denetim `ABI 60`
satırı ve çıkış 1 verdi. Güncel `origin/main` üzerinde Spark'ta iki
CPU ve iki yük konuğuyla başlatılan on turun tamamı geçti. Ham
ölçümler `build/dalga50/04-arm-fd.log` ve `04-arm-fd-devam.log` içinde.

Ayrı taramanın daha sonraki `calistir_bm_x86_arac16` ve
`calistir_bm_x86_boru` kırmızılarında da aynı ABI 60 satırı bulundu.
Eski iki kapı üçer kez QEMU'ya ulaşmadan durdu. Güncel dalda iki
derleyiciyle çalışan altı araç ve on iki boru senaryosu geçti.

## C50-005 — Kapsam denetiminde Dalga 50 görev kaydı

İlk lint koşusunda Dalga 43 kapsam denetleyicisinin bilinen görev
dosyaları listesi Dalga 50 dosyasını reddetti. Listeye yürürlükteki
görev commit'i `925a7052` eklendi. Böylece dosyanın içeriği de o
commit'e karşı denetleniyor. Kaydı geçici olarak kaldıran mutasyon
aynı hatayı verdi. Geri alındığında sürücü lint kapısı geçti.

## C50-006 — Yerel giriş kâhini tek sözcüğü kabuk komutu sanıyordu

Dalga 49 ekranı kilitliyken tek sözcük kullanıcı adı olarak işleniyor.
Eski x86 kâhinleri kilitli ekrana tek başına `kimlik` ve `parola`
göndererek kabuk reddi bekliyordu. İki derleyicide parola istemi
geldi. Olumsuz kâhin çok sözcüklü satır gönderiyor. Kabuk reddi,
gerçek oturum açma ve parola değiştirme ayrı ayrı doğrulandı.

## C50-007 — Kilitli masaüstünden geçişte etkin süreçler

İlk geçiş denemesinde masaüstü beklemedeyken eski kabuk, çalışan
süreçler nedeniyle giriş denemesini reddetti. Ayrıca bir seri durum
satırı GOP giriş panelinin başlığını örttü. Çekirdek açıkça başlatılan
yerel değişimde aynı parola doğrulamasına izin veriyor. Giriş paneli
durum satırından sonra çiziliyor. İkinci kullanıcı doğrulanana kadar
ekran ve klavye sahipliği eski masaüstüne dönmüyor.
