# Dalga 62 bulguları

## C62-001 · Yerel bak ile kaynak.bak

Aşağıdaki dosyayı build/d62/tekrar.kem olarak kaydedip
`bash otomasyon/chatgpt/dogrula.sh build/d62/tekrar.kem` çalıştırdım.
C denetledi, bağladı ve 0 döndürdü. Self denetimi geçti, clang bağlama
adımında Plan dönüşü yerine i32 gördü. Test yardımcısına ornek_plan
adını verince iki derleyici geçti. Derleyiciye dokunulmadı.

```kemgu
kullan test::kullanici::tarayici::kaynak::{ baytlar };
kullan test::kullanici::tarayici::okuma::{ Okuma, oku };
kullan test::kullanici::tarayici::yerlesim::{ Plan };
işlev bak(s: metin) -> Plan {
    değişken a: Dizi<Okuma> = oku(baytlar(s),"https://a/",320);
    ver a[0].plan;
}
işlev main() -> tam32 {
    değişken p: Plan = bak("a");
    ver p.boy-16;
}
```
