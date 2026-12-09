# Dalga 28 ilerlemesi

## 1. ext2 dosya oluşturma ve üzerine yazma

- x86 QEMU'da `bagla ext2-rw` ile yeni dosya ve kısa veriyle üzerine yazma geçti.
  Olmayan üst dizin ve dizine dosya olarak yazma reddedildi.
- Ayrı C ve self-host konuklarında `e2fsck -fn` temiz, `debugfs cat` çıktısı
  beklenen baytlarla eşit.
- Sabotajda grup sayaçları sabit bırakıldı. İki turda da `e2fsck` grup 0
  boş blok ve inode sayısı farkını yakaladı. Kaynak geri alındı.
- Derleyici farkı C28-001 için G/Ç geri çağrıları doğrudan parametre.
