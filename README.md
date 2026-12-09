# MTA-STS für adriandylanwulf.de

Dieses öffentliche Repository veröffentlicht die **MTA-STS-Richtlinie (SMTP MTA Strict Transport Security)** für die E-Mail-Domain **adriandylanwulf.de**.

- **Maschinenlesbare Richtlinie:** https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
- **GitHub-Repository:** https://github.com/adriandylanwulf/mta-sts
- **E-Mail-Plattform:** Google Workspace
- **Hosting:** GitHub Pages

## Zweck

MTA-STS ist ein Internetstandard (RFC 8461), der die Sicherheit der E-Mail-Übertragung zwischen Mailservern verbessert. Unterstützende sendende Mailserver können die veröffentlichte Richtlinie abrufen und prüfen, ob E-Mails ausschließlich über die festgelegten Empfangsserver und mit SMTP STARTTLS sowie einem gültigen TLS-Zertifikat zugestellt werden können.

MTA-STS reduziert bestimmte Risiken durch Downgrade- und Man-in-the-Middle-Angriffe auf dem Transportweg. Es verschlüsselt nicht den Inhalt eines Postfachs und ersetzt weder Ende-zu-Ende-Verschlüsselung noch Spam- und Schadsoftwareschutz.

## Verhalten der Subdomain

Die Subdomain ist als technischer Veröffentlichungsendpunkt vorgesehen. Die Startseite (`/`) und nicht vorhandene Pfade werden über die GitHub-Pages-Fehlerbehandlung zur maschinenlesbaren Richtliniendatei weitergeleitet:

`https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt`

Die Richtliniendatei selbst bleibt direkt abrufbar. Die HTML-Weiterleitung dient der Browsernavigation; sie ersetzt nicht die Richtliniendatei und verändert deren Inhalt nicht.

## Aktuelle Richtlinie

Die Datei `.well-known/mta-sts.txt` enthält derzeit:

```text
version: STSv1
mode: enforce
mx: ASPMX.L.GOOGLE.COM
mx: ALT1.ASPMX.L.GOOGLE.COM
mx: ALT2.ASPMX.L.GOOGLE.COM
mx: ALT3.ASPMX.L.GOOGLE.COM
mx: ALT4.ASPMX.L.GOOGLE.COM
max_age: 2592000
```

Die MX-Namen müssen mit den tatsächlich im öffentlichen DNS veröffentlichten MX-Zielen übereinstimmen. Google Workspace dokumentiert für neuere Konfigurationen auch `smtp.google.com`; die klassischen Google-MX-Hosts werden weiterhin unterstützt. Vor dem produktiven Einsatz von `mode: enforce` müssen alle aufgeführten Hosts auf SMTP STARTTLS und gültige, öffentlich vertrauenswürdige TLS-Zertifikate geprüft werden.

MTA-STS betrifft ausschließlich die **eingehende SMTP-Zustellung** an die Domain. Es ist nicht für SMTP-Submission oder ausgehende Mailserver gedacht.

## DNS-Erkennung

Sendende Mailserver entdecken die Richtlinie über einen TXT-Datensatz unter `_mta-sts.adriandylanwulf.de`.

Beispielformat:

```dns
_mta-sts.adriandylanwulf.de. TXT "v=STSv1; id=EINDEUTIGE-KENNUNG"
```

Die Beispielkennung muss durch eine tatsächlich verwendete eindeutige Kennung ersetzt werden. Bei einer Änderung der Richtlinie wird eine neue Kennung veröffentlicht. Zuerst muss die aktualisierte Richtliniendatei über HTTPS erreichbar sein; anschließend wird der TXT-Datensatz angepasst.

## GitHub-Pages-Konfiguration

Vorgesehene Einstellungen unter **Repository → Settings → Pages**:

| Einstellung | Wert |
| --- | --- |
| Quelle | Deploy from a branch |
| Branch | `main` |
| Verzeichnis | `/(root)` |
| Eigene Domain | `mta-sts.adriandylanwulf.de` |
| HTTPS erzwingen | Nach Bereitstellung des TLS-Zertifikats aktivieren |

Die DNS-Zone verbleibt beim bestehenden DNS-Anbieter. Für die Subdomain wird üblicherweise ein CNAME-Eintrag benötigt:

| Typ | Host | Ziel |
| --- | --- | --- |
| CNAME | `mta-sts` | `adriandylanwulf.github.io` |

Maßgeblich ist der Zielwert, den GitHub in den Pages-Einstellungen anzeigt. Für denselben Hostnamen dürfen keine widersprüchlichen A-, AAAA- oder CNAME-Einträge bestehen. Die Subdomain sollte nicht über einen vorgeschalteten Proxy geleitet werden.

## Prüfung

Richtliniendatei abrufen:

```bash
curl -sS -D - https://mta-sts.adriandylanwulf.de/.well-known/mta-sts.txt
```

Weiterleitung der Startseite prüfen:

```bash
curl -sS -L -D - https://mta-sts.adriandylanwulf.de/
```

MTA-STS-TXT-Datensatz prüfen:

```bash
dig +short TXT _mta-sts.adriandylanwulf.de
```

MX-Konfiguration prüfen:

```bash
dig +short MX adriandylanwulf.de
```

## Standards und Dokumentation

- [RFC 8461 – SMTP MTA Strict Transport Security](https://www.rfc-editor.org/rfc/rfc8461)
- [RFC 8460 – SMTP TLS Reporting](https://www.rfc-editor.org/rfc/rfc8460)
- [Google Workspace – MX-Einträge einrichten](https://knowledge.workspace.google.com/admin/domains/set-up-mx-records-for-google-workspace)
- [GitHub Pages – Eigene Domain konfigurieren](https://docs.github.com/de/pages/configuring-a-custom-domain-for-your-github-pages-site)
- [GitHub Pages – HTTPS absichern](https://docs.github.com/de/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)

## Lizenz

Dieses Projekt basiert auf der [MTA-STS-Vorlage von Julian Pawlowski](https://github.com/jpawlowski/mta-sts.template). Die Lizenzbedingungen stehen in [LICENSE.md](LICENSE.md).
