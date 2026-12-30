# Dalga 245 · Derleyici maliyeti
Derleyici kaynakları değişmedi. Deney ikilisi tohumun ürettiği IR kopyasından kuruldu.
Derleyicinin kendisinde dinamik LLVM komutları %7,6, masaüstünde %11,3 azaldı.
İki karesel yol bulundu. Biri sabit ifadelerde, diğeri çıplak işlevler listesinde.
Bu oranlar derleme süresini ölçmez.
