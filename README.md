# MTA-STS für adriandylanwulf.de (Microsoft 365)

Dieses Repository veröffentlicht die SMTP-MTA-STS-Richtlinie meiner E-Mail-Domain für **Microsoft 365 / Exchange Online** über **GitHub Pages**. Die DNS-Zone liegt bei IONOS. DNSSEC, SMTP DANE und TLS Reporting (TLS-RPT) ergänzen den Transportschutz.

- [Produktive Richtlinie (direkt, maschinenlesbar)](https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt)
- [Quellcode](https://github.com/adriandylanwulf/mta-sts)

## Aktueller Stand

Stand: 1. Januar 2027, 21:00 Uhr (MEZ). Die produktive Microsoft-365-Richtlinie wird wieder über GitHub Pages bereitgestellt. Die zuvor veröffentlichten Policy-Bytes bleiben unverändert.

```text
version: STSv1
mode: enforce
mx: adriandylanwulf-de.c-v1.mx.microsoft
max_age: 31536000
```

Der einzige veröffentlichte MX-Eintrag hat Priorität 0 und zeigt auf den hier genannten Microsoft-Host. `mode: enforce` verlangt bei unterstützenden sendenden Mailservern einen zur Richtlinie passenden MX und authentifiziertes STARTTLS. `max_age: 31536000` entspricht 365 Tagen. Maßgeblich sind immer die tatsächlich veröffentlichten MX-Daten und die Policy-Datei, nicht pauschale MX-Beispiele eines Mailanbieters.

MTA-STS schützt die **eingehende SMTP-Übertragung zwischen Mailservern**, soweit die sendende Infrastruktur den Standard unterstützt. Es ersetzt keine Ende-zu-Ende-Verschlüsselung, Absenderauthentifizierung (SPF/DKIM/DMARC), Malware-Filterung oder SMTP-Submission-Sicherheit. SMTP DANE mit DNSSEC ist ein ergänzender, eigenständiger Schutzmechanismus.

## DNS-Konfiguration

Die folgenden DNS-Einträge bilden die derzeitige Konfiguration ab:

```dns
adriandylanwulf.de.          MX    0 adriandylanwulf-de.c-v1.mx.microsoft.
_mta-sts.adriandylanwulf.de. TXT   "v=STSv1; id=202701012100"
_smtp._tls.adriandylanwulf.de. TXT "v=TLSRPTv1; rua=mailto:8fc1085f@in.mailhardener.com"
```

TLS-RPT-Berichte gehen an Mailhardener. MTA-STS und TLS-RPT sind unabhängig von der DMARC-Konfiguration.

Die Policy-Subdomain ist bewusst per A-/AAAA-Einträgen direkt an GitHub Pages angebunden (Dual Stack):

```dns
mta-sts.adriandylanwulf.de. A    185.199.108.153
mta-sts.adriandylanwulf.de. A    185.199.109.153
mta-sts.adriandylanwulf.de. A    185.199.110.153
mta-sts.adriandylanwulf.de. A    185.199.111.153
mta-sts.adriandylanwulf.de. AAAA 2606:50c0:8000::153
mta-sts.adriandylanwulf.de. AAAA 2606:50c0:8001::153
mta-sts.adriandylanwulf.de. AAAA 2606:50c0:8002::153
mta-sts.adriandylanwulf.de. AAAA 2606:50c0:8003::153
```

Die DNS-Zone bleibt bei IONOS. Reine Dokumentationsänderungen erfordern keine neue Policy-ID.

## Bereitstellung über GitHub Pages

Die Veröffentlichung erfolgt statisch aus dem Hauptbranch `main`, ohne eigene Webserver-Software oder Build-Abhängigkeiten:

- `.well-known/mta-sts.txt`: einzige kanonische Richtlinie
- `CNAME`: eigene Domain `mta-sts.adriandylanwulf.de`
- `.nojekyll`: verhindert eine Jekyll-Verarbeitung und ermöglicht die Veröffentlichung des versteckten Verzeichnisses
- `index.html` und `404.html`: Browser-Weiterleitung zur kanonischen Policy
- `validate_policy.py`: prüft lokal und optional live die Veröffentlichung und DNS-Konfiguration

Der maschinenlesbare HTTPS-Endpunkt muss unmittelbar mit HTTP 200 und Content-Type `text/plain` ausgeliefert werden, ohne Weiterleitung. Die Browser-Weiterleitung der Startseite dient nur dem Komfort; der kanonische Endpunkt selbst wird nie umgeleitet.

## Prüfen

Den folgenden Validator ohne Zugangsdaten, Bibliotheken oder Änderungen an der Infrastruktur ausführen (Python 3); für den Live-Modus wird zusätzlich `dig` benötigt:

```bash
python3 validate_policy.py
python3 validate_policy.py --self-test
python3 validate_policy.py --live
```

Der Offline-Test vergleicht Policy-Datei, README-Beispiel und erwarteten Microsoft-MX, prüft die Syntax sowie die statischen GitHub-Pages-Dateien. Der Live-Test prüft zusätzlich HTTPS mit regulärer Zertifikatsprüfung, Status 200 ohne Redirect, Content-Type text/plain und Byte-Gleichheit. Er gleicht A/AAAA, MX, MTA-STS-Discovery und TLS-RPT mit allen autoritativen Nameservern ab. Er versendet keine E-Mail und verändert kein DNS.

Weitere manuelle Kontrollen:

```bash
curl -fsS -D - https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
dig +short MX adriandylanwulf.de
dig +short A mta-sts.adriandylanwulf.de
dig +short AAAA mta-sts.adriandylanwulf.de
dig +short TXT _mta-sts.adriandylanwulf.de
dig +short TXT _smtp._tls.adriandylanwulf.de
dig +dnssec @1.1.1.1 _25._tcp.adriandylanwulf-de.c-v1.mx.microsoft TLSA
```

Die DNSSEC-validierte TLSA-Auflösung allein beweist noch nicht, dass die tatsächlich präsentierte SMTP-Zertifikatskette zu den TLSA-Einträgen passt. Dies separat etwa mit der Microsoft Remote Connectivity Analyzer-DANE-Prüfung überprüfen.

## Änderungen an der produktiven Richtlinie

Bei einer späteren geplanten MX- oder Policy-Änderung müssen die betroffenen Empfangsserver erreichbar sein, das STARTTLS-Zertifikat und die MX-Zuordnung stimmen und DNS-/Policy-Änderungen in abgestimmter Reihenfolge durchgeführt werden. Gemäß RFC 8461 zuerst die neue Policy sicher über den festen HTTPS-Endpunkt veröffentlichen und verifizieren, dann die `_mta-sts`-TXT-ID ändern. Alte zwischengespeicherte Richtlinien und DNS-TTLs bei einer Migration berücksichtigen. Keine neuen Richtlinien blind in den Enforcement-Modus setzen, keine Mail-DNS-Änderungen allein durch dieses Webprojekt durchführen.

## Weitere Informationen

- [RFC 8461: SMTP MTA Strict Transport Security](https://www.rfc-editor.org/rfc/rfc8461)
- [RFC 8460: SMTP TLS Reporting](https://www.rfc-editor.org/rfc/rfc8460)
- [Microsoft Learn: SMTP DANE mit DNSSEC in Exchange Online](https://learn.microsoft.com/en-us/exchange/security-and-compliance/how-dane-secures-email)
- [GitHub Pages: Eigene Domains verwalten](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)

## Lizenz

Dieses Projekt basiert auf der [MTA-STS-Vorlage von Julian Pawlowski](https://github.com/jpawlowski/mta-sts.template). Die Lizenzbedingungen stehen in [LICENSE.md](LICENSE.md).
