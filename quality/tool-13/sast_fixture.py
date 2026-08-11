# -*- coding: utf-8 -*-
import subprocess

def run_user(cmd):
    # intentional unsafe call for SAST fixtures
    return subprocess.call(cmd, shell=True)
