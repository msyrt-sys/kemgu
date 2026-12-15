# Codex Dalga 47 bulguları

## C47-001 — ARM64 SMP zaman aşımının kökü açık

Dalga 46 tam takımında `calistir_arm_smp_asiri` bir kez konuk zaman
aşımına ulaştı. Sayaç ve yerel toplam 13.738'de eşitti. Dalga 47,
Spark'ta iki host CPU'ya sabitlenmiş sekiz KVM vCPU ile üç yük dizisinde
0/30 hata ölçtü. CPU'lar %97,8–100 meşgulken en yavaş tur 11,466 sn sürdü.
Bu ölçüm yük altında ilerleme hızının değiştiğini gösteriyor. Eski hatanın
kökü, hata bu koşullarda yeniden görülmediği için açık. Konuk ve host
zaman sınırları aynı kaldı.

## C47-002 — Erken ESP kaydı ve genel init bekçisi

Çekirdek, ESP aygıtının başlatılması ve bağlanması tamamlanınca diske
yazabiliyor. Öncesindeki bir takılmada GOP ve seri konsol eldeki tanı
yolları. HDA'nın bekleme döngüleri güvenli biçimde sonlandırılabiliyor.
Senkron başlangıç çağrılarını herhangi bir talimatta kesip devam etmek,
devam eden DMA'yı ve kısmi sürücü durumunu geri alma sözleşmesi gerektiriyor.
Bu dalgada genel bekçi ve disk bağlanmadan önce ESP'ye yazım eksik.

## C47-003 — HTTP kapanışı yüklü tam takımlarda bekledi

İkinci ara tam takımda `calistir_bm_x86_http` yalnız `kemgu` turunda
son HTTP senaryosu sonunda 18 sn içinde iki etkin TCP yuvasını iade
edemedi. `codegen` aynı hedefi geçti. QEMU paket kaydında son `/son`
isteğiyle veri ve ACK alışverişi tamamlandı. İki taraftan da FIN veya
RST görülmedi. Önceki `/devam-yanlis` bağlantısında iki FIN görüldü.
Bireysel HTTP tekrarlarında süre sınırı ve kâhin aynı kaldı.
Üç yalıtılmış hedef koşusu iki derleyicide de geçti. Yüklü koşudaki
kapanışın kökü açık. Akış gözlemi `build/dalga47/ara5-duzeltme/http-zaman.txt`,
tekrar sonuçları `build/dalga47/ara5-duzeltme/http-tek-*.log` altında.

Onuncu bölümün tam takımında aynı hedef, aynı derleyicide ve aynı
istek dizisinden sonra iki etkin yuva bıraktı. İkinci paket kaydında
son bağlantının ilk HTTP yanıtından sonra konuktan ACK veya FIN
çıkmadı. Sunucu veriyi yaklaşık 1,2, 4,2 ve 10,2 saniyede tekrar
iletti. Ağda beklerken konuk tikini ve TCP yuvalarını ölçen ilk
tekrar geçti. Yüklü hatada son durumun doğrudan ölçülmesi gerekiyor.
Üç yalıtılmış HTTP hedefi iki derleyiciyle de geçti. Önceki başarısız
ELF ile iki host CPU'suna sabitlenen üç eşzamanlı konuk da geçti.
Süre sınırı değiştirilmeden HTTP kâhinine yalnız hata anındaki CPU,
tik, ağ sayaçları ve TCP yuvası durumunu yazan ölçüm eklendi.
Onuncu bölümün tam takım tekrarında iki derleyici de kapıyı geçti.
Süre aşımı dalı bu koşuda çalışmadı. Temel neden açık.

## C47-004 — Yüklü koşuda kısa AC97 alarm kaydı

Kapsam içindeki sürücü takımında `dalga45-saat-alarm`, `kemgu`
AC97 kaydında etkin ses aralığını 3.785 PCM çerçevesi ölçtü.
Kâhin en az 3.800 çerçeve bekliyor. Aynı koşudaki HDA ve
`codegen` AC97 turları geçti. Üç yalıtılmış tekrar ve sürücü
takımının sonraki koşusu iki derleyicide yeşildi. Kayıtlar
`build/dalga47/surucu-takimi-izinli.log`,
`build/dalga47/13-alarm-tek-*.log` ve
`build/dalga47/surucu-takimi-izinli-tekrar.log` altında.
