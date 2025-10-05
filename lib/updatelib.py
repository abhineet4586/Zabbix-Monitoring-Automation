import time, inspect, io, sys, os
import os.path
import json
import datetime
import random
import string
import re
import pyzabbix

import librarypath
sys.path.append(librarypath.getLibPath())
import commons

#================================================================================================
def updateHostMacro(macroid, value):
    try:
        json_request = commons.zapi.do_request("usermacro.update", ({"hostmacroid": macroid, "value": value}))
        macroids = json_request.get("result")
        commons._log("macro ids: "+str(macroids))
        return str(macroids['hostmacroids'][0])
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
        return 0
#================================================================================================
