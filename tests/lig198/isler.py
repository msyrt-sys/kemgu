"""Her satırda iki çağrı aynı girdiyi alır. Dar C kâhinlerinin dili girdi sütunundadır."""
IS = {}


def ekle(ad, kem, c, tur='i', girdi='karma'):
    for isim in ad.split():
        fn = isim.split('.')[-1]
        if isim in IS:
            raise ValueError(isim)
        ifade = kem.replace('@', fn)
        if tur == 'o':
            ifade = ('eşleş ' + ifade + ' { değer(z) => { ver z olarak tam64; } '
                     'hiç => { ver -9223372036854775807 - 1; } } ver 0;')
        elif tur == 'b':
            ifade = 'eğer ' + ifade + ' { ver 1; } ver 0;'
        elif 'ver ' not in ifade:
            ifade = 'ver ' + ifade + (' olarak tam64' if tur in ('i',) else '') + ';'
        IS[isim] = (ifade, c, tur, girdi)


def metin():
    def m(ad, kem, c, tur='s', girdi='harf'):
        ekle('metin.' + ad, kem, c, tur, girdi)
    for ad, k, c in [('esit_mi','s,t','!strcmp(s,t)'),('farkli_mi','s,t','strcmp(s,t)!=0'),
                     ('bos_mu','s','!*s'), ('dolu_mu','s','!!*s'),
                     ('baslar_ile','s,t','kdl_metin_baslar(s,t)'),
                     ('biter_ile','s,t','kdl_metin_biter(s,t)'),
                     ('icerir','s,"Z"','strstr(s,"Z")!=NULL')]:
        m(ad,'@('+k+')','DON('+c+');','b')
    m('sarmala','eşleş sarmala(s) { değer(z) => { ver z; } hiç => { ver "-"; } } ver "";','DON(*s?s:"-");')
    m('uzunluk','@(s)','DON(strlen(s));','i')
    m('birlestir','@(s,t)','DON(bir(b,s,t,""));')
    m('birlestir_uc','@(s,t,s)','DON(bir(b,s,t,s));')
    m('kes','@(s,1,n)','DON(kes(b,s+1,n));')
    for ad,fn in [('kucukharf','kucuk'),('buyukharf','buyuk'),('kirp','kirp')]:
        m(ad,'@(s)',f'DON(kdl_metin_{fn}_r(b,s));')
    m('yer_degistir','@(s,"a","x")','DON(kdl_metin_yer_degistir_r(b,s,"a","x"));')
    m('tekrarla','@(s,3)','DON(bir(b,s,s,s));')
    m('karakter_sayisi','@(s)','DON(karakter(s));','i')
    m('yansit','@(s)','int l=strlen(s);char *z=kdl_bolge_ayir(b,l+1);int j=0;'
      'while(l){int k=l-1;while(k&&(s[k]&192)==128)--k;while(k<l)z[j++]=s[k++];l=strlen(s)-j;}z[j]=0;DON(z);'.replace(
          'while(l){','int boy=l;while(l){').replace('l=strlen(s)-j','l=boy-j'))
    for ad,ayrac in [('bol','44 olarak karakter'),('bol_metin','","')]:
        m(ad,'@(s,'+ayrac+')','int k=1;for(S p=s;*p;p++)k+=*p==44;D *d=yer(b,k,sizeof(S));'
          'S *v=(S*)d->v;int j=0;S p;while((p=strchr(s,44))){v[j++]=kes(b,s,p-s);s=p+1;}'
          'v[j]=kes(b,s,strlen(s));DON(d);','l','ayrac')
    m('birlestir_liste','@(x,",")','S *v=(S*)x->v;DON(bir(b,v[0],",",v[1]));','s','liste')
    m('indeks','@(s,"Z")',"S p=strchr(s,'Z');DON(p?p-s:YOK);",'o','ara')
    m('son_indeks','@(s,"Z")',"S p=strrchr(s,'Z');DON(p?p-s:YOK);",'o')
    m('say','@(s,"a")',"DON(adet(s,strlen(s),'a'));",'i')
    m('on_ek_kaldir','@(s,"a")','DON(*s==97?kes(b,s+1,strlen(s)-1):s);')
    m('son_ek_kaldir','@(s,"1")','int k=strlen(s);DON(k&&s[k-1]==49?kes(b,s,k-1):s);','s','ara')
    for ad,yon in [('doldur_sol','"XX",s'),('doldur_sag','s,"XX"')]:
        m(ad,'@(s,n*4+2,"X")','if(karakter(s)!=4*n)abort();DON(bir(b,'+yon+',""));')
    m('basharf_buyut','@(s)','S p=kdl_metin_buyuk_r(b,kes(b,s,1));DON(bir(b,p,s+1,""));')
    m('bul_tum','@(s,"Z")',"D *d=dizi(b,1);int j=0;S p=s;while((p=strchr(p,'Z'))){"
      "if(j==d->kap)abort();d->v[j++]=p++-s;}d->n=j;DON(d);",'d','ara')
    m('degistir_ilk','@(s,"Z","X")',"S p=strchr(s,'Z');if(!p)DON(s);char *z=kes(b,s,strlen(s));z[p-s]='X';DON(z);",'s','ara')
    m('kes_arasi','eşleş @(s,"a","Z") { değer(z) => { ver z; } hiç => { ver "-"; } } ver "";',
      "S p=strchr(s,'a'),q=p?strchr(p+1,'Z'):NULL;DON(q?kes(b,p+1,q-p-1):\"-\");",'s','ara')
    m('sadece_rakam_mi','@(s)',"if(!*s)DON(0);for(;*s;s++)if((unsigned)(*s-'0')>9)DON(0);DON(1);",'b','rakam')
    m('sadece_harf_mi','@(s)',"if(!*s)DON(0);for(;*s;s++)if((unsigned)((*s|32)-'a')>25)DON(0);DON(1);",'b')
    for ad,yon in [('kirp_sol','s[i]'),('kirp_sag','s[k-i-1]')]:
        m(ad,'@(s)',f'int k=strlen(s),i=0;while(i<k&&strchr(" \\r\\n\\t",{yon}))i++;'
          +('DON(kes(b,s+i,k-i));' if ad=='kirp_sol' else 'DON(kes(b,s,k-i));'),'s','bosluk')
    m('sozluk_karsilastir','@(s,t)','int k=strcmp(s,t);DON((k>0)-(k<0));','i')
    m('kod_noktalari','@(s)','int l=strlen(s);D *d=dizi(b,l);int h=0;for(int i=0;i<l;i++){'
      'h|=s[i];d->v[i]=(unsigned char)s[i];}if(h&128)abort();DON(d);','d')
    ekle('regex.bayt_say','@(x,97)',"DON(adet((S)x->v,x->n,'a'));",'i','bayt')
    ekle('json.yaz','@(JsonDeger::Metin(s))','DON(duz(b,s,0));','s','harf')
    ekle('json.json_ayristir','eşleş @(s) { tamam(j) => { eşleş json_metin_al(j) { değer(z) => { ver z; } hiç => { ver "-"; } } } hata(h) => { ver h; } } ver "";',
         'DON(duz(b,s,1));','s','json')
    for ad,k,c,tur in [
        ('ara','eşleş ara(&değişken r,s) { değer(z) => { ver (z.baslangic olarak tam64)*4294967296 + (z.uzunluk olarak tam64); } hiç => { ver -1; } }',
         'DON(p?(p-s)*4294967296LL+3:-1);','i'),
        ('eslesir','eğer eslesir(&değişken r,s) { ver 1; } ver 0;','DON(!!p);','i'),
        ('tam_eslesir','eğer tam_eslesir(&değişken r,s) { ver 1; } ver 0;','DON(p==s && !s[3]);','i'),
        ('degistir','ver degistir(&değişken r,s,"---");','char *z=kes(b,s,strlen(s));while(p){memcpy(z+(p-s),"---",3);p=ara(p+3);}DON(z);','s'),
        ('tum_bul','değişken d: Dizi<tam32> = []; için e: tum_bul(&değişken r,s) { dizi_ekle(d,e.baslangic); dizi_ekle(d,e.uzunluk); } ver d;',
         'D *d=dizi(b,2);d->n=0;while(p){if(d->n+2>d->kap)abort();d->v[d->n++]=p-s;d->v[d->n++]=3;p=ara(p+3);}DON(d);','d'),
        ('ara_gruplar','eşleş ara_gruplar(&değişken r,s) { değer(z) => { ver z; } hiç => { ver []; } }',
         'D *d=dizi(b,p?2:0);if(p){d->v[0]=p-s;d->v[1]=p-s+3;}DON(d);','d')]:
        desen='(Z[0-9]{2})' if ad=='ara_gruplar' else 'Z[0-9]{2}'
        son={'i':'-2','s':'"-"','d':'[]'}[tur]
        ekle('regex.'+ad,'eşleş derle("'+desen+'") { tamam(q) => { değişken r=q; '+k+' } hata(h) => { ver '+son+'; } } ver '+son+';',
             'S p=ara(s);'+c,tur,'ara')
    ekle('regex.grup_metin','eşleş @(s,x,1) { değer(z) => { ver z; } hiç => { ver "-"; } } ver "";',
         'if(x->n<2||x->v[0]<0||x->v[1]<x->v[0])DON("-");DON(kes(b,s+x->v[0],x->v[1]-x->v[0]));','s','grup')


metin()


def diziler():
    for ad,son in [('dizi.icerir eslem.eslem_var_mi','1'),('dizi.bul','x->v[i]'),
                   ('dizi.indeks_bul arama.dogrusal_ara eslem.eslem_indeks','i'),
                   ('eslem.eslem_bul eslem.eslem_bul_ya_da','y->v[i]')]:
        tur='b' if son=='1' else 'o'
        if son=='y->v[i]':
            for isim in ad.split():
                ya=isim.endswith('ya_da')
                ekle(isim,'@(x,y,99'+(',0)' if ya else ')'),
                     'for(int i=0;i<n;i++)if(x->v[i]==99)DON(y->v[i]);DON('+('0' if ya else 'YOK')+');',
                     'i' if ya else tur,'son')
        else:
            ekle(ad,'@(x,99)','for(int i=0;i<n;i++)if(x->v[i]==99)DON('+son+');DON('+('0' if tur=='b' else 'YOK')+');',tur,'son')
    ekle('eslem.eslem_koy','@(x,y,99,77)','for(int i=0;i<n;i++)if(x->v[i]==99){y->v[i]=77;DON(0);}'
         'x->v[x->n++]=99;y->v[y->n++]=77;DON(1);','b','son')
    for ad,v in [('anahtar','x'),('deger','y')]:
        ekle('eslem.eslem_sil_'+ad,'@(x,'+('y,' if v=='y' else '')+'99)',
             'D *d=dizi(b,n);int j=0;for(int i=0;i<n;i++)if(x->v[i]!=99)d->v[j++]='+v+'->v[i];d->n=j;DON(d);','d','son')
    ekle('arama.ilk_uygun','@(x,|a: tam32| a == 99)','for(int i=0;i<n;i++)if(x->v[i]==99)DON(i);DON(YOK);','o')
    ekle('arama.son_uygun','@(x,|a: tam32| a == 99)','for(int i=n-1;i>=0;i--)if(x->v[i]==99)DON(i);DON(YOK);','o')
    for ad,op in [('arama.alt_sinir sirali.sirali_konum','<'),('arama.ust_sinir','<='),('arama.ikili_ara','<')]:
        ara=ad.endswith('ikili_ara')
        ekle(ad,'@(x,n/3)',f'int i=0,j=n;while(i<j){{int k=(i+j)/2;if(x->v[k]{op}n/3)i=k+1;else j=k;}}'
             + ('DON(i<n&&x->v[i]==n/3?i:YOK);' if ara else 'DON(i);'),'o' if ara else 'i','artan')
    ekle('sirali.sirali_dogrula temel/karsilastir.sirali_mi','@(x)','for(int i=1;i<n;i++)if(x->v[i-1]>x->v[i])DON(0);DON(1);','b','artan')
    ekle('temel/karsilastir.ters_sirali_mi','@(x)','for(int i=1;i<n;i++)if(x->v[i-1]<x->v[i])DON(0);DON(1);','b','azalan')
    ekle('sirali.sirali_ekle','@(x,7)','D *d=dizi(b,n+1);int i=0;while(i<n&&x->v[i]<7){d->v[i]=x->v[i];i++;}'
         'd->v[i]=7;memcpy(d->v+i+1,x->v+i,4*(n-i));DON(d);','d','artan')
    ekle('sirali.birlestir_sirali','@(x,y)','D *d=dizi(b,2*n);int i=0,j=0;while(i+j<2*n){d->v[i+j]=(j==n||'
         '(i<n&&x->v[i]<=y->v[j]))?x->v[i++]:y->v[j++];}DON(d);'.replace('d->v[i+j]','int k=i+j;d->v[k]'),'d','artan')
    ekle('dizi.sirala sirali.hizli_sirala','@(x)','qsort(x->v,n,4,sirala);DON(x);','d','yerinde')
    ekle('dizi.ters_cevir','@(x)','for(int i=0;i<n/2;i++){int t=x->v[i];x->v[i]=x->v[n-1-i];x->v[n-1-i]=t;}DON(x);','d','yerinde')
    ekle('dizi.esit_mi temel/karsilastir.dizi_esit_mi','@(x,y)','DON(n==y->n&&!memcmp(x->v,y->v,4*n));','b','esit')
    ekle('temel/karsilastir.dizi_karsilastir','@(x,y)','for(int i=0;i<n;i++){if(x->v[i]!=y->v[i])DON(x->v[i]<y->v[i]?-1:1);}DON(0);','i','esit')
    ekle('dizi.indirgeme_tam dizi.indirgeme dizi.katla_sag','@(x,0,|a: tam32,c: tam32| a + c)',
         'unsigned k=0;for(int i=0;i<n;i++)k+=x->v[i];DON((int)k);')
    ekle('dizi.carpim_tam','@(x)','for(int i=0;i<n;i++)if(!x->v[i])DON(0);long k=1;for(int i=0;i<n;i++){'
         'k*=x->v[i];if(k>2147483648L||k<INT_MIN)abort();}DON(sig(k));','i','bir')
    ekle('dizi.say dizi.say_tam','@(x,|a: tam32| a > 5)','int k=0;for(int i=0;i<n;i++)k+=x->v[i]>5;DON(k);')
    ekle('dizi.bir_mu dizi.bir_mu_tam','@(x,|a: tam32| a < 0)','for(int i=0;i<n;i++)if(x->v[i]<0)DON(1);DON(0);','b')
    ekle('dizi.tum_mu dizi.tum_mu_tam','@(x,|a: tam32| a > 0)','for(int i=0;i<n;i++)if(x->v[i]<=0)DON(0);DON(1);','b')
    ekle('dizi.say_esit','@(x,5)','int k=0;for(int i=0;i<n;i++)k+=x->v[i]==5;DON(k);')
    ekle('dizi.pozisyonlar','@(x,5)','D *d=dizi(b,n);int j=0;for(int i=0;i<n;i++)if(x->v[i]==5)d->v[j++]=i;d->n=j;DON(d);','d')
    ekle('dizi.harita_yerinde_tam','@(x,|a: tam32| a + 1)','for(int i=0;i<n;i++)x->v[i]++;DON(x);','d','yerinde')
    ekle('dizi.harita','@(x,|a: tam32| a + 1)','D *d=dizi(b,n);for(int i=0;i<n;i++)d->v[i]=x->v[i]+1;DON(d);','d')
    ekle('dizi.filtre','@(x,|a: tam32| a > 5)','D *d=dizi(b,n);int j=0;for(int i=0;i<n;i++)if(x->v[i]>5)d->v[j++]=x->v[i];d->n=j;DON(d);','d')
    for ad,k,bas,son in [('dizi.kopyala','x','0','n'),('dizi.dilimle','x,1,n-1','1','n-1'),
                         ('dizi.al_ilk_n yigin.yigin_cek','x,n-1','0','n-1'),
                         ('dizi.atla_n kuyruk.kuyruk_cikar','x,1','1','n'),('dizi.son_n','x,n-1','1','n')]:
        for isim in ad.split():
            ekle(isim,'@('+(k if isim.startswith('dizi') else 'x')+')',
                 f'D *d=dizi(b,{son}-{bas});memcpy(d->v,x->v+{bas},4*d->n);DON(d);','d')
    for ad,ikinci in [('birlestir_iki','y'),('tekrarla','x')]:
        ekle('dizi.'+ad,'@(x,'+('y' if ikinci=='y' else '2')+')',
             'D *d=dizi(b,n*2);memcpy(d->v,x->v,4*n);memcpy(d->v+n,'+ikinci+'->v,4*n);DON(d);','d')
    for ad,son,adim in [('aralik','n',1),('aralik_adim','n*2,2',2)]:
        ekle('dizi.'+ad,'@(0,'+son+')',f'D *d=dizi(b,n);for(int i=0;i<n;i++)d->v[i]=i*{adim};DON(d);','d')
    ekle('dizi.tekrar_eden_mi','@(x)','for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(x->v[i]==x->v[j])DON(1);DON(0);','b','sontekrar')
    for ad in ['benzersiz','birlesim','kesisim','fark']:
        kosul={'kesisim':'!var','fark':'var'}.get(ad,'0')
        ekle('dizi.'+ad,'@(x)' if ad=='benzersiz' else '@(x,y)',
             'D *d=dizi(b,n+y->n);int j=0;for(int i=0;i<'+('n+y->n' if ad=='birlesim' else 'n')+';i++){'
             'int z=i<n?x->v[i]:y->v[i-n],var=0;for(int h=0;h<y->n;h++)var|=y->v[h]==z;'
             'if('+kosul+')continue;int k=0;while(k<j&&d->v[k]!=z)k++;if(k==j)d->v[j++]=z;}d->n=j;DON(d);','d','kume')


def sayilar():
    top='long k=0;for(int i=0;i<n;i++)k+=x->v[i];'
    ekle('istatistik.ist_toplam temel/sayisal.dizi_toplam dizi.toplam_tam','@(x)',top+'DON(sig(k));')
    ekle('istatistik.ist_ortalama','@(x)',top+'DON(n?k/n:YOK);','o')
    ekle('temel/sayisal.dizi_ortalama','@(x)',top+'DON(n?k/n:0);')
    for ad,op in [('min_tam temel/sayisal.dizi_min temel/karsilastir.en_kucuk_dizi','<'),
                  ('maks_tam temel/sayisal.dizi_maks temel/karsilastir.en_buyuk_dizi','>')]:
        ekle('dizi.'+ad,'@(x)',f'if(!n)DON(YOK);int k=x->v[0];for(int i=1;i<n;i++)if(x->v[i]{op}k)k=x->v[i];DON(k);','o')
    for prefix in ['istatistik.ist_','temel/sayisal.']:
        ist=prefix.startswith('istatistik')
        tur='o' if ist else 'i'
        bos='if(!n)DON('+('YOK' if ist else '0')+');'
        dar='DON(z>INT_MAX?YOK:z);' if ist else 'DON(sig(z));'
        ekle(prefix+('aralik' if ist else 'dizi_aralik'),'@(x)',bos+'int a=x->v[0],h=a;for(int i=1;i<n;i++){'
             'if(x->v[i]<a)a=x->v[i];if(x->v[i]>h)h=x->v[i];}long z=(long)h-a;'+dar,tur)
        var=bos+top+'long m=k/n;__int128 q=0;for(int i=0;i<n;i++){long h=x->v[i]-m;q+=(__int128)h*h;}long z=q/n;'
        ekle(prefix+'varyans','@(x)',var+dar,tur)
        ekle(prefix+'std_sapma','@(x)',var+'long r=sqrt(z);while(r*r>z)r--;while((r+1)*(r+1)<=z)r++;DON(r);',tur)
        ekle(prefix+'medyan','@(x)','if(!n)DON(YOK);int *v=kdl_bolge_ayir(b,4*n);memcpy(v,x->v,4*n);qsort(v,n,4,sirala);'
             'DON(((long)v[n/2]+v[(n-1)/2])/2);','o')
        ekle(prefix+'en_sik','@(x)','if(!n)DON(YOK);int *v=kdl_bolge_ayir(b,n*4);memcpy(v,x->v,n*4);qsort(v,n,4,sirala);'
             'int j=0,k=0;for(int i=0;i<n;i++){if(v[j]!=v[i])j=i;if(i-j+1>k)k=i-j+1;}'
             'for(int i=0;i<n;i++){int a=0,h=n;while(a<h){int m=(a+h)/2;if(v[m]<x->v[i])a=m+1;else h=m;}'
             'if(a<=n-k&&v[a+k-1]==x->v[i])DON(x->v[i]);}abort();','o')
    ekle('temel/matematik.obeb_dizi','@(x)','int k=0;for(int i=0;i<n;i++)k=obeb(k,abs(x->v[i]));DON(k);')
    ekle('temel/matematik.ekok_dizi','@(x)','int k=1;for(int i=0;i<n;i++){int a=abs(x->v[i]);k=k&&a?sig((long)k/obeb(k,a)*a):0;}DON(k);')


diziler()
sayilar()


def diger():
    ekle('obek.obek_gecerli_mi','@(x)','for(int i=1;i<n;i++)if(x->v[(i-1)/2]>x->v[i])DON(0);DON(1);','b','artan')
    ekle('obek.obek_kur','@(x)','for(int i=n/2-1;i>=0;i--)ele(x->v,n,i);DON(x);','d','yerinde')
    ekle('obek.obek_cek','@(x)','D *d=dizi(b,n-1);memcpy(d->v,x->v,4*(n-1));d->v[0]=x->v[n-1];ele(d->v,n-1,0);DON(d);','d','artan')
    ekle('obek.obek_ekle','@(x,-1)','int i=n;x->n++;while(i&&x->v[(i-1)/2]>-1){x->v[i]=x->v[(i-1)/2];i=(i-1)/2;}x->v[i]=-1;DON(x);','d','artan')
    ekle('tablo.tablo_olustur','@(n/3)','int k=n/3;if(k<1)k=1;if(k>715827882)abort();D *d=dizi(b,3*k+1);d->v[0]=k;memset(d->v+1,0,k*12);DON(d);','d')
    for ad,k,c,tur in [('boyut','x','int z=0;for(int i=0;i<h;i++)z+=v[i]==1;DON(z);','i'),
                       ('bos_mu','x','for(int i=0;i<h;i++)if(v[i]==1)DON(0);DON(1);','b')]:
        ekle('tablo.tablo_'+ad,'@('+k+')','int h=x->v[0],*v=x->v+1+2*h;'+c,tur,'tablo')
    for ad,son,yok,tur in [('bul','DON(x->v[i+1+h]);','DON(YOK);','o'),('var_mi','DON(1);','DON(0);','b'),
                           ('sil','v[i]=2;DON(1);','DON(0);','b'),('koy','x->v[i+1+h]=7;DON(0);',
                           'if(j<0)DON(-1);v[j]=1;x->v[j+1]=0;x->v[j+1+h]=7;DON(1);','i')]:
        ekle('tablo.tablo_'+ad,'@(x,0'+(',7)' if ad=='koy' else ')'),
             'int h=x->v[0],*v=x->v+1+2*h,j=-1;for(int i=0;i<h;i++){if(v[i]==1){if(!x->v[i+1]){'
             +son+'}}else{if(j<0)j=i;if(!v[i])break;}}'+yok,tur,'tablo')
    ekle('karma.karma_dizi_tam','@(x)','long k=17;for(int i=0;i<n;i++)k=(k*131+x->v[i]+3000000021L)%1000000007;DON(k);')
    ekle('rastgele.rastgele_dizi','@(n,17)','D *d=dizi(b,n);long z=18;for(int i=0;i<n;i++)d->v[i]=z=z*16807%2147483647;DON(d);','d')
    ekle('rastgele.rastgele_karistir','@(x,17)','long z=18;for(int i=n-1;i;i--){z=z*16807%2147483647;int j=z%(i+1);'
         'int h=x->v[i];x->v[i]=x->v[j];x->v[j]=h;}DON(x);','d','karistir')
    for ek in ['', '_isaretli']:
        ekle('geometri.geo_alan_iki_kat'+ek,'@(x,y)','__int128 q=0;for(int i=0;i<n;i++){int j=i+1==n?0:i+1;'
             'q+=(__int128)x->v[i]*y->v[j]-(__int128)x->v[j]*y->v[i];}DON(sig('+('q' if ek else 'q<0?-q:q')+'));')
    ekle('matris.mat_olustur','@(n,1,0)','if(n<0)abort();D *d=dizi(b,n);memset(d->v,0,n*4);DON(d);','d')
    ekle('matris.mat_birim','@(n)','D *d=dizi(b,sig((long)n*n));memset(d->v,0,d->n*4);for(int i=0;i<n;i++)d->v[i*n+i]=1;DON(d);','d','kare')
    ekle('matris.mat_iz','@(x,n)','if((long)n*n!=x->n)abort();long z=0;for(int i=0;i<n;i++)z+=x->v[i*n+i];DON(sig(z));','i','kare')
    ekle('matris.mat_topla','@(x,y)','if(n!=y->n)abort();D *d=dizi(b,n);for(int i=0;i<n;i++)d->v[i]=sig((long)x->v[i]+y->v[i]);DON(d);','d')
    ekle('matris.mat_skaler_carp','@(x,3)','D *d=dizi(b,n);for(int i=0;i<n;i++)d->v[i]=sig(3L*x->v[i]);DON(d);','d')
    ekle('matris.mat_transpoze','@(x,n,1)','if(x->n!=n)abort();D *d=dizi(b,n);for(int i=0;i<n;i++)d->v[i]=x->v[i];DON(d);','d')
    ekle('matris.mat_carp','@(x,y,1,n,1)','if(n!=x->n||n!=y->n)abort();D *d=dizi(b,1);__int128 z=0;'
         'for(int i=0;i<n;i++)z+=(long)x->v[i]*y->v[i];d->v[0]=sig(z);DON(d);','d')


diger()


def dosya():
    ekle('dosya.yol_birlestir','@(s,t)','int a=strlen(s);if(!a)DON(t);if(!*t)DON(s);'
         'int u=s[a-1]==47,v=*t==47;DON(bir(b,s,u||v?"":"/",t+(u&&v)));','s')
    ekle('dosya.uzanti','@(s)',"S p=strrchr(s,'/');p=p?p+1:s;S q=strrchr(p,'.');DON(q&&q>p?kes(b,q+1,strlen(q+1)):\"\");",'s')
    for ad,k,c,tur,g in [
        ('yaz_metin','t,s','yaz(t,s,strlen(s),0,0)','i','yaz'),
        ('ekle','t,s','yaz(t,s,strlen(s),0,1)','i','yaz'),
        ('ekle_satir','t,s','yaz(t,s,strlen(s),1,1)','i','satir'),
        ('ikili_yaz','t,x','yaz(t,(S)x->v,x->n,0,0)','i','yaz'),
        ('kopyala','"kaynak",t','yaz(t,oku(b,"kaynak",4*n,0),4*n,0,0)','i','yaz'),
        ('oku_metin','"kaynak"','oku(b,"kaynak",4*n,1)','s','oku'),
        ('ikili_oku','"kaynak"','ham(b,n)','h','oku'),
        ('oku_satirlar','"kaynak"','satirlar(b,n)','l','oku'),
        ('dizin_listele','"liste"','adlar(b,"liste")','l','dizin')]:
        hata={'i':'-1','l':'[]','h':'[]','s':'"-"'}[tur]
        ekle('dosya.'+ad,'eşleş @('+k+') { tamam(z) => { ver z'+(' olarak tam64' if tur=='i' else '')+
             '; } hata(h) => { ver '+hata+'; } } ver '+hata+';','DON('+c+');',tur,g)
    for ad,sat in [('yaz',0),('satir_yaz',1)]:
        ekle('dosya.'+ad,'eşleş ac(t,"yazma") { tamam(d) => { eşleş @(d,s) { tamam(f) => { eşleş kapat(f) { tamam(z) => { ver z olarak tam64; } hata(h) => { ver -1; } } } hata(h) => { ver -2; } } } hata(h) => { ver -3; } } ver -4;',
             f'yaz(t,s,strlen(s),{sat},0); DON(0);','i','satir' if sat else 'yaz')
    ekle('dosya.satir_oku','eşleş ac("kaynak","okuma") { tamam(d) => { eşleş @(d) { tamam(r) => { değişken a=r.satir; değişken f=r.d; imha(r); eşleş kapat(f) { tamam(z) => { eşleş a { değer(v) => { ver v; } hiç => { ver ""; } } } hata(h) => { ver h; } } } hata(h) => { ver h; } } } hata(h) => { ver h; } } ver "-";',
         'DON(oku(b,"kaynak",4*n,1));','s','oku')


dosya()
ekle('json.json_alan','değişken a: Dizi<metin> = [s]; değişken v: Dizi<JsonDeger> = [JsonDeger::Metin(s)]; eşleş @(JsonDeger::Nesne(a,v),t) { değer(z) => { eşleş json_metin_al(z) { değer(p) => { ver p; } hiç => { ver "-"; } } } hiç => { ver "-"; } } ver "-";',
     'DON(!strcmp(s,t)?s:"-");','s')
ekle('regex.derle','eşleş @(s) { tamam(r) => { değişken d: Dizi<tam32> = []; değişken i=0; iken i<dizi_boyut(r.op) { dizi_ekle(d,r.op[i]); dizi_ekle(d,r.a[i]); dizi_ekle(d,r.b[i]); i=i+1; } ver d; } hata(h) => { ver []; } } ver [];',
     'int m=strlen(s);D *d=dizi(b,m>65536?0:3*(m+1));for(int i=0;i<m;i++){if(s[i]<97||s[i]>122)abort();'
     'if(m<=65536){d->v[i*3]=0;d->v[3*i+1]=s[i];d->v[3*i+2]=0;}}if(m<=65536){d->v[3*m]=4;d->v[3*m+1]=d->v[3*m+2]=0;}DON(d);','d','desen')

ekle('ag.gonder','eşleş @(Baglanti { h:h198 }, s) { tamam(q) => { eşleş kapat(q) { tamam(v) => { ver v olarak tam64; } hata(e) => { ver -1; } } } hata(e) => { ver -2; } } ver -3;',
     'if(kdl_soket_gonder(h198,s)<0)abort();DON(kdl_soket_kapat(h198));','i','gonder')
ekle('ag.al','''değişken q = Baglanti { h:h198 };
    değişken z = "";
    değişken kalan = 4*n;
    iken kalan > 0 {
        değişken boy=kalan;
        eğer boy > 16384 { boy=16384; }
        eşleş al(q,boy) {
            tamam(r) => {
                değişken p=r.veri;
                q=r.b;
                imha(r);
                kalan=kalan-metin_uzunluk(p);
                z=metin_birlestir(z,p);
            }
            hata(e) => { ver e; }
        }
    }
    eşleş kapat(q) { tamam(v) => { ver z; } hata(e) => { ver e; } } ver "-";''',
     'DON(al198(b,4*n));','s','al')
