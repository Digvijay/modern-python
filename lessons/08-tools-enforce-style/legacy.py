# -*- coding: utf-8 -*-
from __future__ import print_function
import sys, os
from collections import OrderedDict
from typing import List

class SightingManager(object):
    def __init__(self, fileName):
        self.fileName = fileName
        self.totals   = OrderedDict()

    def getTotals( self ):
        return self.totals

    def loadFile( self ):
        handle = open(self.fileName, 'r')
        rows = handle.readlines()
        handle.close()
        for i in range(1, len(rows)):
            parts = rows[i].strip().split(',')
            if not parts[0] in self.totals.keys():
                self.totals[parts[0]] = 0
            self.totals[parts[0]] = self.totals[parts[0]] + int(parts[2])

    def printReport( self ):
        for key in sorted(list(self.totals.keys())):
            if self.totals[key] != None and self.totals[key] > 0 :
                print("{0}: {1} birds".format(key, self.totals[key]))


if __name__ == '__main__':
    manager = SightingManager(sys.argv[1]); manager.loadFile()
    manager.printReport()
