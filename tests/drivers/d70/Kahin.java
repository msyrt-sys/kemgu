import java.io.*;
import java.security.*;
import java.security.spec.*;
import java.util.*;
import javax.crypto.*;

class Kahin {
    // Yalnız bilinen cevap deneyinde, tüketilen rastgeleliği de denetle.
    static class Akis extends SecureRandom {
        final byte[] veri;
        int i;
        Akis(byte[] v) { veri = v; }
        public void nextBytes(byte[] b) {
            System.arraycopy(veri, i, b, 0, b.length);
            i += b.length;
        }
        void bitti() {
            if (i != veri.length) throw new AssertionError(i);
        }
    }
    static final DataInputStream gir = new DataInputStream(System.in);
    static void yaz(byte[]... list) throws IOException {
        for (byte[] b : list) System.out.write(b);
    }
    public static void main(String[] a) throws Exception {
        switch (a[0]) {
            case "keccak" -> {
                var sha = MessageDigest.getInstance("SHA3-256");
                for (int i=0; i<200; i++) yaz(sha.digest(gir.readNBytes(gir.readUnsignedShort())));
            }
            default -> throw new IllegalArgumentException(a[0]);
        }
        if (gir.read() != -1) throw new AssertionError("Artık veri");
        System.out.flush();
    }
}
