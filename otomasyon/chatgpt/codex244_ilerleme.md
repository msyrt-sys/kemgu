# Dalga 244 · Linux kurulumu

30 Aralık 2026, İstanbul. Başlangıç 16.05, dalın ilk kaydı b1757894b,
karşılaştırma tabanı h0/k119-onar (f88e6c9c5). Konak aarch64, Clang 18.1.3.
Bölüm denemeleri `/home/msyrt/sinirli.sh python3 -IB tests/kurulum244/kapi.py` altında.
Seçimi önce `python3 -B tools/kapi/kapi_secici.py --taban h0/k119-onar`
ile okudum. Tam takım seçilirse paralel koşum eki gereği çalıştırmadım.
Bozmalar tek eşleşme sayılarak uygulandı, her seferinde özgün baytlar geri kondu.
- [x] 16.07.52 · 1 · İki bağımsız üretim aynı, 62 üye, 50 modül, 1788084 bayt. Geçici yolu sürüme katma ve fft.kem eksiltme ayrı ayrı rc=1. Seçim test_tumu.
- [x] 16.08.35 · 2 · 63 üye. Kurma, tekrar, kaldırma, mevcut dosya ve kırık bağ, değişmiş örnek ile ek not geçti. Kurucu kopyasında dosya reddini kaldırma ve notu silme rc=1. Seçim test_tumu.
- [x] 16.09.21 · 3 · Gerçek Clang 18, eksik Clang, 14.0 ve okunamayan sürüm, eksik LLD. Denetleme Clang olmadan geçti. 15→14 eşiği, eksik araç ve sürüm tanısı bozmaları ayrı ayrı rc=1. Seçim test_tumu.
- [x] 16.10.53 · 4 · Landlock altında 17 kılavuz satırı, 42/42, 1/3, 27/36 ve kaldırma sonrası proje geçti. Yanlış giriş dosyası 1/3/42 ile, dolu ev yalıtım hatasıyla rc=1. Seçim test_tumu. İlk Gün öncesi belge154 atölyede 7 hatayla kırmızı.
- [x] 16.11.49 · 5 · VSIX dosya listesi, dil ve gramer, kullanıcı ayarı, kurulu sunucuyla initialize ve shutdown geçti. Yanlış dil, yanlış yol ve LSP yerine sürüm yanıtı ayrı ayrı rc=1. Seçim test_tumu.
- [x] 16.12.09 · 6 · Sürücü alt yapımından 4,43 sn, 66 üye. tutar.kem adını bozunca make rc=2, eksik yol bildirildi. Harita denetimi kayıt sonrasında.
- [x] 16.14.09 · Harita · Yinelenen İlk Gün ve VSIX desenleri ayrıldı. test_secili TABAN=h0/k119-onar 7 kapı seçti, 8 sn sonra bekleyen yüzey haritasında durdu. Tur 2 · İlk kapının kaçırdığı 3/3 bozma şimdi rc=1. Biçimleyiciyi etkisizleştirme, Clang eşiğini 16 yapma, istemciye --help verme. İlk denemede ver 21 çıkış koduydu, yazdıran ve sıfır dönen örnekle çıktıyı ayrıca ölçtüm.
- [x] 16.15.03 · Tur 3 · Önce 0/3, sonra 3/3 yakalandı. Biçim denetiminin sürekli sıfır dönmesi, sürüm sorgusu hatasını yok sayma ve düzeltme yerine bozuk metin yollama rc=1. Olumlu koşum 6,9 sn. Seçim aynı 7 kapı.
- [x] 16.18.21 · Son okuma · Yardımda eksik bicim komutu ve özeti de yenilenmiş farklı modül baytları rc=1. 50 modül tek tek doğrulandı. Sürüm143 144 sn, 89 ve 8 üye, iki mimari, 34 kurtarma denemesi geçti. İki skipped 0 satırı dışında atlama izi yok.
