# Dalga 143 · H8 · yerel paket provası

Taban `252e245e`, dal `codex/dalga143`, Linux aarch64. Başlangıç 29.12.2026 02.38 TSİ.
Koşumda en çok iki make işi, bir QEMU ve derleme başında en az 10 GiB kullanılabilir bellek.
Tam takım ve yayımlama entegrasyona bırakıldı.

- A1 · 02.42 · Tek içerik listesi, iki arşiv, yerel tohumdan gelen konak derleyicisi, çalışma zamanı ve ayrı dizinlerde yeniden kurulan sistem imajları. Liste denemesinde 84 dil ve 7 sistem üyesi, eksik ARM diski reddedildi. Gerçek arşiv sayıları sonraki eklerle aşağıda.
- A2 · 02.44 · Tarama kullanıcı, ev, e-posta ve üç özel IPv4 aralığını reddetti. NUL sonlu LLVM sembollerinin birleşmesinden doğan sahte e-postayı ayırdım. USB'de gömülü kılavuzun üç sanal adresi gerçekten yakalandı. Yalnız özel yapım dizinindeki örneği aynı bayt boyunda TEST-NET-1 ile değiştirdim. Her paketlemede tohum bağlamayı yineleyen ilk ölçümü kestim, kök make'in güncel derleyicisini girdi alıyorum. İki konuk çekirdeği her seferinde ayrı dizinde derleniyor.
- A3 · 02.50 · Giriş betiği sürüm, tip denetimi, standart kütüphane ile 1 ve 3 çıktıları, boşluklu Türkçe çıktı dosyasında Merhaba verdi. Derleyiciye öneri yalnız yama olarak eklendi. `git apply --check` başarılı.
- A4 · 02.51 · `ilk ev Ş` altında kurulum, aday1 → aday2 güncelleme ve kaldırma başarılı. İki sürüm de 42 verdi. Doğrulanmış dizini etkinleştiren bağ atomik değişir. Yalnız doğrulanan dosyalar ve boşalan üst dizinleri temizlenir.
