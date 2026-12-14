# Dalga 44 mutasyon envanteri

Günlükler Spark'ta `build/dalga44/` altında. Çift günlükler C ve öz derleyicinin ayrı konuklarını içerir.

| Bölüm | Kapı | Mutasyon | Ölçülen reddetme | Ham günlük |
| --- | --- | --- | --- | --- |
| 1 | `dalga44-hda` | Çıkış pini widget türü 4 → 5 | DMA yanıtından çıkış yolu çözülemedi | `hda-mut-kemgu.log`, `hda-mut-codegen.log` |
| 2 | `dalga44-pcm` | Sağ kanala sol örneği yaz | RMS 4459,79 ve tepe 12770 | `pcm-mut-kemgu.log`, `pcm-mut-codegen.log` |
| 3 | `dalga44-masa-ses` | Kalıcı ses kaydı 3 → 2 bayt | FAT ses kaydı yok | `masa-ses-mut-kemgu.log`, `masa-ses-mut-codegen.log` |
| 4 | `dalga44-e1000e` | Rx halkasını 256 bayta indir | QMP Rx/Tx 256/512 | `e1000e-mut-kemgu.log`, `e1000e-mut-codegen.log` |
| 5 | `dalga44-igb` | Gelişmiş Rx tanımlayıcı bitini sil | QMP SRRCTL 0x00000002 | `igb-mut-kemgu.log`, `igb-mut-codegen.log` |
| 6 | `dalga44-ag-bag` | Kablo kaybında TCP kapatmayı kaldır | Bekleyen okuma -110 | `ag-bag-mut-kemgu.log`, `ag-bag-mut-codegen.log` |
| 7 | `dalga44-guc` | PWRBTN_EN bitini kapat | Kapatılıyor pikselleri gelmedi | `guc-mut-kemgu.log`, `guc-mut-codegen.log` |
| 8 | `dalga44-yeniden` | Yeniden başlatma eylemini 0 gönder | İkinci kabuk gelmedi | `yeniden-mut-kemgu.log`, `yeniden-mut-codegen.log` |
| 9 | `dalga44-uyku` | Uyku eylemini 0 gönder | QMP durumu running kaldı | `uyku-mut-kemgu.log`, `uyku-mut-codegen.log` |
| 10 | `dalga44-zaman` | HPET frekans çarpanını yarıya indir | PIT karşılaştırması yaklaşık 500.000 çevrim/ms ölçtü | `zaman-mut-kemgu.log`, `zaman-mut-codegen.log` |
| 11 | `dalga44-donanim` | Evdeki dosyanın adını değiştir | Seri rapor var, hedef yol okunamıyor | `donanim-mut-kemgu.log`, `donanim-mut-codegen.log` |
| 12 | `dalga44-pci` | e1000e adayını bağlama sırasında atla | igb seçildi, e1000e bağlı görünmedi | `pci-mut-kemgu.log`, `pci-mut-codegen.log` |
| 13 | `dalga44-usb` | Ayırmada FAT32 durum bitini kirli bırak | Ana ve yedek BPB temizlenmedi | `usb-mut-kemgu.log`, `usb-mut-codegen.log` |
| 14 | `dalga44-cift-disk` | AHCI kurulum hedefini NVMe ile değiştir | Hedef dışı imajın SHA-256 değeri değişti | `cift-mut-kemgu.log`, `cift-mut-codegen.log` |
| 15 | `dalga44-envanter` | 14. bölümün satırını çıkar | Denetim kronolojik bölüm eksikliğini bildirdi | `envanter15-mut.log` |
| 16 | `dalga44-psci` | SYSTEM_OFF yerine desteklenmeyen işlev kodu | PSCI -1 döndü, QMP running kaldı | `psci-mut-kemgu.log`, `psci-mut-codegen.log` |
| 17 | `dalga44-kilavuz` | Örnek rapor okuma komutunun yolunu değiştir | Komut QEMU kâhininde bulunamadı | `kilavuz17-mut.log` |
| 18 | `dalga44-takim-kaydi` | Aynı başarılı koşumu iki kez ver | Çift kayıt ardışık iki ölçüm olarak kabul edilmedi | `takim18-mut.log` |
| Ek 1 | `dalga44-kayit` | Sol kanalı sağ kanala kopyala | FAT'taki WAV, ALSA stereo giriş dizisiyle eşleşmedi | `kayit-mut-kemgu.log`, `kayit-mut-codegen.log` |
| Ek 2 | `dalga44-ekran` | Ayarlar değişse de çekirdeğe %100 gönder | %75 parlaklıktaki PSF hücresi beklenen RGB değerlerini vermedi | `ekran-mut-kemgu.log`, `ekran-mut-codegen.log` |
| Ek 3 | `dalga44-rtl8139` | RCR yayın alma bitini kapat | QMP, alma filtresinin yanlış ayarlandığını gösterdi | `rtl-mut-kemgu.log`, `rtl-mut-codegen.log` |
| Ek 4 | `dalga44-pil` | Görev çubuğundaki pil dolgusunu yarıya indir | %65 şarj için beklenen yeşil sütunlar eksik kaldı | `pil-mut-kemgu.log`, `pil-mut-codegen.log` |
