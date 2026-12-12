# Holtenbronx Wizard

Eén klik en Kodi staat klaar. De wizard installeert een complete Kodi 22-build en
voert onderhoud uit. Er zitten **geen** zenders, streams of accountgegevens in de
build; die stel je zelf in (bijvoorbeeld met Xstraem).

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

## Installeren

### 1. Repository

Installeer `repository.holtenbronx-1.1.0.zip` uit deze repository
(Kodi → Add-ons → Installeren vanuit zip).

> Heb je nog `repository.holtenbronx-1.0.0`? Verwijder die eerst. Die versie
> gebruikt het oude repo-schema en wordt door Kodi 22 geweigerd, waardoor de
> wizard niet verschijnt.

### 2. Wizard

Add-ons → Installeren vanuit repository → **Holtenbronx Repository** →
Programma-add-ons → **Holtenbronx Wizard**.

Liever direct: installeer `plugin.program.novawizard-1.3.2.zip`.

### 3. Build plaatsen

Open de wizard en kies **Aether-build installeren (Arctic Fuse 3)**. De wizard:

1. plaatst de repository van jurialmunkey,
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
repo/                              addons.xml + md5 + zip-bestanden
repository.holtenbronx/            repository-add-on (1.1.0)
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

- **1.3.2** – versie zichtbaar in de titel en in het Over-scherm
- **1.3.1** – repository werkt op Kodi 22 (nieuw `dir`-schema); wizard
  installeert add-ons via de ingebouwde opdracht, want Kodi 22 heeft geen
  JSON-RPC `InstallAddon` meer
- **1.3.0** – Aether-build (Arctic Fuse 3) met Nederlandse indeling
- **1.2.0** – NOVA-skin en vooringesteld menu
