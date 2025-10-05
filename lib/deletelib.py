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
import searchlib
#=================================================================================================
def deleteItems(tempid, jsonObj):
    a = ""
    a = a + "["
    for nm in jsonObj:
        print("delete item:::>>> " + nm)
        itemid = searchlib.searchItemId(tempid, nm)
        if itemid != 0:
            a = a + str(itemid) + ","
    a = a[:-1] + "]"
    if a == "[]" or a == "]":
        commons._log("none of the item exists in template "+str(tempid))
        return 0
    commons._log("final request string: \n"+a)
    try:
        json_request=commons.zapi.do_request("item.delete", (json.loads(a)))
        output = json_request.get("result")
        commons._log("items "+str(jsonObj)+" deleted succesfully: "+str(output))
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
#=================================================================================================
def deleteItemPrototypes(tempid, jsonObj):
    a = ""
    a = a + "[ "
    for nm in jsonObj:
        print("delete item prototypes:::>>> " + nm)
        id1 = searchlib.searchItemPrototypeId(tempid, nm)
        if id1 != 0:
            a = a + str(id1) + ","
    a = a[:-1] + "]"
    if a == "[]" or a == "]":
        commons._log("none of the item prototype exists in template "+str(tempid))
        return 0
    commons._log("final request string: \n"+a)
    try:
        json_request=commons.zapi.do_request("itemprototype.delete", (json.loads(a)))
        output = json_request.get("result")
        commons._log("item prototypes "+str(jsonObj)+" deleted succesfully: "+str(output))
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
#================================================================================================
def deleteLLDs(tempid, jsonObj):
    a = ""
    a = a + "[ "
    for nm in jsonObj:
        print("delete LLDs:::>>> " + nm)
        id1 = searchlib.searchRuleId(tempid, nm)
        if id1 != 0:
            a = a + str(id1) + ","
    a = a[:-1] + "]"
    if a == "[]" or a == "]":
        commons._log("none of the LLD exists in template "+str(tempid))
        return 0
    commons._log("final request string: \n"+a)
    try:
        json_request=commons.zapi.do_request("discoveryrule.delete", (json.loads(a)))
        output = json_request.get("result")
        commons._log("LLD "+str(jsonObj)+" deleted succesfully: "+str(output))
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
#================================================================================================
def deleteTriggerPrototypes(tempid, jsonObj):
    a = ""
    a = a + "[ "
    for nm in jsonObj:
        print("delete Trigger Prototypes:::>>> " + nm)
        id1 = searchlib.searchTriggerPrototypeId(tempid, nm)
        if id1 != 0:
            a = a + str(id1) + ","
    a = a[:-1] + "]"
    if a == "[]" or a == "]":
        commons._log("none of the Trigger Prototype exists in template "+str(tempid))
        return 0
    commons._log("final request string: \n"+a)
    try:
        json_request=commons.zapi.do_request("triggerprototype.delete", (json.loads(a)))
        output = json_request.get("result")
        commons._log("Trigger Prototypes "+str(jsonObj)+" deleted succesfully: "+str(output))
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
#================================================================================================
def deleteTriggers(tempid, jsonObj):
    a = ""
    a = a + "[ "
    for nm in jsonObj:
        print("delete Prototypes:::>>> " + nm)
        id1 = searchlib.searchTriggerId(tempid, nm)
        if id1 != 0:
            a = a + str(id1) + ","
    a = a[:-1] + "]"
    if a == "[]" or a == "]":
        commons._log("none of the Trigger exists in template "+str(tempid))
        return 0
    commons._log("final request string: \n"+a)
    try:
        json_request=commons.zapi.do_request("trigger.delete", (json.loads(a)))
        output = json_request.get("result")
        commons._log("Trigger "+str(jsonObj)+" deleted succesfully: "+str(output))
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
#=================================================================================================
def deleteHostMacro(macroid):
    try:
        json_request = commons.zapi.do_request("usermacro.delete", [macroid])
        macroids = json_request.get("result")
        commons._log("macro ids: "+str(macroids))
        return str(macroids['hostmacroids'][0])
    except pyzabbix.ZabbixAPIException as e: 
        commons._log("ZabbixAPIException: "+str(e))
        return 0
#================================================================================================

