import time, inspect, io, sys, os
import os.path
import json
import datetime
import random
import string
import re
import pyzabbix


import searchlib
import createlib

fullpath = os.path.realpath(__file__)
path, filename = os.path.split(fullpath)
curdir = path
confdir = curdir.replace("lib", "conf")
logdir = curdir.replace("lib", "log")
#=================================================================================================
def initialize():
    global credfilepath
    global conffilepath
    global logfilepath
    global dictionaryfilepath
        
    global creddata
    global reqdata
    global dictdata

    platform = sys.platform
    credfilename = "credentials.json" #credentials.json should be also placed here, contains data - zabbix url, user name, password
    logfilename = "zabbixauto_"+getTimeStamp()+".log"
    dictionaryfilename = "dictionary.json"
    # expecting configuration json file name as commandline arguments 
    # which should be present under your <project_folder>/conf/<conf_file_name>
    # example: python3 "C:\Users\x0134114\OneDrive - Applied Materials\Desktop\Projects\Python_Zabbiz\src\CreateMonitor.py" "requirements.json"
    if len(sys.argv) < 2:
        raise ValueError('Please provide configuratoin details file name as command line arguments.')
    conffilename = sys.argv[1]
    if platform.find("win") != -1:
        credfilename = "credentials_local.json"
        credfilepath = confdir + "\\" + credfilename
        conffilepath = confdir + "\\"+conffilename
        logfilepath = logdir + "\\" + logfilename
        dictionaryfilepath = confdir + "\\"+dictionaryfilename
    else:
        credfilepath = confdir+"/"+credfilename
        conffilepath = confdir+"/"+conffilename
        logfilepath = logdir + "/" + logfilename
        dictionaryfilepath = confdir + "/"+dictionaryfilename
    createLogFile()
    _log("execution platform: "+platform)
    _log("project path: "+curdir.replace("lib", ""))
    _log("commons lib path: "+curdir)
    _log("log file path: "+logfilepath)
    _log("credentials json file path: "+credfilepath)
    _log("configuration json file file path: "+conffilepath)
    _log("dictionary json file path: "+dictionaryfilepath)

#************loading json files************
    f = open(credfilepath)
    creddata = json.load(f)
#-----------------------------------------
    try:
        conf =  open(conffilepath)
        reqdata = json.load(conf)
    except(FileNotFoundError):
        _log("configuration file \""+conffilename+"\" not exists in \""+confdir+"\", Please provide correct file name.")
        sys.exit()
#-----------------------------------------
    f = open(dictionaryfilepath)
    dictdata = json.load(f)

    loginZabbix()
#================================================================================================
def createLogFile():
    writer = open(logfilepath, 'a+')
    _log("log file path: "+logfilepath)
#=================================================================================================
def loginZabbix():
    _log("zabbix url: "+creddata['url'])
    _log("zabbix user: "+creddata['user_name'])
    from pyzabbix import ZabbixAPI
    global zapi
    zapi = ZabbixAPI(creddata['url'])
    lout=zapi.login(creddata['user_name'], creddata['password'])
    if lout == None :
        _log("Connected to Zabbix API Version %s" % zapi.api_version())
    else:
        _log("failed to connect Zabbix...")
 #=================================================================================================   
def getTimeStamp():
    timestamp = datetime.datetime.fromtimestamp(time.time()).strftime('%Y-%m-%d-%H%M%S')
    return timestamp
#=================================================================================================
def _log(Statement):
    Statement = str(Statement)
    caller = inspect.stack()[1][1]
    callerFunction = inspect.stack()[1][3]
    secs = time.time()
    timestamp = datetime.datetime.fromtimestamp(secs).strftime('%Y-%m-%d %H:%M:%S')
    lw = open(logfilepath,"a+")
    print(Statement)
    lw.write(os.path.basename(caller)+" >> "+callerFunction+" >> "+timestamp+" >> "+Statement+"\n")
    lw.close()
#=================================================================================================
def getRandomString(length):
    result = ''.join((random.choice(string.ascii_uppercase) for x in range(int(length)))) # run the loop until the define length  
    result = result.lower()
    _log("The randomly generated string is: " + result) # print the random data  
    return result
#=================================================================================================
#=================================================================================================
#=========================================PREPARE========================================================
#=========================================PREPARE========================================================
#=========================================PREPARE========================================================
#=========================================PREPARE========================================================
#=================================================================================================
#=================================================================================================
def prepareApplications(templateId, jsonObj):
    application = "\"applications\":["
    for app in jsonObj:
        appid = searchlib.searchApplicationId(templateId, app)
        if appid == 0:
            appid = createlib.createApplication(templateId, app)
        application = application + "\"" +appid+ "\","
    application = application[:-1] + "]"
    return application
#================================================================================================
def prepareHeaders(jsonObj):
    headers = "\"headers\":{"
    for hdr in jsonObj:
        headers = headers + "\"" +hdr +"\":\""+jsonObj[hdr]+"\","
    headers = headers[:-1] + "}"
    return headers
#================================================================================================
def preparePreprocessing(jsonObj):
    prep = "\"preprocessing\":["
    error_handler_found = "false"
    for list in jsonObj:
        prep = prep +"{"
        for j in list:
            if j == "error_handler":
                error_handler_found = "true"
            value = list[j]
            if "type" == j:
                value = dictdata[value]
            prep = prep + "\""+j+"\":\""+value+"\","
        if error_handler_found != "true":
            prep = prep + "\"error_handler\":\"0\",\"error_handler_params\":\"\","
        prep = prep[:-1] + "},"
    prep = prep[:-1] + "]"
    return prep
#=================================================================================================
def prepareQueryFields(jsonObj):
    qfs = "\"query_fields\":["
    for list in jsonObj:
        qfs = qfs +"{"
        for j in list:
            qfs = qfs + "\""+j+"\":\""+list[j]+"\","
        qfs = qfs[:-1] + "},"
    qfs = qfs[:-1] + "]"
    return qfs
#=================================================================================================
def prepareLLDFilers(jsonObj):
    print("***prepareLLDFilers")
    rawdata = json.dumps(jsonObj)
    rawdata = "\"filter\":" + rawdata
    return rawdata
#=================================================================================================
def prepareLLDMacro(jsonObj):
    print("***prepareLLDMacro")
    rawdata = json.dumps(jsonObj)
    rawdata = "\"lld_macro_paths\":" + rawdata
    return rawdata
#=================================================================================================
def prepareTriggerTags(jsonObj):
    print("***prepareTriggerTags")
    rawdata = json.dumps(jsonObj)
    rawdata = "\"tags\":" + rawdata
    return rawdata
#=================================================================================================
def prepareTriggerDependencies(templateid, jsonObj):
    print("***prepareTriggerDependencies")
    rawdata = json.dumps(jsonObj)

    prep = "\"dependencies\":["
    for list in jsonObj:
        prep = prep +"{"
        for j in list:
            tid = ""
            if "triggerid" == j:
                tid = searchlib.searchTriggerId(templateid, list[j] )
            prep = prep + "\"triggerid\":\""+str(tid)+"\","
        prep = prep[:-1] + "},"
    prep = prep[:-1] + "]"
    return prep
#=================================================================================================
def prepareTriggerPrototypeDependencies(templateid, jsonObj):
    print("***prepareTriggerPrototypeDependencies")
    rawdata = json.dumps(jsonObj)

    prep = "\"dependencies\":["
    for list in jsonObj:
        prep = prep +"{"
        for j in list:
            tid = ""
            if "triggerid" == j:
                tid = searchlib.searchTriggerPrototypeId(templateid, list[j] )
            prep = prep + "\"triggerid\":\""+str(tid)+"\","
        prep = prep[:-1] + "},"
    prep = prep[:-1] + "]"
    return prep
#=================================================================================================
def prepareGroups(jsonObj):
    print("***prepareGroups")
    groups = "\"groups\":{"
    for gp in jsonObj:
        gpid = searchlib.searchGroupId(gp)
        groups = groups + "\"groupid\": \"" +gpid+ "\","
    groups = groups[:-1] + "}"
    return groups
#=================================================================================================


