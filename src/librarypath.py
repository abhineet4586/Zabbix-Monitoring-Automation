import importlib
import sys
import os

def getLibPath():
    fullpath = os.path.realpath(__file__)
    path, file = os.path.split(fullpath)
    path = path.replace("src", "lib")
    print(path)
    return path
