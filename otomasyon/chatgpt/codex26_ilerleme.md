# Dalga 26 ilerleme

Çalışma `codex/dalga26` dalında Claude'un `61e2961b` görev commit'i üzerinden başladı.

## Bölüm 1 — Konuk içi örnekleme

- `profil baslat`, `profil durdur` ve `profil oku` x86 ve ARM kabuğunda çalışır. Zamanlayıcı, BSP'de kesilen adresi 4096 örnekle sınırlı bir tabloya kaydeder. `tools/kapi/profil_rapor.py` adresleri çekirdek ELF'inin işlev aralıklarına göre sayar.
- Kâhin C ve self-host konuklarda boş raporu, geçersiz durdurmayı ve kayıt açıkken rapor isteğini sınadı. x86'da 63'er örnek, ARM KVM'de 10 ve 11 örnek alındı. Dört koşumda da örnekler çekirdek işlevlerine eşleşti.
- x86'da RIP yerine CS, ARM'da ELR yerine SPSR okuyan sabotaj dört koşumda da tüm adresleri sembolsüz bıraktı ve kapı çıkış kodu 2 verdi.

## Bölüm 2 — 64 MiB TCP

- Taban profilinin %98,8'i kabuğun `hlt` sonrasındaki dönüş adresine düştü. Bu adres ağ işleme süresini değil, zamanlayıcı kesmesinin uyandırdığı beklemeyi gösterir. TCP yeni bir gönderim yayımladıktan sonra kabuk bir kez 500 µs içinde yeniden yoklar. İlerleme yoksa kesme bekler.
- C ve e1000 QEMU, üçer bağımsız aktarım. Taban 14,467 / 14,456 / 14,497 sn. Yeni yol 4,530 / 4,511 / 4,528 sn. Medyan süre %68,7 azaldı, aktarım hızı 4,424 → 14,133 MiB/s oldu. Self-host yeni yol 5,414 sn sürdü. 64 MiB tel SHA-256, paket sırası ve kaynak sayaçları her turda doğrulandı.
- Yalnız hazır grup bütçesi dolunca yeniden yoklayan iki ara deney 4,41–4,42 MiB/s verdi. Bu denemeler teslim edilen uygulamaya dahil edilmedi.
