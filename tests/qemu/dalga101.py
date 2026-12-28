"""H3/H5 deneyleri. Her değişiklik yalnız geçici birleşik çekirdekte yapılır."""
from pathlib import Path
import re

import gorev_bellek_kahin as gb
from dalga101_fp import kos as fp, tek
from dalga101_gecikme import gecikme


def deney(ad, dosya, duzenle, *, sure=90, tik=60000):
    with gb.calisma_dizini(prefix='d101-') as td:
        w = Path(td)
        ortak = (gb.KOK/'tests/qemu/gorev_bellek_konuk.kem').read_text(encoding='utf-8')
        ek = Path(__file__).with_name('dalga101_'+dosya+'.kem').read_text(encoding='utf-8')
        konuk = w/'deney.kem'
        konuk.write_text(ortak.split('// --- METIN ---')[0]+ek, encoding='utf-8')
        imaj = gb.derle(w, ad, konuk=konuk, duzenle=duzenle)
        metin, tani, sn = gb.calistir(w, ad, imaj, sure=sure, tik_ust=tik)
        print(ad, dosya, round(sn, 2), metin.strip(), tani, flush=True)
        return metin, tani


def yigin(ad, sabotaj=False):
    def boya(s):
        if sabotaj:
            s = tek(s, 'kg_oku64(alt) != alt', 'kg_oku64(alt) == 1')
        s = tek(s, '    kg_yaz64(kayit, fn_kapanis', '''
    değişken j: tam64=8;
    iken j<KG_DIL_YIGIN { kg_yaz64(yb+j,yb); j=j+8; }
    kg_yaz64(kayit, fn_kapanis''')
        return tek(s, '    free(kg_oku64(kayit + 48)', '''
    değişken yb: tam64=kg_oku64(kayit+48);
    değişken j: tam64=8;
    iken j<KG_DIL_YIGIN ve kg_oku64(yb+j)==yb { j=j+8; }
    d101_dip=KG_DIL_YIGIN-j;
    free(kg_oku64(kayit + 48)''')
    metin, tani = deney(ad, 'yigin', boya)
    derinlik = re.findall(r'^YIGIN (\d+)$', metin, re.M)
    if len(derinlik) != (3 if sabotaj else 2) or not all(640 < int(x) < 65536 for x in derinlik):
        raise AssertionError('Yığın boyama ölçümü geçersiz')
    if sabotaj:
        assert not tani and metin.endswith('GB SON\n')
    else:
        assert 'çekirdek durdu' in tani and 'PANIK: gorev yigini tasti' in metin


def kanal(ad, u, t, *, yerlesik=False, sabotaj=False, maske_olc=False):
    def ayarla(s):
        if yerlesik:
            bas = s.index('işlev d101_gonder(')
            son = s.index('işlev d101_aktar(')
            s = s[:bas]+Path(__file__).with_name('dalga101_yerlesik.kem').read_text(encoding='utf-8')+s[son:]
            s = tek(s, """değişken k: tam64=0;
    güvensiz { k=kg_kanal_ac(257); eğer k==0 { ver 0; } }""",
                    'değişken k: kanal<tam64> = kanal_oluştur(257);')
            s = tek(s, 'güvensiz { kg_kanal_kapat(k); free(k olarak *tam8); }', '')
            if sabotaj == 'maske':   # [D-1065] çekirdek sarmalı atlanır
                for eski in ('kem_kanal_yaz', 'kem_kanal_oku'):
                    s = tek(s, f'iken {eski}(k olarak', f'iken {eski.replace("kanal_", "kanal_dene_")}(k olarak')
        # İki alıcıda da tek FIFO sırasını denetle. Başarıyla alınan değeri
        # kesme maskesi geri verilmeden önce gözle. Yalnız deney imajında.
        if not yerlesik and sabotaj in (False, 'sira'):
            okuma = 'kg_yaz64(hedef, kdl_kanal_al((k + 8) olarak *tam8));'
            s = tek(s, okuma, okuma+"""
        eğer kg_oku64(k + 24) > 2 {
            değişken v: tam64=kg_oku64(hedef);
            eğer v<D101_N/D101_U {
                eğer v!=d101_beklenen { kem_panik("PANIK: kanal sirasi"); }
                d101_beklenen=d101_beklenen+1;
            } değilse {
                eğer v!=d101_ikinci+D101_N/D101_U { kem_panik("PANIK: kanal sirasi"); }
                d101_ikinci=d101_ikinci+1;
            }
        }""")
            s = ('küresel değişken d101_beklenen: tam64=0;\n'
                 'küresel değişken d101_ikinci: tam64=0;\n'+s)
        if sabotaj == 'sira':
            s = tek(s, 'kdl_kanal_gonder((k + 8) olarak *tam8, v);',
                    """eğer kg_oku64(k + 24) > 2 { v = v + 1 - 2*(v%2); }
        kdl_kanal_gonder((k + 8) olarak *tam8, v);""")
        elif sabotaj == 'maske' and not yerlesik:
            for imza in ('kg_kanal_yaz(', 'kg_kanal_oku('):
                i = s.index('çıplak işlev '+imza)
                j = s.index('\n}', i)
                parca = tek(s[i:j], 'kg_kesme_sakla()', '0')
                s = s[:i] + tek(parca, 'kg_kesme_geri(f);', '') + s[j:]
        elif sabotaj and sabotaj != 'maske':
            # Kapasite bir testindeki işaret değişmez. Yalnız çok uçlu akış bozulur.
            s = tek(s, 'kdl_kanal_gonder((k + 8) olarak *tam8, v);',
                    '''eğer kg_oku64(k + 24) > 2 { v = v - v % 2; }
        kdl_kanal_gonder((k + 8) olarak *tam8, v);''')
        if maske_olc or sabotaj == 'maske':
            # Zamanlayıcı tam araya girmese de korumasız yazıyı yakala.
            # x86 RFLAGS.IF=1 veya ARM DAIF.I=0 iken kesme açıktır.
            acik = '(bayrak&512)!=0' if ad == 'x86' else '(bayrak&128)==0'
            nokta = ('*hucre = deger;' if yerlesik else
                     'kdl_kanal_gonder((k + 8) olarak *tam8, v);')
            kosul = '*pn>2' if yerlesik else 'kg_oku64(k + 24)>2'
            s = tek(s, nokta, f"""eğer {kosul} {{
            değişken bayrak: tam64=kg_kesme_sakla();
            kg_kesme_geri(bayrak);
            eğer {acik} {{ kem_panik("PANIK: kanal yazarken kesme acik"); }}
        }}
        {nokta}""")
        return f'sabit D101_U: tam64={u};\nsabit D101_T: tam64={t};\n'+s
    metin, tani = deney(ad, 'kanal', ayarla, tik=12000)
    if sabotaj == 'sira':
        assert 'PANIK: kanal sirasi' in metin and 'çekirdek durdu' in tani
        return
    if sabotaj == 'maske':
        assert metin.startswith(f'URETEN {u} ALAN {t}\n')
        assert (tani.startswith('12000 kesmede bitmedi') or re.search(r'kayip=[1-9]', metin)
                or ('PANIK: kanal yazarken kesme acik' in metin and 'çekirdek durdu' in tani)), (metin, tani)
        return
    if sabotaj:
        assert not tani and 'kayip=50000 cift=50000' in metin
        return
    if tani or metin != f'URETEN {u} ALAN {t}\nISLEM 200000 kayip=0 cift=0 sira=0\nGB SON\n':
        raise AssertionError(f'{ad} kanal {u}/{t}')


def kapasite():
    """15 gerçek görev kimliğini elde tut. Biten görev de birleşene dek yer tutar."""
    n = 15

    def ac(i):
        if i == n+1:
            return '''
            eğer d101_tur()!=1 { gb_yaz("DOLU HATA"); }
            eğer görev_birleştir(g15)!=-7 { gb_yaz("SONUC HATA"); }
            eğer d101_tur()!=-7 { gb_yaz("YENIDEN HATA"); }
            '''
        birlestir = f'eğer görev_birleştir(g{i})!=-7 {{ gb_yaz("SONUC HATA"); }}' if i < n else ''
        return f'''
        eşleş görev_başlat(|| d101_bos()) {{
            tamam(g{i}) => {{
                {ac(i+1)}
                {birlestir}
            }}
            hata(e{i}) => {{ gb_yaz("ERKEN HATA"); }}
        }}
        '''
    return ac(1)


def omur(ad, n=100000, sabotaj=False):
    def ayarla(s):
        s = tek(s, '    değişken once: tam64=0;\n    değişken sonra: tam64=0;',
                kapasite()+'\n    değişken once: tam64=0;\n    değişken sonra: tam64=0;')
        # Sayısal sonuç döndüren bu görevde bölge, ilk blok, yığın ve kayıt
        # aynı birleştirmede serbest listeye dönmelidir. Adresleri önce al.
        s = tek(s, '    değişken r: tam64 = kg_oku64(kayit + 32);', """
    değişken r: tam64 = kg_oku64(kayit + 32);
    değişken bol: tam64=kg_oku64(kayit+16);
    değişken ilk: tam64=kg_oku64(bol);
    değişken yb: tam64=kg_oku64(kayit+48);""")
        s = tek(s, '    free(g);\n    ver r;', """
    free(g);
    eğer gb_serbest_mi(bol-16)+gb_serbest_mi(ilk-16)+gb_serbest_mi(yb-16)+gb_serbest_mi(kayit-16)!=4 {
        kem_panik("PANIK: gorev kaynaklari");
    }
    ver r;""")
        if sabotaj:
            s = tek(s, 'iken id < kem_psayi ve kg_psp_oku(id) != 0', 'iken id < kem_psayi')
        return f'sabit D101_TUR: tam64={n};\n'+s
    metin, tani = deney(ad, 'omur', ayarla, tik=3*n+500)
    if sabotaj:
        assert metin.startswith('YENIDEN HATAOMUR ') and not tani
        return
    m = re.fullmatch(r'OMUR (\d+) once=(\d+) sonra=(\d+) canli=0 yuva=1 tik=(\d+)\nGB SON\n',metin)
    assert not tani and m and int(m[1]) == n and m[2] == m[3] and int(m[4]) >= n


def kisa(ad):
    fp(ad)
    gecikme(ad)
    yigin(ad)
    for u in (1, 2):
        for t in (1, 2):
            kanal(ad, u, t, yerlesik=True)   # [D-1065] dilin kendi kanalı
            kanal(ad, u, t)
    omur(ad)


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mimari', choices=['arm','x86'])
    p.add_argument('--yerlesik', nargs=2, type=int, choices=(1,2))
    a = p.parse_args()
    if a.yerlesik:
        kanal(a.mimari, *a.yerlesik, yerlesik=True)
    else:
        kisa(a.mimari)
