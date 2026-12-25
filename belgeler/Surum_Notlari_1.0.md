# KEMGU 1.0 sürüm notları · Taslak

[Yayın kararı](KEMGU_1.0_Hedefi.md) henüz verilmedi. [Uyumluluk
kapsamı](surum/1.0.md) ve aşağıdaki deneyler taslağın durumunu gösterir.

## Denenebilen özellikler

- [Derleyiciyi kur](kurulum/README.md) ve [ilk programı](../README.md#ilk-program) çalıştır. Temiz kopyada tohumdan derleme, 42 ve 21 çıktıları ile dil sunucusu bağlantısı `make calistir_kurulum` ile sınanır.
- [Dil kitabında](kitap/01-baslangic.md) çalışan örnekler ve reddedilen programlar var. Çıktı ve tanı kodlarını `make calistir_kitap` denetler.
- [Sanal makinede](KEMGU_Kurulum.md) ARM64 seri kabuğunu, x86_64 USB açılışını ve imzalı PXE ile masaüstünü `make calistir_kurulum_qemu` ile dene.
- [Kılavuzdaki](KEMGU_OS_Kullanici_Kilavuzu.md) komutları ve Dosyalar üzerinden yardım metnini açmayı `make calistir_kilavuz` sınar.
- [Kullanıcı programlarını](KEMGU_OS_Program_Yazma.md) derleyip x86_64 konuğunda çalıştırmak için `make calistir_bm_x86_belge15` kullan.

## Bilinen sınırlar

- Küçük USB imajında her program bulunmayabilir. Bir komut çalışmıyorsa ilgili ELF dosyasının imaja eklendiğini kontrol et. [C92-001](../docs/drivers/codex92_bulgular.md) bu farkı gösterir. `make calistir_kurulum` kurulum imajını sınar.
- Çok baytlı karakter sabitlerinin değerine dayanarak taşınabilir kod yazma. [C81-003](../docs/drivers/codex81_bulgular.md) ve [açık dil kararları](dil/KEMGU_Dil_Tanimi_1.0.md#kararlar) bu davranışı uyumluluk kapsamı dışında tutuyor. `make calistir_dil_tanimi` örnekleri denetler.
- Tanı ve panik iletilerinin birebir metni değişebilir. Otomasyonda tanı kodunu ve hata sınıfını kullan. [C81-005 ve C81-006](../docs/drivers/codex81_bulgular.md) bu ayrımı açıklar. `make calistir_kitap` ret ve panik örneklerini çalıştırır.
