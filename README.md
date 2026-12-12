# Holtenbronx Wizard

Eén klik en Kodi staat klaar. De wizard installeert een complete Kodi 22-build en
voert onderhoud uit. Er zitten **geen** zenders, streams of accountgegevens in de
build; die stel je zelf in (bijvoorbeeld met Xstraem).

**Laatste release: [v1.3.3](https://github.com/HoltenbronxNL/Holtenbronx-Wizard/releases/tag/v1.3.3)**
([downloads](#downloaden) · [controlegetallen](SHA256SUMS.txt))

![Aether: spotlight met fanart, beoordeling en speelduur](docs/aether-spotlight.png)

## Twee builds

| Build | Skin | Voor wie |
|---|---|---|
| **Aether** | Arctic Fuse 3 | moderne streaming-look met spotlight en widgetrijen |
| NOVA | skin.nova | lichte, rustige indeling met IPTV-menu's |

### Aether (aanbevolen)

- spotlight met fanart, clearlogo, beoordeling en speelduur
- rijen met Trending films, Trending series, populaire films en nieuwe films (TMDb)
- menu: **Start · Live-tv · Films · Series · Muziek · Agenda · Add-ons**
- volledig Nederlands: menu, widgets, skinteksten en info-labels
- live-tv en TV-gids via je eigen provider

![Aether: widgetrijen met posters](docs/aether-widgets.png)

![Aether: live-tv met Nu en Straks](docs/aether-live-tv.png)

![Holtenbronx Wizard: menu](docs/wizard-menu.png)

## Downloaden

| Bestand | Wat het is | Download |
|---|---|---|
| Repository 1.1.2 | verplicht voor installatie en updates | [zip](https://github.com/HoltenbronxNL/Holtenbronx-Wizard/releases/download/v1.3.3/repository.holtenbronx-1.1.2.zip) |
| Wizard 1.3.3 | de wizard zelf | [zip](https://github.com/HoltenbronxNL/Holtenbronx-Wizard/releases/download/v1.3.3/plugin.program.novawizard-1.3.3.zip) |
| NOVA-build | volledige NOVA-build (16 MB) | [zip](https://github.com/HoltenbronxNL/Holtenbronx-Wizard/releases/download/v1.3.3/nova-build.zip) |
| Aether-config | Nederlandse instellingen (los) | [zip](https://github.com/HoltenbronxNL/Holtenbronx-Wizard/releases/download/v1.3.3/aether-config.zip) |

**Controle:** vergelijk je download met `SHA256SUMS.txt`.
In PowerShell: `Get-FileHash bestand.zip -Algorithm SHA256`.

## Installeren

### 1. Repository

Installeer `repository.holtenbronx-1.1.0.zip` (Kodi → Add-ons → Installeren vanuit zip).

> Heb je nog `repository.holtenbronx-1.0.0`? Verwijder die eerst. Die versie
> gebruikt het oude repo-schema en wordt door Kodi 22 geweigerd, waardoor de
> wizard niet verschijnt.

### 2. Wizard

Add-ons → Installeren vanuit repository → **Holtenbronx Repository** →
Programma-add-ons → **Holtenbronx Wizard**.

Liever direct: installeer `plugin.program.novawizard-1.3.3.zip`.

### 3. Build plaatsen

Open de wizard en kies **Aether-build installeren (Arctic Fuse 3)** of
**NOVA-build installeren**. De wizard:

1. plaatst de repository van jurialmunkey (Aether) of de NOVA-bestanden (NOVA),
2. installeert de skin met de benodigde add-ons,
3. past de Nederlandse menu-indeling en skininstellingen toe,
4. zet de skin actief en herlaadt Kodi.

Daarna: **Menu en instellingen herstellen** als je de indeling ooit terug wilt.

## Wat zit er in de build?

- skin Arctic Fuse 3 met de bijbehorende officiële add-ons (TMDb Helper,
  Skin Variables, Texture Maker, lettertypen en weericonen)
- legale add-ons: YouTube, VRT NU, Retrospect, ESA, Vimeo, Dailymotion,
  Radio Browser, SomaFM, podcasts, Mixcloud, SoundCloud, Dumpert,
  OpenSubtitles, CU LRC Lyrics, UpNext en Open-Meteo
- Nederlandse menustructuur en widgetnamen, opgeslagen in
  `build/aether-config.zip`

## Onderhoud

- **Menu en instellingen herstellen** – zet de Nederlandse indeling terug
- **Onderhoud** – pakketten, thumbnails en cache opruimen

## Structuur

```
addon.xml                          wizard-definitie (plugin.program.novawizard)
default.py                         startpunt, ook met ?action=install|restore
resources/lib/aether.py            Aether-build installeren en herstellen
resources/lib/installer.py         NOVA-build installeren
resources/lib/maintenance.py       onderhoud
resources/lib/wizard.py            menu
resources/aether-config.zip        Nederlandse build-instellingen
build/aether-config.zip            idem, publiek downloadbaar
build/nova-build.zip               volledige NOVA-build
repo/                              addons.xml + md5 + zip-bestanden
repository.holtenbronx/            repository-add-on (1.1.0)
docs/                              screenshots
SHA256SUMS.txt                     controlegetallen van de downloads
```

## Aanroepen zonder menu

```
plugin://plugin.program.novawizard/?action=install
plugin://plugin.program.novawizard/?action=install&silent=1
plugin://plugin.program.novawizard/?action=restore
```

## Licentie

GPL-3.0. Zie `LICENSE`.

## Wijzigingen

- **1.3.3** - Aether-installatie betrouwbaar: pakketten worden rechtstreeks gedownload en uitgepakt, geen installatiefouten meer op een verse Kodi

- **1.3.2** – versie zichtbaar in de titel en in het Over-scherm
- **1.3.1** – repository werkt op Kodi 22 (nieuw `dir`-schema); wizard
  installeert add-ons via de ingebouwde opdracht, want Kodi 22 heeft geen
  JSON-RPC `InstallAddon` meer
- **1.3.0** – Aether-build (Arctic Fuse 3) met Nederlandse indeling
- **1.2.0** – NOVA-skin en vooringesteld menu
