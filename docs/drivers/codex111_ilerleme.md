# Dalga 111 ilerleme kaydı

27 Aralık 2026, İstanbul. Dal `codex/dalga111`, oluşturulduğu nokta `6a66301d`, görev metni `5c0e258e`. Görev metni değişmedi. Yalnız bu çalışma ağacındaki QEMU süreçleri, geçici diskler ve yerel test sunucuları kullanıldı. Paylaşımlı makinede üç QEMU yuvası, tek işçili make ve üretilmiş programlar için `~/sinirli.sh` kullanıldı. Disk kapısının güç kesme işçileri de sırayla çalıştı.

## A · İlerleme ve yük

- 19.20–19.38 arası önceki beklemeleri ölçtüm. On işlemci işçisi 165 saniye çalıştı. Devamındaki tekrarlar paylaşımlı makinenin kendi yükünde yapıldı.
- 19.31 sonrası sekiz kapıda tekrarları başlattım. İlk yüklü turda GOP renkleri, çocuk çıkışları, klavye, fare, PS/2, disk ve görev sayaçlarında kayıp kanıtı çıkmadı. Tam sayılar kapanış tablosunda.
- 19.51'de `tests/qemu/bekle111.py` geçti. QMP durumu prelaunch olan iki vCPU'lu gerçek konukta bekleme 15,00 saniyede kesildi. Sanal saatli testler ilerleyen, duran, gerileyen, sahte ilerlemeli ve kapanan süreçleri ayırdı.
- 19.52'de `python3 -B tools/kapi/kapi_secici.py --taban 6a66301d` sonucu `test_tumu` oldu. Paralel koşum kuralı gereği bu seçimi çalıştırmadım. Bölüm kapılarını doğrudan koştum.
