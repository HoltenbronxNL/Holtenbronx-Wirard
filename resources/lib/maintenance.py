# -*- coding: utf-8 -*-
"""Onderhoudstaken van de Holtenbronx Wizard."""

import os
import shutil

import xbmcgui
import xbmcvfs

KODI_HOME = xbmcvfs.translatePath('special://home')
ADDONS = os.path.join(KODI_HOME, 'addons')
USERDATA = xbmcvfs.translatePath('special://profile')


def _resolve_temp():
    """Robuuste temp-map.

    Op de Xbox (Kodi 21/22) kan translatePath('special://temp') leeg of
    niet-bestaand teruggeven; dat leidt tot relatieve paden en 'Errno 2'.
    We vallen daarom terug op special://home/temp en controleren dat de map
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


def _human(size):
    size = float(size)
    for unit in ('B', 'KB', 'MB', 'GB'):
        if size < 1024.0 or unit == 'GB':
            return '%.1f %s' % (size, unit)
        size /= 1024.0
    return '%.1f GB' % size


def _dir_size(path):
    total = 0
    if not os.path.isdir(path):
        return 0
    for dirpath, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(dirpath, f))
            except Exception:
                pass
    return total


def _wipe(path, label):
    if not path or not os.path.isdir(path):
        xbmcgui.Dialog().ok('Holtenbronx Wizard', '%s is al leeg of bestaat niet.' % label)
        return
    size = _dir_size(path)
    for name in os.listdir(path):
        fp = os.path.join(path, name)
        try:
            if os.path.isdir(fp):
                shutil.rmtree(fp, ignore_errors=True)
            else:
                os.remove(fp)
        except Exception:
            pass
    xbmcgui.Dialog().ok('Holtenbronx Wizard', '%s opgeschoond.\n%s vrijgemaakt.' % (label, _human(size)))


def clear_packages():
    _wipe(os.path.join(ADDONS, 'packages'), 'Pakketten (addons/packages)')


def clear_thumbnails():
    _wipe(os.path.join(USERDATA, 'Thumbnails'), 'Thumbnails')


def clear_cache():
    _wipe(_resolve_temp(), 'Cache (temp)')


def diagnose():
    """Controleer alle paden die de wizard gebruikt en toon het resultaat.

    Handig bij 'Errno 2'-fouten op de Xbox: toont precies welke map ontbreekt
    of niet beschrijfbaar is.
    """
    lines = []
    checks = [
        ('Kodi-home', KODI_HOME),
        ('Profiel (userdata)', USERDATA),
        ('Temp (cache)', xbmcvfs.translatePath('special://temp')),
        ('Temp (wizard-keuze)', _resolve_temp()),
        ('Add-ons-map', ADDONS),
    ]
    for label, path in checks:
        if not path:
            lines.append('%s: LEEG (translatePath gaf niets terug)' % label)
            continue
        exists = os.path.isdir(path)
        writable = False
        if exists:
            try:
                probe = os.path.join(path, '.hbw_probe')
                with open(probe, 'w') as handle:
                    handle.write('x')
                os.remove(probe)
                writable = True
            except Exception:
                pass
        status = ''
        if not exists:
            status = ' (BESTAAT NIET)'
        elif not writable:
            status = ' (NIET BESCHRIJFBAAR)'
        lines.append('%s: %s%s' % (label, path, status))
    xbmcgui.Dialog().ok('Holtenbronx Wizard - Diagnose', '\n'.join(lines))


def menu():
    d = xbmcgui.Dialog()
    items = [
        'Pakketten opschonen (addons/packages)',
        'Thumbnails opschonen (afbeeldingen)',
        'Cache opschonen (temp)',
        'Alles opschonen',
        'Diagnose (paden controleren)',
        '‹ Terug',
    ]
    while True:
        c = d.select('Holtenbronx Wizard · Onderhoud', items)
        if c < 0 or c == 5:
            return
        if c == 0:
            clear_packages()
        elif c == 1:
            clear_thumbnails()
        elif c == 2:
            clear_cache()
        elif c == 3:
            clear_packages()
            clear_thumbnails()
            clear_cache()
        elif c == 4:
            diagnose()
