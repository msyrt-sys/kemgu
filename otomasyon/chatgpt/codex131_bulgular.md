Altı hedefte 157 çalışma zamanı işlevi ve belgelenmiş 137 dil adı incelendi.
Başlangıçta 91 ayrı simge en az bir çekirdekte eksikti ve altı hedefte 409 hücre bağlama hatası veriyordu.
42 simgenin eksikleri kapandı, 132 hücre düzeldi ve 49 çekirdek simgesi ile toplam 277 hücre açık kaldı.

## H1, H5 ve H8 için ölçüm

[Matris](../../docs/drivers/codex131_matris.md) her çağrılabilir simgeyi bir kez sayar. Aynı simgenin iki hedefte eksik olması iki hücredir. Geçersiz IR üreten üç tanı işaretçisi ve libc adları 157 sayısına girmez. Bir hücrenin açık olması, o hizmeti isteyen bir çağrının bağlanamayacağı anlamına gelir. Bugünkü ana çekirdekler ve kullanıcı programları o hizmetlerin tamamını kullanmıyor.

| Bağlanamayan hücre | Konak | ARM64 | BIOS | UEFI | ELF x86_64 | ELF ARM64 | Toplam |
|---|---:|---:|---:|---:|---:|---:|---:|
| Taban 31278a4d | 0 | 91 | 67 | 79 | 86 | 86 | 409 |
| Son ölçüm | 0 | 49 | 45 | 49 | 67 | 67 | 277 |
| Kapanan | 0 | 42 | 22 | 30 | 19 | 19 | 132 |

BIOS tahliyesiz derlendiğinden dört eksik bölge yardımcısını hiç istemiyor. UEFI sütununda hem olağan hem tahliyeli birleşimler var. 43 modülün 36’sında üç çekirdek sütunu da tam. Kalanlar ağ, bariyer, dosya, JSON, kilit, rastgelelik ve semafor modülleri. Örneğin JSON için kesirli sayı dönüşümü gerekiyor. Her satırın istediği simgeler matriste görülebilir.

Ortak metin ve dizi işlemleri ile yetki devrini ortak çalışma zamanına ekledim. Konuk derleyicisinde zaten tanımlı dört metin girişini yalnız çekirdek birleşimlerine koydum. MMIO genişlikleri ve seri hat girişleri mimari dosyalarında. ARM64 okuma bir bayt gelene kadar bekliyor. Konaktaki dosya sonunun seri hatta karşılığı yok. ARM64 hata çıktısı ve normal çıktı aynı seri hatta gider.

Açık gruplar süreç argümanları, konak dosya ve soket tutamaçları, iş parçacığı eşzamanlama nesneleri, kesirli sayı biçimleme ve ayrıştırma, işletim sistemi rastgeleliği ve OTP. Bunlara sabit başarılı sonuç vermek çağıranın sözleşmesini bozar. [Ret önerisi](../../docs/drivers/codex131/hedef-ret.patch) birleşik çıplak sistem biriminde kaynağı, satırı, hedefi ve eksik simgeyi göstermeyi amaçlıyor. Ayrı derlenen modülün başka nesnelerden alacağı tanımlar bilinmiyor. Yama yalnız `git apply --check` ile denetlendi, derleyiciye uygulanmadı. Harici nesne sağlayıcıları ve erişilemeyen dallar entegrasyonda ayrıca sınanmalı.

`belgeler/dil/yerlesik.md` içinde “yalnız konak” etiketi yok. Konak kaynağı olarak anlatılan `os_rastgele` çıplak hedefte de kabul ediliyor. Hedefe özgü bir ret gözlenmedi. Çıplak hedefte `yazdir` libc `puts` çağrısı üretir. Seri hat tanımları `yazdir_metin` için kullanılabilir.

## C131-001 · Konak yetki çağrısının imzası

`build/kemgu --llvm` ile aşağıdaki örnekte çağrı `call void @kdl_yetki_olustur(ptr %3, i16 6, i16 1)`. Konak `build/kdl_runtime_lto.ll` tanımı `[2 x i64] @kdl_yetki_olustur(i16, i16)`. Derleyici sonuç alanının adresini geçiriyor, konak C gövdesi yapıyı değer olarak döndürüyor. Aynı fark `kdl_yetki_delege` için de var. Simgelerin bulunması bu iki çağrının ABI uyumunu kanıtlamıyor. Bazı mantıksal sonuçlarda da LLVM türleri farklı, örneğin `kdl_metin_gecerli` için i1 ve i32. Bunlardan tek başına çalışma anında yanlış değer çıktığı sonucu çıkarılamaz.

```kem
işlev main() -> tam32 {
    // Yetki ABI’sinde sonuç alanının nasıl aktarıldığını gösterir.
    değişken y: yetki<MMIO> = yetki_olustur(6, 1);
    geri_al(y);
    ver 0;
}
```

Çekirdek gövdeleri sonuç adresi biçimini kullanıyor. Diferansiyel testte iki biçim kendi imzalarıyla çağrılıyor ve kimliğin geçerliliği, izin, tür, iptal ve yedek alanlar karşılaştırılıyor.

## C131-002 · Takım dışında kayıtlı bağımsız UART örneği

`calistir_uart_echo_bare_metal` daha önce `test/olcum/kapi_disarida.tsv` içinde rc 2 ile kaydedilmiş. Bu örnekte ana işlevin istediği bölge girişi yok. Aşağıdaki ölçümde `llvm-nm` çıktısında `U kdl_global_bolge_al` var. Bağımsız tarifteki nesneler bunu sağlamıyor.

```sh
build/kemgu --llvm test/ornekler/uart_echo.kem > build/echo131.ll
clang -target aarch64-unknown-none -ffreestanding -nostdlib -O2 -x ir build/echo131.ll -c -o build/echo131.o
llvm-nm -u build/echo131.o
```

Hızlı kapı bu kayıt durduğu sürece tam olarak bu eksiği beklenen olumsuz örnek olarak gösteriyor. Başka bir eksik oluşması veya beklenen tanının kaybolması kapıyı kırmızı yapar. Kayıt kaldırılırsa olağan kontrol geçerli olur. Üretim ARM64 çekirdeğinde bu eksik yok.

## C131-003 · ELF izin listesi

`tests/qemu/surec_elf.py` içindeki bağlama sonrası denetim, ortak çalışma zamanının yeni simgelerini kendiliğinden tanımıyor. `PYTHONPATH=tests/qemu python3 -B` ile `import surec_elf as e` sonrasında `e._semboller({"kdl_dizi_boyut"})` geçiyor. `e._semboller({"kdl_dizi_kapasite"})` ise `Kullanıcı ELF'inde dış semboller var` hatası veriyor. Kullanılmayan gövdeler ayıklandığında bu simgeler son ELF’te bulunmayabilir. Yeni bir kullanıcı programında kalıcı hale gelecek girişler için izin listesi gözden geçirilmeli. Bu ölçüm ELF üretmedi ve izin listesini değiştirmedi.

## C131-004 · Teslimde lint karşılaştırma tabanı

`lint100` sabit olarak `origin/main` kullanıyor. `git diff --check origin/main 31278a4d -- test/ornekler/kem_os_vfs_ortak.kem` zaten `4029: new blank line at EOF` veriyor. İlgili dosya bu dalganın kapsamı dışında. Görev tabanıyla ve özgün tarifle alınan sonuçlar [ilerleme notunda](codex131_ilerleme.md).
