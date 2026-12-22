#!/usr/bin/env python3
# ../kasa_govde testlerini bizim menteşe ölçülerimizle (H0, PEN: kasa.py) ve bizim parçalarımızla çalıştırır. Önce uret.py.
# python3 mentese_test.py katlanma_testi    |    python3 mentese_test.py sanal_baski sag
import sys; from kasa import *; import runpy
a=sys.argv; sys.argv=[a[1]+'.py',ARA+'test/',*a[2:]]; runpy.run_path(K+'../kasa_govde/'+a[1]+'.py',run_name='__main__')
