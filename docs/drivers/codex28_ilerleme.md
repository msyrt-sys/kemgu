# Dalga 28 ilerlemesi

## 1. ext2 dosya oluşturma ve üzerine yazma

- x86 QEMU'da `bagla ext2-rw` ile yeni dosya ve kısa veriyle üzerine yazma geçti.
  Olmayan üst dizin ve dizine dosya olarak yazma reddedildi.
- Ayrı C ve self-host konuklarında `e2fsck -fn` temiz, `debugfs cat` çıktısı
  beklenen baytlarla eşit.
- Sabotajda grup sayaçları sabit bırakıldı. İki turda da `e2fsck` grup 0
  boş blok ve inode sayısı farkını yakaladı. Kaynak geri alındı.
- Derleyici farkı C28-001 için G/Ç geri çağrıları doğrudan parametre.

## 2. ext2 dizin işlemleri ve çift dolaylı yazma

- x86 kabuğunda dizin oluşturma ve kaldırma, dosya silme, aynı ext2
  bağında inode'u koruyarak yeniden adlandırma ve taşıma.
- İki ayrı QEMU turunda dolu dizin ve kendi altına taşıma reddedildi.
  `e2fsck -fn` temiz. `debugfs stat` tek ve çift dolaylı blokları
  gösterdi. 16 MiB veri SHA-256
  `0782b057bf5251a2751ccbb4596cd558e93b998afa3e2e359573074fefc3d8b7`.
- Dizin taşındığında hedef üst dizinin bağ sayısını artırmayan sabotajı,
  iki turda da `e2fsck` inode 16 bağ sayısı farkıyla yakaladı.
- Büyük aktarım çerçevelerden blok aygıtına yapılır. C28-002 nedeniyle
  aktarım işlevini kabuk giriş noktası geçirir.
