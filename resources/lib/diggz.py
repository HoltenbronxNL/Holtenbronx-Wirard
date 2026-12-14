# -*- coding: utf-8 -*-
"""Diggz-repository en Diggz add-ons installeren.

Installeert de officiele Diggz-repository (repository.diggz) en kan alle
add-ons uit de Diggz-index (Omega-branch, Kodi 21/22) installeren:
alles-in-één-klik of een losse selectie via een multi-select-lijst.
"""

import json
import hashlib
import os
import shutil
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

import xbmc
import xbmcgui
import xbmcvfs



def _resolve_temp():
    """Robuuste temp-map.

    Op de Xbox (Kodi 21/22) kan translatePath('special://temp') leeg of
    niet-bestaand teruggeven; dat leidt tot relatieve paden en "Errno 2".
    We vallen daarom terug op special://home/temp en  controleren dat de map
    echt bestaat en beschrijfbaar is.
    """
    candidates = [
        xbmcvfs.translatePath('special://temp'),
        os.path.join(xbmcvfs.translatePath('special://home'), 'temp'),
    ]
    for path in candidates:
        if not path:
            continue
        try:
            os.makedirs(path, exist_ok=True)
            probe = os.path.join(path, '.hbw_probe')
            with open(probe, 'w') as handle:
                handle.write('x')
            os.remove(probe)
            return path
        except Exception:
            continue
    # Uiterste val terug: de Kodi-home (bestaat altijd).
    return xbmcvfs.translatePath('special://home')
REPO_ID = 'repository.diggz'
REPO_ZIP_URL = 'https://nebulous42069.github.io/diggz/Diggz_Repo.zip'
INDEX_URL = ('https://raw.githubusercontent.com/nebulous42069/Omega/main/'
             'omega/zips/addons.xml')
USER_AGENT = 'Holtenbronx-Wizard/1.4'

KODI_HOME = xbmcvfs.translatePath('special://home')
ADDONS = os.path.join(KODI_HOME, 'addons')
TEMP = _resolve_temp()

QUIET = False


def _log(msg):
    xbmc.log('[Holtenbronx Wizard] %s' % msg, xbmc.LOGERROR if QUIET
             else xbmc.LOGINFO)


def _error_box(title, message, detail=''):
    """Foutmelding alleen bij handmatige acties; nooit bij bulk-install."""
    if QUIET:
        _log('%s %s %s' % (title, message, detail))
        return
    if detail:
        xbmcgui.Dialog().ok(title, message, detail)
    else:
        xbmcgui.Dialog().ok(title, message)


def _ensure_dir(path):
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception as exc:
        _log('map aanmaken mislukt (%s): %s' % (path, exc))
        _error_box('Holtenbronx Wizard',
                   'De map kon niet worden aangemaakt:\n%s' % path, str(exc))
        return False


def _known(addon_id):
    payload = {'jsonrpc': '2.0', 'id': 1, 'method': 'Addons.GetAddonDetails',
               'params': {'addonid': addon_id, 'properties': ['enabled']}}
    try:
        r = json.loads(xbmc.executeJSONRPC(json.dumps(payload)))
        return bool(r.get('result', {}).get('addon'))
    except Exception:
        return False


def _wait_known(addon_id, tries=20):
    for _ in range(tries):
        if _known(addon_id):
            return True
        xbmc.executebuiltin('UpdateLocalAddons')
        xbmc.sleep(500)
    return False


def _enable(addon_id):
    payload = {'jsonrpc': '2.0', 'id': 1, 'method': 'Addons.SetAddonEnabled',
               'params': {'addonid': addon_id, 'enabled': True}}
    try:
        xbmc.executeJSONRPC(json.dumps(payload))
    except Exception:
        pass


def _download(url, dest, retries=3):
    tmp = dest + '.part'
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as response:
                with open(tmp, 'wb') as handle:
                    shutil.copyfileobj(response, handle)
            if os.path.getsize(tmp) < 512:
                raise ValueError('bestand is te klein')
            shutil.move(tmp, dest)
            return True
        except Exception as exc:
            if attempt < retries - 1:
                xbmc.sleep(1000)
                continue
            _error_box('Holtenbronx Wizard', 'Downloaden mislukt:\n%s' % exc,
                       str(url))
            try:
                os.remove(tmp)
            except OSError:
                pass
            return False


def _long_path(path):
    """Maak een pad geschikt voor >260 tekens op Windows.

    Deep paden op de Xbox UWP-cache overtreden het
    Windows MAX_PATH (260 tekens) => Errno 2/3. De
    long-path prefix accepted paden tot ca. 32k tekens.
    """
    if os.name != 'nt':
        return path
    absolute = os.path.abspath(path)
    if absolute.startswith('\\\\?\\'):
        return absolute
    return '\\\\?\\' + absolute


def _extract_zip(zpath, dest):
    """Unpack een zip, ook als interne paden langer zijn dan 260 tekens."""
    with zipfile.ZipFile(zpath) as zf:
        if os.name != 'nt':
            zf.extractall(dest)
            return
        for info in zf.infolist():
            name = info.filename.replace('/', os.sep)
            target = os.path.join(dest, name)
            if info.filename.endswith('/'):
                os.makedirs(_long_path(target), exist_ok=True)
                continue
            parent = os.path.dirname(target)
            if parent:
                os.makedirs(_long_path(parent), exist_ok=True)
            with zf.open(info) as source, open(_long_path(target), 'wb') as out:
                shutil.copyfileobj(source, out)



def _extract(zpath, dest):
    if not zpath or not os.path.isfile(zpath):
        _error_box('Holtenbronx Wizard',
                   'Het zip-bestand bestaat niet (meer):\n%s' % (zpath or '(leeg pad)'))
        return False
    if os.path.isdir(dest):
        shutil.rmtree(dest, ignore_errors=True)
    if not _ensure_dir(dest):
        return False
    try:
        _extract_zip(zpath, dest)
        return True
    except Exception as exc:
        _error_box('Holtenbronx Wizard', 'Zip kon niet worden uitgepakt:\n%s' % exc)
        return False


def _index():
    """Lees de Diggz-index: {addon_id: (naam, versie)}."""
    try:
        req = urllib.request.Request(INDEX_URL, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        root = ET.fromstring(data)
        out = {}
        for addon in root.findall('addon'):
            aid = addon.get('id')
            out[aid] = (addon.get('name') or aid, addon.get('version') or '')
        return out
    except Exception as exc:
        _log('Diggz-index laden mislukt: %s' % exc)
        return {}


def _zip_url(addon_id, version):
    return ('https://raw.githubusercontent.com/nebulous42069/Omega/main/'
            'omega/zips/%s/%s-%s.zip' % (addon_id, addon_id, version))


def install_repo():
    """Installeer of werk de Diggz-repository bij."""
    if not _ensure_dir(TEMP):
        return False
    zpath = os.path.join(TEMP, 'Diggz_Repo.zip')
    if not _download(REPO_ZIP_URL, zpath):
        return False
    stage = os.path.join(TEMP, 'diggz_repo')
    if not _extract(zpath, stage):
        return False
    src = os.path.join(stage, REPO_ID)
    if not os.path.isdir(src):
        _error_box('Holtenbronx Wizard',
                   'De Diggz-repository-zip heeft een onbekende inhoud.')
        return False
    dst = os.path.join(ADDONS, REPO_ID)
    if os.path.isdir(dst):
        shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, dirs_exist_ok=True)
    if not _wait_known(REPO_ID):
        _error_box('Holtenbronx Wizard',
                   'Kodi ziet de Diggz-repository nog niet.',
                   'Herstart Kodi en probeer het opnieuw.')
        return False
    _enable(REPO_ID)
    if not QUIET:
        xbmcgui.Dialog().notification('Holtenbronx Wizard',
                                      'Diggz-repository is geinstalleerd',
                                      xbmcgui.NOTIFICATION_INFO, 4000)
    return True


def install_addon(addon_id, index=None):
    """Installeer een losse Diggz add-on rechtstreeks uit de index."""
    index = index if index is not None else _index()
    entry = index.get(addon_id)
    if not entry:
        _error_box('Holtenbronx Wizard',
                   'Add-on %s staat niet in de Diggz-index.' % addon_id)
        return False
    _name, version = entry
    if not version:
        _error_box('Holtenbronx Wizard', 'Versie-info voor %s ontbreekt.' % addon_id)
        return False
    if not _ensure_dir(TEMP):
        return False
    zpath = os.path.join(TEMP, '%s.zip' % addon_id)
    if not _download(_zip_url(addon_id, version), zpath):
        return False
    stage = os.path.join(TEMP, 'diggz_pkg_%s' % hashlib.md5(addon_id.encode()).hexdigest()[:8])
    if not _extract(zpath, stage):
        return False
    src = os.path.join(stage, addon_id)
    if not os.path.isfile(os.path.join(src, 'addon.xml')):
        found = None
        for root, _dirs, files in os.walk(stage):
            if 'addon.xml' in files:
                found = root
                break
        if not found:
            _error_box('Holtenbronx Wizard',
                       'Pakket %s heeft geen addon.xml.' % addon_id)
            return False
        src = found
    dst = os.path.join(ADDONS, addon_id)
    if os.path.isdir(dst):
        shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, dirs_exist_ok=True)
    if not _wait_known(addon_id):
        return False
    _enable(addon_id)
    if not QUIET:
        xbmcgui.Dialog().notification('Holtenbronx Wizard',
                                      '%s is geinstalleerd' % _name,
                                      xbmcgui.NOTIFICATION_INFO, 4000)
    return True


def _install_bulk(addon_ids, index):
    """Installeer een reeks add-ons met voortgangsdialog."""
    global QUIET
    QUIET = True
    total = len(addon_ids)
    dp = xbmcgui.DialogProgress()
    dp.create('Holtenbronx Wizard', 'Diggz add-ons installeren...')
    ok = 0
    try:
        for i, addon_id in enumerate(addon_ids, 1):
            if dp.iscanceled():
                break
            dp.update(int(i * 100.0 / (total + 1)),
                      '%d/%d: %s' % (i, total, addon_id))
            if install_addon(addon_id, index=index):
                ok += 1
    finally:
        QUIET = False
        dp.close()
    xbmcgui.Dialog().ok(
        'Holtenbronx Wizard',
        'Klaar: %s van de %d Diggz add-ons zijn geinstalleerd.' % (ok, total))


def menu():
    """Menu: repository, alles-in-één, of een losse selectie."""
    d = xbmcgui.Dialog()
    repo_status = 'bijwerken' if _known(REPO_ID) else 'installeren'
    items = [
        'Diggz-repository %s' % repo_status,
        'Alle Diggz add-ons installeren',
        'Kies losse add-ons...',
        'Terug',
    ]
    while True:
        c = d.select('Diggz add-ons', items)
        if c < 0 or c == len(items) - 1:
            return
        if c == 0:
            install_repo()
        elif c == 1:
            index = _index()
            if not index:
                d.ok('Holtenbronx Wizard',
                     'De Diggz-index kon niet worden geladen.',
                     'Controleer je internetverbinding.')
                continue
            ids = [aid for aid in index if aid != REPO_ID]
            if not ids:
                d.ok('Holtenbronx Wizard', 'De Diggz-index is leeg.')
                continue
            if d.yesno('Holtenbronx Wizard',
                       'Alle Diggz add-ons installeren?',
                       '%d add-ons worden gedownload en geinstalleerd.'
                       ' Dit kan enkele minuten duren.' % len(ids)):
                install_repo()
                _install_bulk(ids, index)
        elif c == 2:
            index = _index()
            if not index:
                d.ok('Holtenbronx Wizard',
                     'De Diggz-index kon niet worden geladen.',
                     'Controleer je internetverbinding.')
                continue
            labels = sorted('%s (%s)' % (name, aid)
                            for aid, (name, _v) in index.items() if aid != REPO_ID)
            picked = d.multiselect('Kies Diggz add-ons', labels)
            if not picked:
                continue
            chosen = [labels[i].rsplit(' (', 1)[-1][:-1] for i in picked]
            install_repo()
            _install_bulk(chosen, index)
