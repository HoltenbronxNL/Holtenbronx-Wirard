# -*- coding: utf-8 -*-
"""Diggz-repository en Diggz add-ons installeren.

Installeert de officiele Diggz-repository (repository.diggz) en biedt een
menu waarmee handige Diggz add-ons rechtstreeks uit de Diggz-index
geinstalleerd kunnen worden. De repository zelf blijft de bron van waaruit
Kodi alle overige Diggz add-ons kan bijwerken.
"""

import json
import os
import shutil
import urllib.request
import zipfile
import xml.etree.ElementTree as ET

import xbmc
import xbmcgui

REPO_ID = 'repository.diggz'
REPO_ZIP_URL = 'https://nebulous42069.github.io/diggz/Diggz_Repo.zip'
INDEX_URL = ('https://raw.githubusercontent.com/nebulous42069/Omega/main/'
             'omega/zips/addons.xml')
USER_AGENT = 'Holtenbronx-Wizard/1.4'

import xbmcvfs

KODI_HOME = xbmcvfs.translatePath('special://home')
ADDONS = os.path.join(KODI_HOME, 'addons')
TEMP = xbmcvfs.translatePath('special://temp')

# Handige Diggz add-ons die de wizard snel kan installeren. De repository
# zelf levert alle andere Diggz add-ons via Kodi's eigen add-on-browser.
QUICK_PICKS = [
    ('plugin.program.chef21', 'Chef Wizard (Diggz builds & tools)'),
    ('plugin.program.quickfix', 'Quick Fixes'),
    ('service.multistaller', 'Multi Installer'),
    ('script.diggzskins', 'Diggz Skin Switcher'),
    ('script.favourites', 'Favourites script'),
    ('plugin.video.imdb.trailers', 'IMDb Trailers'),
    ('plugin.video.giptv', 'GIPTV (IPTV-speler)'),
]


def _ensure_dir(path):
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception as exc:
        xbmc.log('[Holtenbronx Wizard] map aanmaken mislukt (%s): %s'
                 % (path, exc), xbmc.LOGERROR)
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'De map kon niet worden aangemaakt:\n%s' % path,
                            str(exc))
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


def _download(url, dest):
    tmp = dest + '.part'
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
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'Downloaden mislukt:\n%s' % exc, str(url))
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def _extract(zpath, dest):
    if os.path.isdir(dest):
        shutil.rmtree(dest, ignore_errors=True)
    if not _ensure_dir(dest):
        return False
    try:
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(dest)
        return True
    except Exception as exc:
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'Zip kon niet worden uitgepakt:\n%s' % exc)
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
        xbmc.log('[Holtenbronx Wizard] Diggz-index laden mislukt: %s' % exc,
                 xbmc.LOGWARNING)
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
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'De Diggz-repository-zip heeft een onbekende inhoud.')
        return False
    dst = os.path.join(ADDONS, REPO_ID)
    if os.path.isdir(dst):
        shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, dirs_exist_ok=True)
    if not _wait_known(REPO_ID):
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'Kodi ziet de Diggz-repository nog niet.',
                            'Herstart Kodi en probeer het opnieuw.')
        return False
    _enable(REPO_ID)
    xbmcgui.Dialog().notification('Holtenbronx Wizard',
                                  'Diggz-repository is geinstalleerd',
                                  xbmcgui.NOTIFICATION_INFO, 4000)
    return True


def install_addon(addon_id):
    """Installeer een losse Diggz add-on rechtstreeks uit de index."""
    index = _index()
    entry = index.get(addon_id)
    if not entry:
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'Add-on %s staat niet in de Diggz-index.' % addon_id)
        return False
    _name, version = entry
    if not version:
        xbmcgui.Dialog().ok('Holtenbronx Wizard',
                            'Versie-info voor %s ontbreekt.' % addon_id)
        return False
    if not _ensure_dir(TEMP):
        return False
    zpath = os.path.join(TEMP, '%s.zip' % addon_id)
    if not _download(_zip_url(addon_id, version), zpath):
        return False
    stage = os.path.join(TEMP, 'diggz_pkg_%s' % addon_id)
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
            xbmcgui.Dialog().ok('Holtenbronx Wizard',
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
    xbmcgui.Dialog().notification('Holtenbronx Wizard',
                                  '%s is geinstalleerd' % _name,
                                  xbmcgui.NOTIFICATION_INFO, 4000)
    return True


def menu():
    """Menu: repository installeren of een losse Diggz add-on kiezen."""
    d = xbmcgui.Dialog()
    repo_status = 'bijwerken' if _known(REPO_ID) else 'installeren'
    items = ['Diggz-repository %s' % repo_status]
    items += ['%s installeren' % name for _aid, name in QUICK_PICKS]
    items += ['Terug']
    while True:
        c = d.select('Diggz add-ons', items)
        if c < 0 or c == len(items) - 1:
            return
        if c == 0:
            install_repo()
        else:
            addon_id = QUICK_PICKS[c - 1][0]
            if install_addon(addon_id):
                pass
        return
