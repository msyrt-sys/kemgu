// JDK 25, TLS 1.3. Yalnız yerel deney için iki ayrı uç.
// Eşin açık sertifikası önceden doğrulanmış olmalıdır.
import java.io.*;
import java.net.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.security.cert.CertificateFactory;
import java.util.*;
import javax.net.ssl.*;

class Hibrit {
    static SSLContext baglam(Path kimlik, Path es) throws Exception {
        char[] parola = System.console() != null
            ? System.console().readPassword("Deney anahtarlığı parolası > ")
            : new BufferedReader(new InputStreamReader(System.in)).readLine().toCharArray();
        var km = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
        try {
            var ks = KeyStore.getInstance("PKCS12");
            try (var f = Files.newInputStream(kimlik)) {
                ks.load(f, parola);
            }
            km.init(ks, parola);
        } finally {
            Arrays.fill(parola, '\0');
        }
        var guven = KeyStore.getInstance("PKCS12");
        guven.load(null, null);
        try (var f = Files.newInputStream(es)) {
            var sertifika = CertificateFactory.getInstance("X.509").generateCertificate(f);
            guven.setCertificateEntry("es", sertifika);
        }
        var tm = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
        tm.init(guven);
        var ctx = SSLContext.getInstance("TLSv1.3");
        ctx.init(km.getKeyManagers(), tm.getTrustManagers(), null);
        return ctx;
    }

    static void kur(SSLSocket s, boolean sunucu, Path hedef) throws Exception {
        s.setSoTimeout(12000);
        var p = s.getSSLParameters();
        p.setProtocols(new String[] {"TLSv1.3"});
        p.setNamedGroups(new String[] {"X25519MLKEM768"});
        p.setNeedClientAuth(true);
        s.setSSLParameters(p);
        s.startHandshake();
        var oturum = (ExtendedSSLSession) s.getSession();
        oturum.getPeerPrincipal();
        // Sunucu istemciyi de doğrulamadan istemcinin dosya yazmasını önle.
        if (sunucu) {
            s.getOutputStream().write(1);
            s.getOutputStream().flush();
        } else if (s.getInputStream().read() != 1) {
            throw new SSLException("Karşı uç onayı yok");
        }
        byte[] veri = oturum.exportKeyingMaterialData("EXPORTER-KEMGU-Gizli-Hat-v1", new byte[0], 48);
        var izin = PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------"));
        var kip = Set.of(StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE, StandardOpenOption.SYNC);
        try (var f = Files.newByteChannel(hedef, kip, izin)) {
            var b = ByteBuffer.wrap(veri);
            while (b.hasRemaining()) f.write(b);
        } finally {
            Arrays.fill(veri, (byte)0);
        }
    }

    public static void main(String[] a) throws Exception {
        if (a.length != 5 || !(a[0].equals("dinle") || a[0].equals("baglan")))
            throw new IllegalArgumentException("dinle|baglan PORT kimlik.p12 es.cer hat.psk");
        var ctx = baglam(Path.of(a[2]), Path.of(a[3]));
        var adres = InetAddress.getByName("127.0.0.1");
        int port = Integer.parseInt(a[1]);
        var dosya = Path.of(a[4]);
        if (a[0].equals("dinle")) {
            try (var l = ctx.getServerSocketFactory().createServerSocket(port, 1, adres)) {
                l.setSoTimeout(20000);
                System.out.println("DINLIYOR " + l.getLocalPort());
                try (var s = (SSLSocket) l.accept()) {
                    kur(s, true, dosya);
                }
            }
        } else {
            try (var s = (SSLSocket) ctx.getSocketFactory().createSocket(adres, port)) {
                kur(s, false, dosya);
            }
        }
    }
}
