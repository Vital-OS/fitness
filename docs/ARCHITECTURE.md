# Fitness-KB Architektur

Dieses Repo ist die Source of Truth für die freigegebenen Übungs-, Muskel- und
Anatomiedaten. Es enthält keine App-Laufzeit, Firebase-Konfiguration oder Cloud
Functions. Die Web-App- und Build-Integration ist im
[Fitness-Dev-Repo](https://github.com/Vital-OS/fitness-dev/blob/master/docs/CATALOG_ARCHITECTURE.md)
dokumentiert.

## Datenbereiche

- `exercises/`: freigegebene, fachlich geprüfte Übungen.
- `inbox/`: Entwürfe vor dem Coach-Review; nur die Freigabe überführt Daten in
  den fachlichen Bestand.
- `muscles/`: Muskeldefinitionen und Regions-Buckets.
- `rules/`, `registry/`, `anatomy_teaching/` und `coaching_notes/`: Regeln,
  externe Zuordnungen und fachliche Anreicherung.
- `vendor/`: gepinnte Quellen wie Yuhonas, FMA und BodyParts3D; Pins stehen in
  `yuhonas.ref`, `fma.ref` und `bp3d.ref`.

## Verträge und Einstieg

- [`README.md`](../README.md) erklärt Layout, Quellen und Konsumenten.
- [`INBOX.md`](../INBOX.md) beschreibt Draft-, Enrichment- und Freigabeablauf.
- [`MANIFEST.yml`](../MANIFEST.yml) ist das maschinenlesbare Inventar.
- [`llms.txt`](../llms.txt) ist der kompakte Maschinenindex.

Datenformat- oder Taxonomieänderungen müssen die betroffenen Verträge und
Indizes im selben Commit aktualisieren. Firebase-, Hosting- und Functions-
Änderungen gehören zu den App- beziehungsweise Functions-Owner-Repos.
