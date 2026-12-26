# KEMGU 1.0 sürüm notları (taslak)

## Kurulum ve desteklenen sanal donanım

- Linux'ta temiz bir kopyada tohumdan derleyiciyi kurup ilk programı çalıştırmak için [kurulum kılavuzunu](kurulum/qemu.md) izleyin. Denetim ilk programın 42 ve 21 çıktılarını, dil sunucusunu ve konuk kabuklarını sınar. (`calistir_kurulum`)
- x86_64 için QEMU Q35 ve OVMF ile USB ve sanal PXE açılışları sınanır. (`calistir_kurulum_qemu`)
- ARM64 için QEMU virt, VirtIO blok aygıtı, RAMFB, klavye ve tablet ile 1280×800 masaüstünden kabuğa dönülebilir. (`calistir_kurulum`)

## Kullanım

- x86_64 PXE hizmet imajı programları salt okunur RAM diskinden açar. HTTP sunucusu geçici dosyaları sunar. Seri konsol masaüstünün dört bölgesini özetler. QEMU denemesinde iç diske ve USB belleğe yazılmaz. (`calistir_pxe107`)
- x86_64 masaüstünde fare hareketi menünün yalnız örtülen satırlarını yeniler. Pencere turunda çizim sayıları ve ekran görüntüsü denetlenir. (`calistir_gecikme107`)
- Terminalde `calistir /ev/bin/a.ks` betiğin çıktısını ve çıkış kodunu gösterir. Görev yöneticisinde bir işi seçip Delete ile durdurabilir, Esc ile işlemden vazgeçebilirsiniz. (`calistir_betik105`)
- Dosyalar, düzenleyici, görüntüleyici, ayarlar, terminal ve görev yöneticisi ARM64'te kullanıcı sürecinde çalışır. (`calistir_arm_masa103`)
- Veriden bulunan `merhaba` programının ilk argümanı iki mimaride de `/ev/bin/merhaba.elf` olur. (`program103_iki_mimari`)
- ARM64'te dört sanal işlemci sekiz ELF işini paylaşır. 200 süreç kapandıktan sonra açık veri dosyası kalmaz ve 3.584 çerçeve serbesttir. (`calistir_arm_smp105`)

## Bilinen sınırlar

- Ağ deneyi dört dinleyici, 16 etkin TCP akışı ve tek dinleyicide dört bekleyen bağlantıyı kapsar. Sunucunun bir akışı yarıda kapandığında kalan 15 yanıt denetlenir. (`calistir_ag105`)
- İki saatlik masaüstü ölçümü ile sekiz saatlik dayanıklılık koşusu ayrı kaydedilir. Kısa denemeler sekiz saatlik kabul için kullanılamaz. (`calistir_omur105`, `calistir_omur105_8s`)
- Bu taslağın donanım kapsamı QEMU ile sınırlıdır. Fiziksel kartlar için kurulum sonucu vermez. (`calistir_kurulum_qemu`)

## Sürüm numarası

- Taslakta ana ve alt numara noktayla ayrılır. İlk sürüm `1.0` biçimindedir. Bir düzeltme eklenirse üçüncü sayı birden başlar, örneğin `1.0.1`. Dosya adı ve başlık aynı sürümü taşır. (`calistir_surum105`)
