# MTA-STS für adriandylanwulf.de

Öffentliche Veröffentlichung der **MTA-STS-Richtlinie (SMTP MTA Strict Transport Security)** für die E-Mail-Domain **adriandylanwulf.de**. Das Projekt dokumentiert und veröffentlicht die Richtlinie, mit der unterstützende fremde Mailserver die verschlüsselte Zustellung von E-Mails an diese Domain absichern können.

- **Öffentliche Website:** https://mta-sts.adriandylanwulf.de/
- **Maschinenlesbare Richtlinie:** https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
- **Quellcode und Änderungsverlauf:** https://github.com/adriandylanwulf/mta-sts

## Was ist MTA-STS?

MTA-STS ist ein Internetstandard zur Verbesserung der Transportsicherheit bei der E-Mail-Zustellung zwischen Mailservern. Ein empfangender Mailserver veröffentlicht eine Richtlinie. Unterstützende sendende Mailserver können diese Richtlinie abrufen und prüfen, ob die Verbindung zum zuständigen Empfangsserver verschlüsselt über SMTP STARTTLS erfolgt und dessen TLS-Zertifikat gültig ist.

Dadurch wird das Risiko bestimmter Downgrade- und Man-in-the-Middle-Angriffe auf dem Transportweg reduziert. MTA-STS verschlüsselt nicht den Inhalt eines Postfachs und ersetzt weder Ende-zu-Ende-Verschlüsselung noch Spam- und Schadsoftwareschutz.

## Zweck dieses Projekts

Dieses Repository stellt ausschließlich die öffentliche MTA-STS-Richtlinie für `adriandylanwulf.de` bereit. Es ist kein Mailserver und nimmt keine E-Mails entgegen.

- **E-Mail-Plattform:** Google Workspace
- **Veröffentlichung:** GitHub Pages
- **Quellverwaltung:** öffentliches GitHub-Repository
- **DNS-Verwaltung:** bleibt beim bestehenden DNS-Anbieter
- **Richtlinienpfad:** `/.well-known/mta-sts.txt`

Die Website dient der transparenten Information und der standardkonformen Bereitstellung der maschinenlesbaren Richtlinie. Sie verwendet keine Analyse- oder Trackingdienste, keine Werbeelemente, keine Cookies und keine extern eingebundenen Skripte oder Schriftarten.

## Projektstruktur

| Datei / Verzeichnis | Aufgabe |
| --- | --- |
| `.well-known/mta-sts.txt` | Maschinenlesbare MTA-STS-Richtlinie |
| `index.html` | Deutsche Informationsseite zum Projekt |
| `404.html` | Deutsche Fehlerseite für nicht vorhandene Seiten |
| `CNAME` | Eigene Domain für GitHub Pages |
| `robots.txt` | Regeln für Suchmaschinen-Crawler |
| `sitemap.xml` | Sitemap für die öffentliche Website |
| `.nojekyll` | Deaktiviert die Jekyll-Verarbeitung durch GitHub Pages |
| `README.md` | Technische Dokumentation des Projekts |
| `LICENSE.md` | Lizenzhinweis des zugrunde liegenden Vorlagenprojekts |

## Veröffentlichung mit GitHub Pages

Die Website wird direkt aus dem Hauptzweig dieses Repositorys veröffentlicht. Ein eigener Build-Prozess oder ein zusätzliches Hosting-System ist nicht erforderlich.

Unter **Einstellungen → Pages** sind folgende Werte vorgesehen:

| Einstellung | Wert |
| --- | --- |
| Quelle | Aus einem Branch bereitstellen |
| Branch | `main` |
| Verzeichnis | `/(root)` |
| Eigene Domain | `mta-sts.adriandylanwulf.de` |
| HTTPS erzwingen | Aktivieren, sobald das Zertifikat bereitsteht |

Das Repository ist öffentlich. Damit kann GitHub Pages im kostenlosen GitHub-Tarif genutzt werden.

## DNS und eigene Domain

Die DNS-Zone bleibt beim bisherigen DNS-Anbieter. Für GitHub Pages müssen keine Nameserver umgestellt werden.

Für die Subdomain wird üblicherweise folgender DNS-Eintrag benötigt:

| Typ | Name / Host | Ziel |
| --- | --- | --- |
| CNAME | `mta-sts` | `adriandylanwulf.github.io` |

Maßgeblich ist der Zielwert, den GitHub in den Pages-Einstellungen für dieses Repository anzeigt. Für denselben Hostnamen dürfen keine widersprüchlichen A-, AAAA- oder CNAME-Einträge bestehen. Der DNS-Eintrag sollte nicht über einen vorgeschalteten Proxy geleitet werden.

Nach der DNS-Einrichtung muss GitHub die eigene Domain als korrekt eingerichtet erkennen und ein TLS-Zertifikat bereitstellen. Erst danach sollte **HTTPS erzwingen** aktiviert werden.

## Aktuell veröffentlichte Richtlinie

Die Datei `/.well-known/mta-sts.txt` enthält derzeit folgende Google-Workspace-MX-Hostnamen:

- `ASPMX.L.GOOGLE.COM`
- `ALT1.ASPMX.L.GOOGLE.COM`
- `ALT2.ASPMX.L.GOOGLE.COM`
- `ALT3.ASPMX.L.GOOGLE.COM`
- `ALT4.ASPMX.L.GOOGLE.COM`

Die Richtlinie ist aktuell auf `mode: enforce` eingestellt. Der Wert `max_age: 259200` entspricht einer Gültigkeitsdauer von drei Tagen.

**Wichtiger technischer Hinweis:** Die MX-Einträge in der Richtlinie müssen exakt zur tatsächlich veröffentlichten MX-Konfiguration der Domain passen. Google Workspace dokumentiert für neuere Konfigurationen auch `smtp.google.com`; die genannten klassischen Google-MX-Hosts werden weiterhin unterstützt. Vor einer Änderung oder dem dauerhaften Einsatz der Richtlinie müssen die tatsächlich im öffentlichen DNS veröffentlichten MX-Ziele geprüft werden. Zusätzlich muss für jeden aufgeführten MX-Host SMTP STARTTLS mit einem gültigen, öffentlich vertrauenswürdigen TLS-Zertifikat funktionieren.

MTA-STS betrifft ausschließlich die eingehende SMTP-Zustellung an die Domain. SMTP-Server für den E-Mail-Versand, Webmail-Adressen oder andere nicht als MX veröffentlichte Systeme gehören nicht in diese Liste.

## DNS-Erkennungsdatensatz

Sendende Mailserver finden die Richtlinie über einen TXT-Datensatz unter:

`_mta-sts.adriandylanwulf.de`

Das Format lautet:

```dns
_mta-sts.adriandylanwulf.de. TXT "v=STSv1; id=EINDEUTIGE-KENNUNG"
```

Die Kennung ist ein Beispiel und muss durch die tatsächlich verwendete Kennung ersetzt werden. Eine neue Kennung ist erforderlich, wenn sich der Inhalt der Richtlinie ändert. Die neue Richtliniendatei muss zuerst veröffentlicht und über HTTPS geprüft werden; erst danach wird der TXT-Datensatz angepasst.

## Änderungen sicher veröffentlichen

1. Zuerst die aktuell veröffentlichten MX-Einträge der Domain prüfen.
2. Die Datei `.well-known/mta-sts.txt` nur ändern, wenn die Mailserver-Infrastruktur oder die Richtlinie dies erfordert.
3. Die Änderung in den Branch `main` übernehmen.
4. Warten, bis GitHub Pages die neue Version veröffentlicht hat.
5. Prüfen, ob die Richtlinien-URL über HTTPS mit HTTP-Status 200, ohne Weiterleitung und mit vollständigem Klartextinhalt erreichbar ist.
6. Erst anschließend den TXT-Datensatz `_mta-sts` mit einer neuen eindeutigen Kennung aktualisieren.
7. STARTTLS und die Zertifikate aller aufgeführten MX-Hosts überprüfen.
8. Die konfigurierten SMTP-TLS-Berichte regelmäßig auswerten.

`mode: enforce` darf nur verwendet werden, wenn alle aufgeführten MX-Hosts korrekt und technisch geprüft sind. Bei einem Wechsel der Mailplattform oder der MX-Server muss die Richtlinie rechtzeitig angepasst werden.

## Technische Prüfung

Richtlinie und HTTP-Antwort prüfen:

```bash
curl -sS -D - https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
```

MTA-STS-Erkennungsdatensatz abfragen:

```bash
dig +short TXT _mta-sts.adriandylanwulf.de
```

Tatsächlich veröffentlichte MX-Einträge abfragen:

```bash
dig +short MX adriandylanwulf.de
```

Die Richtlinien-URL muss öffentlich über HTTPS erreichbar sein und den vollständigen Richtlinientext ausliefern. Die GitHub-Repository-Adresse ist nicht die MTA-STS-Richtlinienadresse.

## Standards und weiterführende Informationen

- [RFC 8461 – SMTP MTA Strict Transport Security (MTA-STS)](https://www.rfc-editor.org/rfc/rfc8461) – technischer Internetstandard für MTA-STS.
- [RFC 8460 – SMTP TLS Reporting](https://www.rfc-editor.org/rfc/rfc8460) – Standard für TLS-Berichte bei der E-Mail-Zustellung.
- [Google Workspace – MX-Einträge einrichten](https://knowledge.workspace.google.com/admin/domains/set-up-mx-records-for-google-workspace) – offizielle Informationen zur MX-Konfiguration.
- [GitHub Pages – Eigene Domain konfigurieren](https://docs.github.com/de/pages/configuring-a-custom-domain-for-your-github-pages-site) – Dokumentation zur Domain-Einrichtung.
- [GitHub Pages – HTTPS absichern](https://docs.github.com/de/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https) – Informationen zu HTTPS und TLS.

## Lizenz

Dieses Projekt basiert auf der [MTA-STS-Vorlage von Julian Pawlowski](https://github.com/jpawlowski/mta-sts.template). Die Lizenzbedingungen stehen in der Datei [LICENSE.md](LICENSE.md).
