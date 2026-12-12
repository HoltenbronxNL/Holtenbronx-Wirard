# -*- coding: utf-8 -*-
"""Hoofdmenu en aansturing van de Holtenbronx Wizard."""

import xbmcgui

import aether
import installer
import maintenance
from buildinfo import BUILD_NAME, BUILD_VERSION


def _about():
    xbmcgui.Dialog().ok(
        'Holtenbronx Wizard',
        '%s-build %s' % (BUILD_NAME, BUILD_VERSION),
        'Aether (Arctic Fuse 3) en NOVA.\n'
        'Open-source wizard (GPL-3.0): installeert een Kodi-build en voert '
        'onderhoud uit. Zonder zenders of streams; die stel je zelf in.')


def run():
    d = xbmcgui.Dialog()
    items = [
        'Aether-build installeren (Arctic Fuse 3)',
        'Menu en instellingen herstellen',
        'NOVA-build installeren',
        'Onderhoud',
        'Over Holtenbronx Wizard',
    ]
    while True:
        c = d.select('Holtenbronx Wizard', items)
        if c < 0:
            return
        if c == 0:
            aether.install()
        elif c == 1:
            aether.restore()
        elif c == 2:
            installer.install()
        elif c == 3:
            maintenance.menu()
        elif c == 4:
            _about()
