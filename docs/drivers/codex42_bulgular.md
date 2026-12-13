# Dalga 42 bulguları

## C42-001 — Sonuç içindeki eksi sabitinin genişliği

```kemgu
işlev durum() -> sonuç<tam64,metin> {
    ver tamam(-1);
}
işlev main() -> tam32 {
    eşleş durum() { hata(e)=>{ ver 1; } tamam(v)=>{ eğer v == -1 { ver 0; } } }
    ver 2;
}
```

- `build/kemgu --check build/dalga42/c42-001.kem` çıkış 1, satır 2 için `T020` ve dönüş tipi uyuşmazlığı.
- `build/codegen --check build/dalga42/c42-001.kem` çıkış 0, `OK`.
- Açılış kodu `tam64` olarak tanımlanmış bir yerel değeri `tamam` içine alır. Ham çıktılar `build/dalga42/c42-001-c.log` ve `build/dalga42/c42-001-self.log` altında.

## C42-002 — Uzun süreli pencere oturumunda bellek büyümesi

İlk 30 dakikalık denemenin C koşumunda masaüstünün canlı yığını 1.585.920 bayttan 1.782.672 bayta ulaştı. Çerçeve sayısı sabit kaldı. Bir sonraki tanıda konuk kullanıcı ve çekirdek bölgelerinin kullanılan baytları da ölçüldü.

- Terminal satır düzenleyicisinin geçici dizileri, gizli bölge argümanı eski bölgeyi gösterdiği için kalıcı bölgede birikiyordu. Satır durumu yeni bölgeye kopyalandı ve eski bölge bırakıldı. Pano sabit UTF-8 tamponlarını kullanıyor.
- Çocuk süreç çıktığında işlenen iki ANSI sıfırlama dizisi kalıcı bölgeye toplam 96 bayt ekliyordu. Kâhin bunu 115. girdi olayında ölçtü. VT artık durumunu doğrudan sıfırlıyor ve UTF-8 kod noktasını sabit boyutlu durumda biriktiriyor.
- Çekirdeğin klavye kuyruğu boşaldığında yeni bir dizi açılıyordu. Ayrı konuk ölçümünde çekirdeğin canlı yığını 2.827.104 bayttan 2.892.688 bayta çıktı. QMP bellek örnekleri tahsisin çağrı yerini `ksv_tus_kuyruk` olarak doğruladı. 256 olaylık kuyruk mevcut yuvaları yeniden kullanıyor.

Tanılar `build/dalga42/iz15/`, ilk ham ölçümler `saglamlik-kemgu.VADIco.csv` ve `saglamlik-kemgu-cekirdek.csv` dosyalarında. Pano tahsisini geri getiren mutasyon iki derleyicide kalıcı bölge büyümesini yeniden üretti.

## C42-003 — Yapı alanına dizi atamasında eleman genişliği

```kemgu
yapı Olay { kod: tam32; unicode: tam32; bas: tam32; mod: tam32; }
yapı Durum { olay: Dizi<Olay>; }
işlev ata(d: &değişken Durum) {
    d.olay=dizi_olustur(256);
}
işlev main() -> tam32 {
    değişken d: Durum=Durum { olay:[] };
    ata(&değişken d);
    dizi_ekle(d.olay,Olay{kod:7,unicode:98,bas:0,mod:0});
    değişken o: Olay=dizi_al(d.olay,0);
    ver o.bas;
}
```

- C derleyicisi `--llvm --tahliye --mimari x86_64-none` ile `kdl_dizi_olustur` çağrısına eleman genişliği olarak 8 verdi.
- Öz derleyici aynı komutla `Olay` yapısının 16 baytlık genişliğini hesaplayan GEP üretti. İki derleyici de çıkış 0 verdi.
- QEMU'daki şifreli kurulum kâhini C kaynaklı tampondan alınan test girdisinde konak HMAC doğrulamasını geçemedi. Kabuk, tamponu açıkça `Dizi<TusHamOlay>` olarak tanımlanan bir yerel değişkende oluşturuyor. Bu düzeltmeyle şifreli kurulum C ve öz derleyicide geçti.

Yeniden üretim ve IR çıktıları `build/dalga42/c42-003*` altında. Şifreli kurulumun düzeltilmiş koşumu `build/dalga42/bolum15-sifreli-duzelt.log` dosyasında.
