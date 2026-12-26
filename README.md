# MTA-STS für adriandylanwulf.de

Dieses öffentliche Repository stellt die MTA-STS-Richtlinie für meine E-Mail-Domain bereit. Die E-Mail-Plattform ist **Microsoft 365 (Exchange Online)**, die Richtlinie liegt auf **GitHub Pages**. Die DNS-Zone bleibt bei IONOS; DNSSEC und eingehendes SMTP DANE ergänzen den Transportschutz.

- Richtlinie (direkt, maschinenlesbar): https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
- Projekt: https://github.com/adriandylanwulf/mta-sts

## Aktueller Stand

Stand der Prüfung: 27. Dezember 2026 (MEZ). Die Umstellung von Google Workspace auf Microsoft 365 erfolgte am 22. Dezember 2026. Die produktive Richtlinie war zu diesem Zeitpunkt bereits auf Microsoft umgestellt; hier ist ihre Dokumentation nachgezogen.

```text
version: STSv1
mode: enforce
mx: adriandylanwulf-de.c-v1.mx.microsoft
max_age: 2592000
```

Der einzige veröffentlichte MX-Eintrag hat Priorität 0 und zeigt auf den hier genannten Microsoft-Host. `mode: enforce` verlangt bei unterstützenden sendenden Mailservern einen zur Richtlinie passenden MX und authentifiziertes STARTTLS. `max_age: 2592000` entspricht 30 Tagen. Maßgeblich sind immer die tatsächlich veröffentlichten MX-Daten und die Dateien im Repository, nicht pauschale MX-Beispiele eines Mailanbieters.

MTA-STS schützt die **eingehende SMTP-Übertragung zwischen Mailservern**, soweit die sendende Infrastruktur den Standard unterstützt. Es ersetzt keine Ende-zu-Ende-Verschlüsselung, Absenderauthentifizierung (SPF/DKIM/DMARC), Malware-Filterung oder SMTP-Submission-Sicherheit. SMTP DANE mit DNSSEC ist ein ergänzender, eigenständiger Schutzmechanismus. TLS Reporting (TLS-RPT) erlaubt die Beobachtung von Transportfehlern.

## DNS und Bereitstellung

Beim Abgleich am 27. Dezember war für die Policy-Erkennung folgender TXT-Eintrag veröffentlicht:

```dns
_mta-sts.adriandylanwulf.de. TXT "v=STSv1; id=202612220845"
```

Der bestehende Wert ist gültig. Reine Dokumentationsänderungen erfordern keine neue Policy-ID.

GitHub Pages liefert die Website aus dem Projekt aus; der Custom Domain-Eintrag `CNAME` im Repository lautet `mta-sts.adriandylanwulf.de`. Die produktive DNS-Auflösung der Policy-Subdomain liefert aktuell A- und AAAA-Einträge von GitHub Pages; ein öffentlicher CNAME-Record war nicht sichtbar. Diese funktionierende Zuordnung, DNSSEC und die Microsoft-MX-Einträge werden durch dieses Projekt nicht geändert. Falls die Pages-Zuordnung je neu eingerichtet werden muss, sind die aktuellen GitHub-Dokumentation und die im Pages-Dialog ausgewiesenen Zielwerte maßgeblich; die `CNAME`-Datei im Repository ist kein DNS-Record.

`.nojekyll` erlaubt GitHub Pages, den versteckten Ordner `.well-known` unverändert mit auszuliefern. Die Startseite und die benutzerdefinierte 404-Seite führen Browser per HTML/JavaScript zur Richtlinie; sie sind keine HTTP-Weiterleitung und kein Ersatz für den festen HTTPS-Endpunkt. Ein nicht vorhandener Pfad behält Status 404.

## Prüfen

Den folgenden Validator ohne Zugangsdaten, Bibliotheken oder Änderungen an der Infrastruktur ausführen (Python 3); für den Live-Modus wird zusätzlich `dig` benötigt:

```bash
python3 validate_policy.py
python3 validate_policy.py --self-test
python3 validate_policy.py --live
```

Der Offline-Test vergleicht Policy-Datei, README-Beispiel und erwarteten aktuellen Microsoft-MX, prüft die Syntax sowie die Pages-Dateien. Der Live-Test prüft zusätzlich HTTPS mit regulärer Zertifikatsprüfung, Status 200 ohne Redirect, Content-Type text/plain, identische Policy-Bytes und die öffentlich aufgelösten MX/TXT-Werte. Er versendet keine E-Mail und verändert kein DNS.

Weitere manuelle Kontrollen:

```bash
curl -fsS -D - https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
dig +short MX adriandylanwulf.de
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
- [GitHub Pages: Eigene Domain verwalten](https://docs.github.com/de/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [GitHub Pages: HTTPS absichern](https://docs.github.com/de/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)

## Lizenz

Dieses Projekt basiert auf der [MTA-STS-Vorlage von Julian Pawlowski](https://github.com/jpawlowski/mta-sts.template). Die Lizenzbedingungen stehen in [LICENSE.md](LICENSE.md).
