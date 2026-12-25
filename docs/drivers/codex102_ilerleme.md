# Dalga 102 ilerleme

- A · Dalga 101 birleştirildi. İki üretilen tablonun yenilenmesi son adıma bırakıldı. Kabuk, çağrı, uygulama ve sürücü farkları koddan önce kaydedildi.
- Bölüm seçicisi için `python3 -B tools/kapi/kapi_secici.py --taban origin/h1/paket100` sonucu `test_tumu`. İç çağrı ayrıca sabit `-j10`. Son takım kuralı gereği yalnız doğrudan kapılar, en çok üç iş. Tam takımlar entegrasyona ait.
- A taban kapıları · arm_masa100 ve bm_x86_surec_abi geçti (37 sn).
- B2/C6 · KVM 2 ve 4 CPU, 4 süreç, SVC 11 başarılı, 61 desteklenmiyor. Yığın deneyi 20 sn. İlk ölçüm aracının tam OS açılış metni beklentisi deney girişine uygun değildi. QMP, DTB ve kas_adet birlikte denetlendi.
