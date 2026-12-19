# HP EliteDesk 800 G6 üzerinde SOL ile ses sınaması

Bu adımlar cihazı yöneten kişi içindir. Dalga 65 koşumu fiziksel aygıta erişmedi.
Klavye olmadan açılış desteği olan bir görüntü kullanın. Başlangıçta ses düzeyini
düşük tutun. İç diski yazılabilir bağlamayın.

## Hazırlık

Konakta aşağıdaki komutla kısa WAV üretin. Dosyayı sınama USB belleğinin
veri bölümünde `veri/ses.wav` adıyla bulundurun. EFI bölümünü kullanmayın.

```python
import math, pathlib, struct, wave
pathlib.Path("build").mkdir(exist_ok=True)
with wave.open("build/ses.wav", "wb") as w:
    w.setparams((2, 2, 44100, 0, "NONE", ""))
    w.writeframes(b"".join(struct.pack("<hh", round(6000*math.sin(2*math.pi*440*i/44100)),
                                      round(6000*math.sin(2*math.pi*660*i/44100)))
                           for i in range(22050)))
```

## SOL sırası

1. Açılış günlüğünü saklayın. Önceki G6 ölçümünde STATESTS 5, adres 0
   10ec0897, adres 2 8086280b ve analog yol 20 12 2 idi.
   `HDA_ADIM 7 bagli` ve `KABUK_HAZIR` bekleyin. Her komutun ardından
   yeniden hazır satırını bekleyin. Terminal satırı sola dönmüyorsa
   `seri crlf` kullanın. Otomasyon için `seri lf` ile geri dönün.
2. `diskler` ile veri bölümünün yolunu doğrulayın. `donanim rapor` ve
   `ses rapor` çıktılarından HDA_ADRES, HDA_CODEC, HDA_CIKIS ve HDA_PIN
   satırlarını kaydedin. EAPD desteği harici amfinin fiziksel durumunu
   kanıtlamaz. Takılı kulaklığa göre pin numarası değişebilir.
3. `ses seviye 15` ve `ses ton 1000 500` çalıştırın. Sonra `ses rapor`.
   Başlangıç ve bitiş için şu biçimleri arayın. LPIB bir örnektir.

```text
HDA_AKIS basladi Hz 48000
HDA_AKIS MSI LPIB 16384 IOC 14
CAL PCM cerceve 24000
```

4. `ses cal /diskler/usb0p2/veri/ses.wav` çalıştırın. Gerekirse bağ adını
   düzeltin. Beklenen 44100 Hz, 22050 çerçeve ve 13 IOC. Yeniden
   `ses rapor` ile son sayaçları kaydedin. İki kanalı ayrı dinleyebiliyorsanız
   solda 440 Hz, sağda 660 Hz olmalı.
5. `ses ton 440 5000` başladıktan sonra hazır satırını beklemeden
   `ses dur` gönderin. `HDA_AKIS durduruldu` beklenir. Boştayken yinelendiğinde
   `HDA_AKIS zaten durdu` gelir. `ses seviye 101` reddedilmelidir.

## Sonucu yorumlama

LPIB bayt cinsinden 32768 baytlık halka içinde döner. Başlangıçta sıfırdır.
İlerleme ve IOC birlikte DMA aktarımını gösterir. Her 2048 çerçeve için
bir tamamlama, son kısmi dönem ve iki sessiz dönem sayılır. Bir tam tur
sonunda LPIB sıfıra gelebilir. MSI yoksa satırda `yoklama` görünür ve IOC
sayısı yazılımla onaylanan BCIS olaylarıdır. Dinleme olmadan hoparlörden
ses çıktığı sonucu çıkarılamaz.

`HDA_AKIS codec zaman asimi`, `HDA_AKIS BDL 64 bit DMA gerekli`,
`HDA_AKIS LPIB sabit` veya `HDA_AKIS underrun` görürseniz son tam
raporu ve hatanın öncesini saklayın. Kabuğun komut kabul ettiğini
`echo kontrol` ile sınayın. Kayıt yoksa başarı varsaymayın.

## FIFO ile tek komut

SOL oturumunu yöneten süreç FIFO okuyor ve ham satırları günlüğe ekliyorsa
aşağıdaki komut tek satır gönderir. İki yol da açıkça verilir. Araç bir
bağlantı açmaz. Komutu hazır istemde başlatın.

```sh
python3 tools/g6/sol_komut.py "$HOME/.sol_fifo" "$GUNLUK" 'ses ton 1000 500' 'CAL PCM cerceve 24000' --sure 10
```

Yalnız gönderimden itibaren eklenen tam bir satır eşleşir. Günlüğün
değiştirilmesi veya kesilmesi desteklenmez. Süre aşımında çıkış kodu 1'dir.
