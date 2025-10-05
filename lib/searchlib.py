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
def searchApplicationId(tempid, appName):
    json_request = commons.zapi.do_request('application.get',({'templateids': [tempid],'search':{'name': appName},'searchWildcardsEnabled' : 'false','output':['applicationid']}))
    appids = json_request.get("result")
    commons._log("search results: "+str(appids))
    if len(appids) > 0:
        for id in appids:
            appid = id.get("applicationid")
            commons._log ("application exists, application id: "+appid)
            return appid
    else:  
        commons._log("application \""+appName+"\" doesnot exists.")  
        return 0
#=================================================================================================
def searchUserMacroId(templateORHostId, macro):
    json_request=commons.zapi.do_request("usermacro.get",({'hostids': [templateORHostId],'search':{'macro': macro},'output':['hostmacroid']}))
    y = json_request.get("result")
    commons._log("search macro result: "+str(y))
    if len(y) > 0:
        commons._log("result macro id: "+str(y[0]['hostmacroid']))
        return (y[0]['hostmacroid'])
    else:
        return 0
#================================================================================================
def searchTemplateId(templateName):
    json_request = commons.zapi.do_request("template.get",({"search": {"host":""+templateName+""},"output":"templateid"}))
    y = json_request.get("result")
    commons._log("template search result: "+str(y))
    if "[]" == str(y):
        commons._log("template \"" + templateName + "\" doesnot exists.")
        return 0
    else:
        for id in y:
            tempid1 = id.get("templateid")
            commons._log ("template id: "+tempid1)
            return tempid1
#=================================================================================================
def searchGroupId(groupName):
    json_request = commons.zapi.do_request("hostgroup.get",  ({'search':{'name': groupName}, 'searchWildcardsEnabled' : 'false'}))
    ids = json_request.get("result")
    commons._log("search results: "+str(ids))
    if len(ids) > 0:
        for id in ids:
            grpid = id.get("groupid")
            commons._log ("group exists, group id: "+grpid)
            return grpid
    else:  
        commons._log("group \""+groupName+"\" doesnot exists.")  
        return 0
#=================================================================================================
def searchApplicationId(tempid, appName):
    json_request = commons.zapi.do_request('application.get',({'templateids': [tempid],'search':{'name': appName},'searchWildcardsEnabled' : 'false','output':['applicationid']}))
    appids = json_request.get("result")
    commons._log("search results: "+str(appids))
    if len(appids) > 0:
        for id in appids:
            appid = id.get("applicationid")
            commons._log ("application exists, application id: "+appid)
            return appid
    else:  
        commons._log("application \""+appName+"\" doesnot exists.")  
        return 0
#=================================================================================================
def searchItemId(tempid, name):
    json_request = commons.zapi.do_request('item.get',({'templateids': [tempid],'search':{'name': name},'output':['itemid']}))
    ids = json_request.get("result")
    commons._log("search results: "+str(ids))
    if len(ids) > 0:
        itemid = ids[0]['itemid']
        commons._log ("item "+name+" exists, item id: "+itemid)
        return itemid            
    else:  
        commons._log("item with name \""+name+"\" doesnot exists.")  
        return 0
#=================================================================================================
def searchTriggerId(templateId, description):
    json_request=commons.zapi.do_request("trigger.get",({"search": {"templateids": templateId, "description": description},"output":"triggerid"}))
    y = json_request.get("result")
    commons._log("search results: "+str(y))
    if len(y) > 0:
        for id in y:
            tid = id.get("triggerid")
            commons._log ("trigger id: "+tid)
            return tid            
    else:  
        commons._log("trigger \""+description+"\" doesnot exists.")  
        return 0
#=================================================================================================
def searchRuleId(tempid, name):
    json_request = commons.zapi.do_request("discoveryrule.get",({'templateids': [tempid], "search": {"name":""+name+""},"output":"itemid"}))
    dRuleIds = json_request.get("result")
    commons._log("rule search results: " + str(dRuleIds))
    if len(dRuleIds) > 0:
        dRId = dRuleIds[0]['itemid']
        commons._log("result ruleid: " + dRId)
        return dRId            
    else:  
        commons._log("rule \""+name+"\" doesnot exists.")  
        return 0
#=================================================================================================
def searchHostIdByName(tempid, name):
    json_request=commons.zapi.do_request("host.get", ({"filter": {'templateids': [tempid], "host":[name]}}))
    hostids = json_request.get("result")
    commons._log("host search results: "+str(hostids))
    for obj in hostids:
            return str(obj['hostid'])
    if "[]" == hostids:
        return 0
    return 0   
#================================================================================================
def searchItemPrototypeId(tempid, name):
    json_request = commons.zapi.do_request('itemprototype.get',({'templateids': [tempid],'search':{'name': name},'output':['itemid']}))
    ids = json_request.get("result")
    commons._log("search results: "+str(ids))
    if len(ids) > 0:
        itemid = ids[0]['itemid']
        commons._log ("item prototype "+name+" exists, item id: "+itemid)
        return itemid            
    else:  
        commons._log("item prototype with name \""+name+"\" doesnot exists.")  
        return 0
#================================================================================================
def searchTriggerPrototypeId(tempid, desc):
    json_request=commons.zapi.do_request("triggerprototype.get",({"search": {"templateids": tempid, "description": desc},"output":"triggerid"}))
    ids = json_request.get("result")
    commons._log("search results: "+str(ids))   
    if len(ids) > 0:
        triggerid = ids[0]['triggerid']
        commons._log ("Trigger Prototype "+desc+" exists, id: "+triggerid)
        return triggerid            
    else:  
        commons._log("Trigger Prototype with name \""+desc+"\" doesnot exists.")  
        return 0
#================================================================================================

