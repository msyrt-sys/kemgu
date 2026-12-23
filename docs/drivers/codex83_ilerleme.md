# Dalga 83

## A — Envanter

- Taban h1/csiz (6af24338), görev 98b05fb7. ARM64, cmp build/kemgu build/codegen çıkışı 0. Yerel süre sütunu toplamı 12.318,279 sn. Bu değer CPU ölçümü değildir.
- `python3 -B tools/kapi/kapsam_listesi.py --envanter` ile kök ve sürücü Make veritabanında 505 farklı hedef, 620 çağrı kalıbı, 1.240 derleyici geçişi. TSV ikizleri ortak hedef adıyla gösterir. Sayım birimi betiğin bir derleyiciye ait girişi. İç QEMU açılış sayıları buna dahil değil. 16 şemsiyenin senaryo, aygıt, RAM ve turları ayrıca iki tabanda 504 kayıt.
- Ayrı tutulacak girdiler kesinti80 tohum 80 ve 81, dalga41 kurulu kesinti 410600 ve 410650, ARM hazır imaj ve ayrı bağlama yolu. Derleyici dışında kalan --tahliye, optimizasyon, profil, mimari, kip, yeniden açılış ve kalıcı disk sınamaları korunacak.
- `make test_secili TABAN=h1/csiz` beş hedef, rc 2. Kapsam, kayıt (281), belge ve seçici geçti, atlama yok. belge15 iki turda da eski kılavuz örneğinin bağlama komutu eksik olduğu için durdu. fsck_qmp komutu ve bağlama öncesi/sonrası bayt denetimi eklendi. Kılavuz 200 örnek, 520 satır ve 161 kâhin geçti. QEMU tekrarı B'de.
