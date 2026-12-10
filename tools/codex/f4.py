"""Yerel Python Unicode verisinden kod noktası dönüşümleri; Türkçe I kuralları açık."""
from pathlib import Path
import unicodedata
from yardim import yaz,testler
assert unicodedata.unidata_version == "15.0.0", "Bu fikstür Python Unicode 15.0.0 verisiyle yeniden üretilir"
def up(s):return ''.join('İ' if c=='i' else c.upper() for c in s)
def down(s):return ''.join('ı' if c=='I' else 'i' if c=='İ' else c.lower() for c in s)
upper=[];lower=[]
for cp in range(0x110000):
 if 0xd800<=cp<=0xdfff:continue
 c=chr(cp);u=up(c);l=down(c)
 if u!=c:upper.append((cp,u))
 if l!=c:lower.append((cp,l))
s=f'// Üretim: python3 tools/codex/f4.py; Python Unicode {unicodedata.unidata_version}, Türkçe i/I istisnaları.\n'
out_width=max(len(out.encode('utf-8')) for _,out in upper+lower)
assert out_width <= 9
s+=f'''genel yapı HarfEsleme {{ genel kod: tam32; genel metin: metin; }}

// Kayıt: yedi ondalık hane, bir uzunluk hanesi ve {out_width} baytlık UTF-8 alanı.
işlev kayit_kodu(veri: metin, yer: tam32) -> tam32 {{
    değişken kod: tam32 = 0;
    // Her iki çağıran da değişmez tablonun tam {8+out_width} baytlık kaydını seçer.
    // Bayt başına metin uzunluğunu yeniden taramadan yedi haneyi oku.
    güvensiz {{
        değişken taban: *tam64=(&veri) olarak *tam64;
        değişken i: tam32=0;
        iken i<7 {{
            değişken b: *dtam8=(*taban+((yer+i) olarak tam64)) olarak *dtam8;
            kod=kod*10+((*b) olarak tam32)-48;
            i=i+1;
        }}
    }}
    ver kod;
}}

işlev kayit_metni(veri: metin, yer: tam32) -> metin {{
    değişken boy: tam32 = (metin_bayt(veri, yer + 7) olarak tam32) - 48;
    ver metin_kes(veri, yer + 8, boy);
}}

işlev tum_eslemeler(veri: metin) -> Dizi<HarfEsleme> {{
    değişken dizi: Dizi<HarfEsleme> = [];
    değişken yer: tam32 = 0;
    değişken n: tam32=metin_uzunluk(veri);
    iken yer+{8+out_width}<=n {{
        dizi_ekle(dizi, HarfEsleme {{ kod: kayit_kodu(veri, yer), metin: kayit_metni(veri, yer) }});
        yer = yer + {8+out_width};
    }}
    ver dizi;
}}

işlev kayit_bul(veri: metin, kod: tam32) -> metin {{
    değişken sol: tam32 = 0;
    değişken sag: tam32 = (metin_uzunluk(veri) olarak tam32) / {8+out_width};
    iken sol < sag {{
        değişken orta: tam32 = sol + (sag - sol) / 2;
        değişken yer: tam32 = orta * {8+out_width};
        değişken aday: tam32 = kayit_kodu(veri, yer);
        eğer aday == kod {{ ver kayit_metni(veri, yer); }}
        eğer aday < kod {{ sol = orta + 1; }} değilse {{ sag = orta; }}
    }}
    ver kod_metin(kod);
}}
'''
for name,rows in [('ust',upper),('alt',lower)]:
 records=[]
 for cp,out in rows:
  assert '"' not in out and '\\' not in out and '\n' not in out
  size=len(out.encode('utf-8'))
  records.append(f'{cp:07d}{size}{out}'+(' '*(out_width-size)))
 s+=f'''
işlev {name}_veri() -> metin {{
    ver "{''.join(records)}";
}}

genel işlev {name}_eslemeler() -> Dizi<HarfEsleme> {{ ver tum_eslemeler({name}_veri()); }}
genel işlev {name}_esleme(kod: tam32) -> metin {{ ver kayit_bul({name}_veri(), kod); }}
'''
yaz('drivers/ortak/harf_veri.kem',s)
header=f'''// Kahin: python3 tools/codex/f4.py; Python Unicode {unicodedata.unidata_version}, Türkçe özel çiftleri.
kullan drivers::ortak::harf_veri::{{ HarfEsleme }};
kullan drivers::ortak::harf::{{ buyuk_harf, kucuk_harf }};
kullan drivers::fs::yol_harf::{{ yol_esit }};
'''
c={}
for i,text in enumerate(['iİıI','çğıöşü ÇĞIÖŞÜ','istanbul IĞDIR İZMİR','abcXYZ','Straße ﬃ','Σσς','ЯБВ абв','𐐨𐐀','😀 123!?','']):
 c['donus_'+str(i)]=f'    ver metin_esit(buyuk_harf("{text}"), "{up(text)}") ve metin_esit(kucuk_harf("{text}"), "{down(text)}");'
# Her eşlemeyi tek büyük metinde kontrol et; geçerli Unicode değişmezleri de araya eklenir.
for name,rows,fn,convert in [('tum_ust',upper,'buyuk_harf',up),('tum_alt',lower,'kucuk_harf',down)]:
 raw='|'.join(chr(cp) for cp,_ in rows);expected=convert(raw)
 c[name]=f'    ver metin_esit({fn}("{raw}"), "{expected}");'
c['bozuk_utf8']='''    değişken s: metin = metin_kes("ğ", 0, 1); ver metin_esit(buyuk_harf(s), "�") ve metin_esit(kucuk_harf(s), "�");'''
for i,(a,b,mode,expected) in enumerate([('/İZMİR/./a','//izmir/a',True,True),('/IĞDIR','/ığdır',True,True),('/I','/i',True,False),('/İ','/ı',True,False),('/Ğ','/ğ',False,False),('/x/../a','/a',False,True),('/ß','/ss',True,False),('/é','/é',True,False)]):
 c['yol_'+str(i)]=f'    eşleş yol_esit("{a}", "{b}", {"doğru" if mode else "yanlış"}) {{ hata(e) => {{ ver yanlış; }} tamam(v) => {{ ver v == {"doğru" if expected else "yanlış"}; }} }}'
c['yol_red']='''    eşleş yol_esit("goreli", "/goreli", doğru) { tamam(v) => { ver yanlış; } hata(e) => { ver metin_esit(e, "goreli"); } }'''
testler('tests/drivers/ortak/harf_test.kem',header,c)
print('Unicode',unicodedata.unidata_version,len(upper),'üst,',len(lower),'alt eşleme;',len(c),'test')
