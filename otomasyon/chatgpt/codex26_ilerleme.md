# Dalga 26 ilerleme

Çalışma `codex/dalga26` dalında Claude'un `61e2961b` görev commit'i üzerinden başladı.

## Bölüm 1 — Konuk içi örnekleme

- `profil baslat`, `profil durdur` ve `profil oku` x86 ve ARM kabuğunda çalışır. Zamanlayıcı, BSP'de kesilen adresi 4096 örnekle sınırlı bir tabloya kaydeder. `tools/kapi/profil_rapor.py` adresleri çekirdek ELF'inin işlev aralıklarına göre sayar.
- Kâhin C ve self-host konuklarda boş raporu, geçersiz durdurmayı ve kayıt açıkken rapor isteğini sınadı. x86'da 63'er örnek, ARM KVM'de 10 ve 11 örnek alındı. Dört koşumda da örnekler çekirdek işlevlerine eşleşti.
- x86'da RIP yerine CS, ARM'da ELR yerine SPSR okuyan sabotaj dört koşumda da tüm adresleri sembolsüz bıraktı ve kapı çıkış kodu 2 verdi.
