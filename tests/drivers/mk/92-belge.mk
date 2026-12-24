# Uzun derleme öncesi yalnız belgelerin biçimini ve olumsuz örneklerini sına.
.PHONY: belge92
belge92:
	@python3 -B -X utf8 tests/belge/kurulum_test.py
	@python3 -B -X utf8 tests/belge/kullanici_test.py
	@python3 -B -X utf8 tests/belge/bag_test.py

lint: belge92
