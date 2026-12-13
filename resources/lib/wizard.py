# -*- coding: utf-8 -*-
"""Hoofdmenu en aansturing van de Holtenbronx Wizard."""

import xbmcgui

import aether
import installer
import maintenance
import updater
from buildinfo import BUILD_NAME, BUILD_VERSION

TITLE = 'Holtenbronx Wizard %s' % BUILD_VERSION


def _about():
    xbmcgui.Dialog().ok(
        TITLE,
        'Builds: Aether (Arctic Fuse 3) en %s.' % BUILD_NAME,
        'Open-source wizard (GPL-3.0): installeert een Kodi-build en voert '
        'onderhoud uit. Zonder zenders of streams; die stel je zelf in.')


def run():
    d = xbmcgui.Dialog()
    items = [
        'Aether-build installeren (Arctic Fuse 3)',
        'Fresh install (schone installatie)',
        'Menu en instellingen herstellen',
        'Nu controleren op updates',
        '%s-build installeren' % BUILD_NAME,
        'Onderhoud',
        'Over deze wizard (versie %s)' % BUILD_VERSION,
    ]
    while True:
        c = d.select(TITLE, items)
        if c < 0:
            return
        if c == 0:
            aether.install()
        elif c == 1:
            aether.fresh_install()
        elif c == 2:
            aether.restore()
        elif c == 3:
            updater.update_once()
        elif c == 4:
            installer.install()
        elif c == 5:
            maintenance.menu()
        elif c == 6:
            _about()
