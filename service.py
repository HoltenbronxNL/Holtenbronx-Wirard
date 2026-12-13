# -*- coding: utf-8 -*-
"""Achtergronddienst van de Holtenbronx Wizard (automatisch installeren/updaten)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'lib'))

import updater  # noqa: E402

if __name__ == '__main__':
    updater.start()
