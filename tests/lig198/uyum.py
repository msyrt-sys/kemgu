"""Kitaplık ve çekirdek girişlerinde aynı açık vektörleri işle."""
from isler import ekle

CEK = 'kripto/cekirdek/sifre_cekirdek'
SIF = 'kripto/sifre'
MOD = 'kripto/karma kripto/sha384 kripto/sha512 kripto/hkdf_sha256 kripto/egri25519'
B = 'Dizi<sabitsüre<dtam8>>'
W = 'Dizi<sabitsüre<dtam32>>'


def kur():
    for i, (ad, k) in enumerate([
        ('karma.sha256_bayt', '@(x,n)'), ('karma.hmac_sha256', '@(y,32,x,n)'),
        ('sha384.sha384_ozet', '@(x)'), ('sha512.sha512_ozet', '@(x)'),
        ('sha512.hmac_sha512', '@(y,x)'), ('', ''),
        ('hkdf_sha256.hkdf_sha256_cikar', '@(hmac_sha256,y,x)'),
        ('hkdf_sha256.hkdf_sha256_genislet', 'eşleş @(hmac_sha256,y,x,32) { tamam(z) => { ver z; } hata(h) => { ver []; } } ver [];')]):
        if ad:
            ekle('kripto/'+ad,k,f'DON(ozet(b,x,{i}));','w' if i<2 else 'u','uyum')
    ekle('kripto/egri25519.ed25519_imzala','eşleş @(sha512_ozet,y,x) { tamam(z) => { ver z; } hata(h) => { ver []; } } ver [];',
         'D *d=yer(b,64,1);U pk[32],sk[64];if(crypto_sign_seed_keypair(pk,sk,anahtar)||'
         'crypto_sign_detached(BAYT(d),NULL,BAYT(x),n,sk))abort();DON(d);','u','uyum')
    ekle('kripto/egri25519.ed25519_dogrula','@(sha512_ozet,pk,x,im)',
         'DON(!crypto_sign_verify_detached(imza,BAYT(x),n,acik));','b','uyum')
    ekle(CEK+'.sifre_sifir32','@(n/4)','D *d=dizi(b,n/4);memset(d->v,0,n);DON(d);','w','uyum')
    ekle(CEK+'.sifre_baytlara','@(wx,n/4)','D *d=yer(b,n,1);memcpy(d->v,x->v,n);DON(d);','u','uyum')
    for mod in [CEK,SIF]:
        ekle(mod+'.poly1305_etiket','@(key,x)','DON(ozet(b,x,5));','w','uyum')
        ekle(mod+'.chacha20_akis','eğer @(key,iv,1,x,d)!=0 { ver []; } ver d;','DON(sifrele(b,x,0));','u','uyum')
        for soz in [False,True]:
            for ac in [False,True]:
                if ac and soz and mod==CEK:
                    continue
                ad='aead_chacha20_poly1305_'+('' if soz else 'bayt_')
                ad+=('ac' if mod==CEK else 'dogrula') if ac else 'sifrele'
                args='key,iv,[],0,wx,n/4,' if soz else 'key,iv,[],x,'
                hedef='wd' if soz else 'd'
                ifade='@('+args+('tag,'+hedef if ac else hedef+',tag')+')'
                kosul='değil ifşa('+ifade+')' if ac and mod==SIF else ifade+'!=0'
                kod='eğer '+kosul+' { ver []; } '
                if not ac:
                    kod+='i = 0; iken i < 4 { dizi_ekle(wd,tag[i]); i = i + 1; } ' if soz else (
                        'i = 0; iken i < 16 { dizi_ekle(d,(tag[i/4] >> ((i%4)*8)) olarak sabitsüre<dtam8>); i = i + 1; } ')
                if soz:
                    kod+='ver sifre_baytlara(wd,dizi_boyut(wd));'
                else:
                    kod+='ver d;'
                ekle(mod+'.'+ad,kod,'DON(sifrele(b,x,'+('2' if ac else '1')+'));','u','coz' if ac else 'uyum')


kur()

PARAM = f'x:{B}, y:{B}, pk:{B}, im:{B}, key:{W}, iv:{W}, tag:{W}, wx:{W}, wd:{W}, d:{B}, n:tam32'
def cagri(ad, fn):
    # Akışta tüm çıktı yazılır. Sözcük API'si girdideki hedefi de okur.
    tampon = 'n+16' if 'aead_' in ad or 'akis' in ad else '0'
    return """
    D pk={(int*)acik,32,32,1,NULL}, im={(int*)imza,64,64,1,NULL};
    D key={(int*)anahtar,8,8,4,NULL}, iv={(int*)nonce,3,3,4,NULL};
    int mac[4];memcpy(mac,etiket,16);
    D tag={mac,4,4,4,NULL}, wx={x->v,n/4,n/4,4,NULL};
    D *d=yer(b,BOY,1);
    if(d->n){d->n=n;memset(d->v,0,n);}
    D wd={d->v,n/4,n/4+4,4,b};
    DON(FN(b,x,y,&pk,&im,&key,&iv,&tag,&wx,&wd,d,n));
""".replace('FN',fn).replace('BOY',tampon)

AYGIT = 'kripto/drbg_chacha20'
for ad in ['ac','oku']:
    bas='eşleş rastgele_aygit_ac(x,sha256_bayt,chacha20_blok) { tamam(r) => { '
    islem='ver r.anahtar;' if ad=='ac' else ('değişken a=r; eşleş rastgele_aygit_oku(&değişken a,n) '
        '{ tamam(v) => { ver v; } hata(h) => { ver []; } }')
    ekle(AYGIT+'.rastgele_aygit_'+ad,bas+islem+' } hata(h) => { ver []; } } ver [];',
         'DON(aygit(b,x,'+str(int(ad=='ac'))+'));','w' if ad=='ac' else 'u','uyum')
