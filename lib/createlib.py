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

#=================================================================================================
def createApplication(tempid, appName):
    json_request = commons.zapi.do_request('application.create',({'hostid': tempid, 'name': appName}))
    appids = json_request.get("result")
    commons._log("application id: "+appids['applicationids'][0])
    return appids['applicationids'][0]
#=================================================================================================
def createHostMacro(hostid, macro, value):
    try:
        json_request = commons.zapi.do_request("usermacro.create", ({"hostid": hostid, "macro": macro, "value": value}))
        macroids = json_request.get("result")
        commons._log("host macro ids: "+str(macroids))
        return str(macroids['hostmacroids'][0])
    except pyzabbix.ZabbixAPIException as e: 
        if( str(e).find("already exists")) !=-1:
            commons._log("ZabbixAPIException: "+str(e))
        else:
            commons._log("ZabbixAPIException: "+str(e))
        return 0
#=================================================================================================

