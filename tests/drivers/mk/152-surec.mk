ifndef DALGA152_DAHIL
DALGA152_DAHIL := 1
.PHONY: calistir_surec_turlari152
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu: calistir_surec_turlari152
kapi_sinifi_diger: calistir_surec_turlari152
calistir_surec_turlari152: | $(BUILD)
	@python3 -B -X utf8 tests/qemu/surec_turlari_test.py

# Yalnız kendi başına yeni disk ve OVMF ile başlayan turlar.
D152_KAPILAR := $(addprefix calistir_bm_x86_,cok_surec_hesap kaynak_cocuk_bolum_1 \
    kaynak_cocuk_bolum_6 duzenle v1_kesinti ekran_fare_bolum_usb dosyalar_bolum_gezgin \
    kabuk14_1 kabuk14_6 v1_tam_bolum_1 v1_tam_bolum_6)
$(D152_KAPILAR): private export SUREC_ORTAK_IMAJ := 1
else
calistir_surec_turlari152:
	+$(MAKE) -f Makefile $@
endif
endif
