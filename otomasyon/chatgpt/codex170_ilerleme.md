# Dalga 170 · H1.6

Taban 216591b38, codex/dalga170. 29 Aralık, başlangıç 16.49 (TSİ).
Yalnız yerel, -j1 veya -j2, en çok iki QEMU. Paralel koşum eki uyarınca
takımlar entegrasyona bırakıldı. Seçici yalnız listeleme kipinde denetlendi.
İlk envanter dosyası için bile tek seçim yasaklı tam takımdı.

1. Taban ARM açılışı ve SUREC_TEKRAR=1 ile x86 arka + iş denetimi
   geçti. TCG öncelik dilimleri 100/100 ve 40/160. Envanterde 509
   kayıt var. Saat okumaları başlangıç ve raporlamayı da içeriyor.
2. PID ile sonlandırılan hesaplar sürekli. Doğal dönüş ve süre ölçümü
   aynı kaldı. Öncelik işi aynı işlemciye bağlanıyor. 16.58 itibarıyla
   iki hızda arka + iş, V1 (birer tur), ps/top ve ARM103 geçti.
   Normal TCG'de 100/100 ve 40/160 dağılımı korundu.
3. 17.08. ARM boşta uyku (TCG/GIC2, GIC3 ve KVM), x86 parola,
   altı yuva, kısa dayanım ve iki mimaride kabuk 102 iki hızda geçti.
   Parola kilidi 3000 konuk tiki. Yuva denetimine altı uyuyan PID koşulu
   eklendi, yeniden sınanacak. İki hız normal QEMU ve 20 ms'de 14 ms
   çalışabilen QEMU. İlk 1 milyonluk SMP yoklaması 4 vCPU'da 0,883
   Jain verdi. 0,95 eşiği korunarak yeniden ölçülecek.
4. 17.12. SMP 1/4 vCPU iki hızda geçti. Dört işlemcide 0,9993
   ve 0,9959 Jain, en yüklü vCPU işi 3,805 ve 3,902 kat azaldı.
   32 doğal dönüşlü klavye, x86 izleme (34 ve 100), ARM 103 ve
   104 iki hızda geçti. Görev 43 yavaş kapanışta seri satırı
   bölündü, yeniden sınanıyor. Ağaçta yetim PID kabuk beklemesinden
   önce toplanıyor. D-1128 ile karşılaştırma sürüyor.
5–6. Hız kuralı Dalga 167 ile çalışıyor. 761 Python dosyası temiz,
   doğrudan komutlar ve öncelik çifti için olumlu/olumsuz örnekler geçti.
   QEMU çalışmadan dönen komut deney başarısı sayılmıyor.
8. 17.13. build/kemgu --check ile yetki, yuk, ic_yuk, sinir, temkin
   retleri ve olumlu ikizleri doğrulandı. G006 kap adı Depo ve S ile
   ölçüldü. Tanı TSV değişiminden önce üretim (65/65), lint, 167,
   kayıt, kapsam, bütçe, bağlar, belge154 ve taşınabilir tarifler geçti.
   Dizin türevi yalnız build/d170/tani-dizini.md altında oluşturuldu.
