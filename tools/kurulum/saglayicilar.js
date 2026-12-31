    // Kurulu sunucunun yetenekleri, aynı oturum ve iptal denetimiyle kullanılır.
    if (v.languages.registerReferenceProvider) ekle(v.languages.registerReferenceProvider(dil, {
        async provideReferences(d, p, context, iptal) {
            const liste = await oturum.sor(d, p, 'references', {context}, iptal);
            return liste?.map(x => new v.Location(v.Uri.parse(x.uri), aralik(x.range)));
        }
    }));
    if (v.languages.registerSignatureHelpProvider) ekle(v.languages.registerSignatureHelpProvider(dil, {
        async provideSignatureHelp(d, p, iptal) {
            const bilgi = await oturum.sor(d, p, 'signatureHelp', {}, iptal);
            if (!bilgi) return;
            const sonuc = new v.SignatureHelp();
            sonuc.activeSignature = bilgi.activeSignature;
            sonuc.activeParameter = bilgi.activeParameter;
            sonuc.signatures = bilgi.signatures.map(s => {
                const imza = new v.SignatureInformation(s.label);
                imza.parameters = s.parameters.map(x => new v.ParameterInformation(x.label));
                return imza;
            });
            return sonuc;
        }
    }, '(', ','));
