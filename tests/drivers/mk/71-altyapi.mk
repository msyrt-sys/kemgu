.PHONY: test-dalga71
test-drivers: test-dalga71
test-dalga71:
	+$(MAKE) -f Makefile calistir_uretilenler calistir_kapi_secici calistir_kapi_kayit \
	  calistir_tarif_tasinabilir calistir_kapi_butcesi calistir_bm_x86_hda_acilis
