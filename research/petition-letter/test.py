#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Alias launcher.

The brief names the script `test.py` ("python3 -B test.py RAW OUT"); the supplied
runner calls `study.py` ("python3 -B study.py RAW OUT"). They are the same program:
study.py holds the logic, this file runs it in place so either command works.

Standard library only; no network, no subprocess; argv (RAW, OUT) passes through
unchanged to study.py.
"""

import os
import runpy

_HERE = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(_HERE, "study.py"), run_name="__main__")
