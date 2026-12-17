# Dalga 54 · Spark

## 1. Donanım farkları

[G6 ve M900 tablosundaki](../../belgeler/G6_Mini_Donanim.md) 20
Intel kimliği yerel pci.ids ile eşleşti. Q470 yerine Q170 kimliği
verilince denetim reddetti. Görev dosyasını 7515ab06 ile karşılaştıran
kapsam kapısı ve lint geçti. İki derleyicide köprü 236 test, qtest
altı aygıt ailesi geçti. Başlangıçta calistir_kem_os_x86 davranış
denetiminden sonra UART komutlarının işlev içindeki konumunda kaldı.
Bölüm 5'te seri yoluyla birlikte yeniden sınanacak.

## 2. Deneysel Comet Lake Ethernet

Beş LM kimliği iki hazırlık yoluna ayrıldı. ME izni, K1 koruması,
ULP, PHY süreleri ve NVM otomatik yükleme maskesi ayrı denetlendi.
`dalga46-i219` C ve self-host ile geçti. 0d53 yerine bilinmeyen
0d54'ü seçmek çıkış 10, ME yönetiminde PHY sıfırlamak çıkış 26
verdi. Sürücü paritesi 18/18 (bir muaf ve bir atlama), host mock
4/4, lint yeşil. QEMU I219 sunmuyor. Fiziksel doğrulama yapılmadı.
