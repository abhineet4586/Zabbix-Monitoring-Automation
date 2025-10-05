import json
import sys
import os
import pyzabbix
import re
import librarypath
sys.path.insert(0, f"{librarypath.getLibPath()}")
import commons
import searchlib
import createlib
import updatelib
import deletelib

commons.initialize()
#=================================================================================================
def main():
    ind = 0
    if "create" in commons.reqdata:
        for create in commons.reqdata['create']:
            ind = ind +1
            commons._log("*************************************START: Json create iteration: "+str(ind)+"*************************************")
            templateId = ""
            templateName = ""
            description = "Template for PDC Complex Counter Automation"
            groups = ""
            if "template" in create:
                for t in create['template']:
                    templateName = create['template'][t]
                    commons._log(t + ": template name: "+templateName)
                    templateId = searchlib.searchTemplateId(templateName)
                   
                    if templateId == 0: #if template not exists then create new
                        commons._log("create new template: "+templateName)
                        # adding host -- mandatory technical name
                        reqstr = "{\"host\":\"" + templateName + "\","   
                        # adding name
                        reqstr = reqstr + "\"name\":\""+templateName+"\","
                        if 'description' in create['template']:
                            description = create['template']['description']
                            reqstr = reqstr + "\"description\":\""+description+"\","
                        if 'groups' in create['template']:
                            groups = create['template']['groups']
                            groupIds = commons.prepareGroups(groups)
                            commons._log("groups: "+ str(groupIds))
                            reqstr = reqstr + str(groupIds) + ","
                        reqstr = reqstr[:-1]+"}"
                        commons._log("final request string: \n"+reqstr)
                        try:
                            json_request = commons.zapi.do_request('template.create', (json.loads(reqstr)))
                            templateids = json_request.get("result")
                            templateId = templateids['templateids'][0]
                            commons._log("template '"+templateName+"' created succesfully. id: " +templateId)
                        except pyzabbix.ZabbixAPIException as e: 
                                commons._log("ZabbixAPIException: "+str(e))
                    break
    #**********************START: Create Items******************************************
            print("**********************STRT: Create Items*************************************************")
            st = "item"
            if st in create:
                i = 0
                reqstr = "{\"hostid\":\"" + str(templateId) + "\","
                name1=""
                key=""
                delay_found = ""
                for it in create[''+st+'']:
                    i = i+1
                    if it == "name":
                        name1 = create[''+st+''][it]
                    if it == "key_":
                        key = create[''+st+''][it]
                    if it == "delay":
                        delay_found = "true"

                    application=""
                    headers=""
                    prep=""
                    qfs=""
                    if it == "applications":
                        application = commons.prepareApplications(templateId, create[''+st+''][it])
                        commons._log(str(i) + " "+ application)
                        reqstr = reqstr + application + ","
                    elif it == "headers":
                        headers = commons.prepareHeaders(create[''+st+''][it])
                        commons._log(str(i) + " "+ headers)
                        reqstr = reqstr + headers + ","
                    elif it == "preprocessing":
                        prep = commons.preparePreprocessing(create[''+st+''][it])
                        commons._log(str(i) + " "+ prep)
                        reqstr = reqstr + prep + ","
                    elif it == "query_fields":
                        qfs = commons.prepareQueryFields(create[''+st+''][it])
                        commons._log(str(i) + " "+ qfs)
                        reqstr = reqstr + qfs + ","
                    elif it == "master_itemid":
                        masteritem = create[''+st+''][it]
                        masteritemid = searchlib.searchItemId(templateId, masteritem)
                        commons._log(str(i) + "master_itemid:"+str(masteritemid)+"")
                        reqstr = reqstr + "\"master_itemid\":\""+str(masteritemid)+"\","
                    elif it == "hostid":
                        hostname = update[''+st+''][it]
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        commons._log(str(i) + "hostid:"+str(hostid)+"")
                        reqstr = reqstr + "\"hostid\":\""+str(hostid)+"\","
                    elif("type" == it or "value_type" == it):
                        itvalue = create[''+st+''][it]
                        itvalue = commons.dictdata[itvalue]
                        commons._log(str(i) + " "+ it+ "=" +str(itvalue))
                        reqstr = reqstr + "\""+ it + "\":\"" + itvalue + "\","
                    else:
                        itvalue = create[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +itvalue)
                        reqstr = reqstr + "\""+ it + "\":\"" + itvalue + "\","
                #-----------------adding default value: delay---------------------   
                if delay_found != "true":
                    reqstr = reqstr + "\"delay\":\"60s\","
                reqstr = reqstr[:-1]+"}"
                commons._log("final request string: \n"+reqstr)
                try:
                    json_request = commons.zapi.do_request('item.create', (json.loads(reqstr)))
                    itemids = json_request.get("result")
                    itemid = itemids['itemids'][0]
                    commons._log("item '"+name1+"' created succesfully. id: " +itemid)
                except pyzabbix.ZabbixAPIException as e: 
                    st1 = "Item with key \""+key+"\" already exists on \""+templateName+"\""#('Error -32602: Invalid params., Item with key "clickhouse.dictionaries" already exists on "Test".', -32602)
                    st2 = "Incorrect arguments passed to function."#('Error -32602: Invalid params., Incorrect arguments passed to function.', -32602)
                    if str(e).find(st1) != -1:
                        commons._log("an item with key '"+key+"' already exists")#TODO get item id and print
                    elif( str(e).find(st2)) !=-1:
                        commons._log("ZabbixAPIException: "+str(e))
                    else:
                        commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: Create Items*************************************************")
    #**********************END: Create Items******************************************

            ruleId = ""
    #**********************STRT: Create LLD**************************************
            print("**********************STRT: Create LLD**********************")
            st = "lld"
            if st in create:
                i = 0
                reqstr = "{\"hostid\":\"" + templateId + "\","
                name1=""
                key=""
                delay_found = ""
                for it in create[''+st+'']:
                    i = i+1
                    if it == "name":
                        name1 = create[''+st+''][it]
                    if it == "key_":
                        key = create[''+st+''][it]
                    if it == "delay":
                        delay_found = "true"
                    
                    application=""
                    headers=""
                    prep=""
                    qfs=""
                    if it == "applications":
                        application = commons.prepareApplications(templateId, create[''+st+''][it])
                        commons._log(str(i) + " "+ application)
                        reqstr = reqstr + application + ","
                    elif it == "headers":
                        headers = commons.prepareHeaders(create[''+st+''][it])
                        commons._log(str(i) + " "+ headers)
                        reqstr = reqstr + headers + ","
                    elif it == "preprocessing":
                        prep = commons.preparePreprocessing(create[''+st+''][it])
                        commons._log(str(i) + " "+ prep)
                        reqstr = reqstr + prep + ","
                    elif it == "query_fields":
                        qfs = commons.prepareQueryFields(create[''+st+''][it])
                        commons._log(str(i) + " "+ qfs)
                        reqstr = reqstr + qfs + ","
                    elif it == "master_itemid":
                        masteritem = create[''+st+''][it]
                        masteritemid = searchlib.searchItemId(templateId, masteritem)
                        commons._log(str(i) + "master_itemid:"+str(masteritemid)+"")
                        reqstr = reqstr + "\"master_itemid\":\""+str(masteritemid)+"\","
                    elif it == "overrides":
                        commons._log("skip overrides :)")
                        continue #skiping the logic as Avinasha told that we dont have requirements for this.
                    elif it == "filter":
                        fltr = commons.prepareLLDFilers(create[''+st+''][it])
                        commons._log(str(i) + " "+ fltr)
                        reqstr = reqstr + fltr + ","
                    elif it == "lld_macro_paths":
                        mp = commons.prepareLLDMacro(create[''+st+''][it])
                        commons._log(str(i) + " "+ mp)
                        reqstr = reqstr + mp + ","
                    elif it == "hostid":
                        hostname = update[''+st+''][it]
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        commons._log(str(i) + "hostid:"+str(hostid)+"")
                        reqstr = reqstr + "\"hostid\":\""+str(hostid)+"\","
                    elif("type" == it or "value_type" == it):
                        val = create[''+st+''][it]
                        val = commons.dictdata[val]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                    else:
                        val = create[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                #-----------------adding default value: delay---------------------       
                if delay_found != "true":
                    reqstr = reqstr + "\"delay\":\"60s\","
                
                reqstr = reqstr[:-1]+"}"
                commons._log("final request string: \n"+reqstr)
                try:
                    json_request = commons.zapi.do_request('discoveryrule.create', (json.loads(reqstr)))
                    ids = json_request.get("result")
                    ruleId = ids['itemids'][0]
                    commons._log("discovery rule \""+name1+"\" created succesfully. id: " +ruleId)
                except pyzabbix.ZabbixAPIException as e: 
                    commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: Create LLD**********************")
    #**********************STRT: Create LLD**************************************
    #**********************STRT: Create Item Prototype**************************************
            print("**********************STRT: Create Item Prototype**********************")
            st = "item_prototype"
            if st in create:
                i = 0
                reqstr = "{\"hostid\":\"" + templateId + "\","
                name1=""
                key=""
                delay_found = ""
                for it in create[''+st+'']:
                    i = i+1
                    if it == "name":
                        name1 = create[''+st+''][it]
                    if it == "key_":
                        key = create[''+st+''][it]
                    if it == "delay":
                        delay_found = "true"
                    
                    application=""
                    headers=""
                    prep=""
                    qfs=""
                    if it == "applications":
                        application = commons.prepareApplications(templateId, create[''+st+''][it])
                        commons._log(str(i) + " "+ application)
                        reqstr = reqstr + application + ","
                    elif it == "headers":
                        headers = commons.prepareHeaders(create[''+st+''][it])
                        commons._log(str(i) + " "+ headers)
                        reqstr = reqstr + headers + ","
                    elif it == "preprocessing":
                        prep = commons.preparePreprocessing(create[''+st+''][it])
                        commons._log(str(i) + " "+ prep)
                        reqstr = reqstr + prep + ","
                    elif it == "query_fields":
                        qfs = commons.prepareQueryFields(create[''+st+''][it])
                        commons._log(str(i) + " "+ qfs)
                        reqstr = reqstr + qfs + ","
                    elif it == "master_itemid":
                        masteritem = create[''+st+''][it]
                        masteritemid = searchlib.searchItemId(templateId, masteritem)
                        commons._log(str(i) + "master_itemid:"+str(masteritemid)+"")
                        reqstr = reqstr + "\"master_itemid\":\""+str(masteritemid)+"\","
                    elif it == "ruleid":
                        ruleId = create[''+st+''][it]
                        ruleId = searchlib.searchRuleId(templateId, ruleId)
                        commons._log(str(i) + "ruleid:"+str(ruleId)+"")
                        reqstr = reqstr + "\"ruleid\":\""+str(ruleId)+"\","
                    elif it == "hostid":
                        hostname = update[''+st+''][it]
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        commons._log(str(i) + "hostid:"+str(hostid)+"")
                        reqstr = reqstr + "\"hostid\":\""+str(hostid)+"\","
                    elif("type" == it or "value_type" == it):
                        val = create[''+st+''][it]
                        val = commons.dictdata[val]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                    else:
                        val = create[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                #-----------------adding default value: delay---------------------       
                if delay_found != "true":
                    reqstr = reqstr + "\"delay\":\"60s\","
                reqstr = reqstr[:-1]+"}"
                commons._log("final request string: \n"+reqstr)
                try:
                    json_request = commons.zapi.do_request('itemprototype.create', (json.loads(reqstr)))
                    ids = json_request.get("result")
                    id = ids['itemids'][0]
                    commons._log("item prototype '"+name1+"' created succesfully. id: " +id)
                except pyzabbix.ZabbixAPIException as e: 
                    commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: Create Item Prototype**********************")
    #**********************END: Create Item Prototype**************************************

    #**********************STRT: Create Trigger**************************************
            print("**********************STRT: Create Trigger**********************")
            st = "trigger"
            if st in create:
                tr = "["
                i = 0
                name1 = ""
                for obj in create[''+st+'']:
                    i = i+1
                    commons._log("\ncreating trigger "+str(i))
                    tr = tr +"{"
                    for j in obj:
                        #----------------------write trigger logic here-------------------
                        if j == "description":
                            name1 = obj[j]

                        if j == "tags":
                            tags = commons.prepareTriggerTags(obj[j])
                            commons._log("trigger tags: "+tags)
                            tr = tr + tags + ","
                        elif  j == "dependencies":
                            dep = ""
                            dep = commons.prepareTriggerDependencies(templateId, obj[j])
                            commons._log("trigger dependencies: "+dep)
                            tr = tr + dep + ","
                        else:
                            value = ""
                            value = obj[j]
                            commons._log(j+": "+value)
                            tr = tr + "\""+ j + "\":\"" + value + "\","   
                        #----------------------write trigger logic here-------------------
                    tr = tr[:-1] + "},"
                tr = tr[:-1] + "]"
                commons._log("final request string: \n"+tr)
                try:
                    json_request = commons.zapi.do_request('trigger.create', json.loads(tr))
                    ids = json_request.get("result")
                    for id in ids['triggerids']:
                        commons._log("trigger \""+name1+"\" created succesfully, trigger id: " +id)
                except pyzabbix.ZabbixAPIException as e: 
                    #ZabbixAPIException: ('Error -32602: Invalid params., Trigger "system CPU utilization check" already exists on "Test".', -32602)
                    if( str(e).find("already exists")) !=-1:
                        commons._log("ZabbixAPIException: "+str(e))
                    else:
                        commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: Create Trigger**********************")
    #**********************END: Create Trigger**************************************

    #**********************STRT: Create Trigger**************************************
            print("**********************STRT: Create Trigger Prototype**********************")
            st = "trigger_prototype"
            if st in create:
                tr = "["
                i = 0
                name1 = ""
                for obj in create[''+st+'']:
                    i = i+1
                    commons._log("\ncreating trigger prototype "+str(i))
                    tr = tr +"{"
                    for j in obj:
                        #----------------------write trigger prototype logic here-------------------
                        if j == "description":
                            name1 = obj[j]

                        if j == "tags":
                            tags = commons.prepareTriggerTags(obj[j])
                            commons._log("trigger proptotype tags: "+tags)
                            tr = tr + tags + ","
                        elif  j == "dependencies":
                            dep = ""
                            dep = commons.prepareTriggerPrototypeDependencies(templateId, obj[j])
                            commons._log("trigger dependencies: "+dep)
                            tr = tr + dep + ","
                        else:
                            value = ""
                            value = obj[j]
                            commons._log(j+": "+value)
                            tr = tr + "\""+ j + "\":\"" + value + "\","   
                        #----------------------write trigger prototype logic here-------------------
                    tr = tr[:-1] + "},"
                tr = tr[:-1] + "]"
                commons._log("final request string: \n"+tr)
                try:
                    json_request = commons.zapi.do_request('triggerprototype.create', json.loads(tr))
                    ids = json_request.get("result")
                    for id in ids['triggerids']:
                        commons._log("trigger prototype \""+name1+"\" created succesfully, trigger prototype id: " +id)
                except pyzabbix.ZabbixAPIException as e: 
                    #ZabbixAPIException: ('Error -32602: Invalid params., Trigger prototype "system CPU utilization check" already exists on "Test".', -32602)
                    if( str(e).find("already exists")) !=-1:
                        commons._log("ZabbixAPIException: "+str(e))
                    else:
                        commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: Create Trigger Prototype**********************")
    #**********************END: Create Trigger Prototype**************************************

    #**********************STRT: Create User Macros**************************************
            print("**********************STRT: Create User Macros**********************")
            st = "user_macro"
            if st in create:
                i = 0
                for obj in create[''+st+'']:
                    i = i+1
                    commons._log("*****create user macro: "+str(i)+"*****")
                    if 'host_name' in obj:
                        commons._log("create host macro")
                        hostname = obj['host_name']
                        commons._log("host_name: "+hostname+", macro: "+obj['macro']+", value: "+obj['value'])
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        macroid = createlib.createHostMacro(hostid, obj['macro'], obj['value'])
                        if macroid == 0:
                            commons._log("failed to create macro, see the above error")
                        else: 
                            commons._log("host macro created succesfully, id: "+macroid)
                    else:
                        commons._log("create template macro")
                        commons._log("template macro: "+obj['macro']+", value: "+obj['value'])
                        macroid = createlib.createHostMacro(templateId, obj['macro'], obj['value'])
                        if macroid == 0:
                            commons._log("failed to create macro, see the above error")
                        else: 
                            commons._log("template macro created succesfully, id: "+macroid)
            print("**********************END: Create User Macros**********************")
    #**********************END: Create User Macros**************************************
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#==========================================DELETE=================================================
#==========================================DELETE=================================================
#==========================================DELETE=================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
    ind = 0
    if "delete" in commons.reqdata:
        for delete in commons.reqdata['delete']:
            ind = ind +1
            commons._log("*************************************START: Json delete iteration: "+str(ind)+"*************************************")
            templateId = ""
            templateName = ""
            description = "Template for PDC Complex Counter Automation"
            groups = ""
            if "template" in delete:
                for t in delete['template']:
                    templateName = delete['template'][t]
                    commons._log(t + ": template name: "+templateName)
                    templateId = searchlib.searchTemplateId(templateName)
                    break
#**********************START: Delete Item Prototypes******************************************
            print("**********************STRT: Delete Item Prototypes*************************************************")
            st = "item_prototype_list"
            if st in delete:
                deletelib.deleteItemPrototypes(templateId, delete[st])
            print("**********************END: Delete Item Prototypes*************************************************")
#**********************END: Delete Item Prototypes******************************************
#**********************START: Delete Trigger Prototype******************************************
            print("**********************STRT: Delete Trigger Prototype*************************************************")
            st = "trigger_prototype_list"
            if st in delete:
                deletelib.deleteTriggerPrototypes(templateId, delete[st])
            print("**********************END: Delete Trigger Prototype*************************************************")
#**********************END: Delete Trigger Prototype******************************************
#**********************START: Delete Trigger******************************************
            print("**********************STRT: Delete Trigger*************************************************")
            st = "trigger_list"
            if st in delete:
                deletelib.deleteTriggers(templateId, delete[st])
            print("**********************END: Delete Trigger*************************************************")
#**********************END: Delete Trigger ******************************************
#**********************START: Delete LLD******************************************
            print("**********************STRT: Delete LLD*************************************************")
            st = "lld_list"
            if st in delete:
                deletelib.deleteLLDs(templateId, delete[st])
            print("**********************END: Delete LLD*************************************************")
#**********************END: Delete LLD******************************************
#**********************START: Delete Items******************************************
            print("**********************STRT: Delete Items*************************************************")
            st = "item_list"
            if st in delete:
                deletelib.deleteItems(templateId, delete[st])
            print("**********************END: Delete Items*************************************************")
#**********************END: Delete Items******************************************
#**********************STRT: Delete User Macros**************************************
        print("**********************STRT: Delete User Macros**********************")
        st = "user_macro_list"
        if st in delete:
            i = 0
            for obj in delete[''+st+'']:
                i = i+1
                commons._log("*****delete user macro: "+str(i)+"*****")
                if 'host_name' in obj:
                    commons._log("delete host macro")
                    hostname = obj['host_name']
                    commons._log("host_name: "+hostname+", macro: "+obj['macro'])
                    hostid = searchlib.searchHostIdByName(templateId, hostname)
                    if hostid == 0:
                        commons._log("host_name: "+hostname+", not found.")
                        continue
                    macroid = searchlib.searchUserMacroId(hostid, obj['macro'])
                    if macroid == 0:
                        commons._log("host macro: "+obj['macro']+", not found.")
                        continue
                    macroid = deletelib.deleteHostMacro(macroid)
                    if macroid == 0:
                        commons._log("failed to delete macro, see the above error")
                    else: 
                        commons._log("host macro deleted succesfully, id: "+macroid)
                else:
                    commons._log("delete template macro")
                    commons._log("template macro: "+obj['macro'])
                    macroid = searchlib.searchUserMacroId(templateId, obj['macro'])
                    if macroid == 0:
                        commons._log("template macro: "+obj['macro']+", not found.")
                        continue
                    macroid = deletelib.deleteHostMacro(macroid)
                    if macroid == 0:
                        commons._log("failed to delete macro, see the above error")
                    else: 
                        commons._log("template macro deleted succesfully, id: "+macroid)
        print("**********************END: Delete User Macros**********************")
#**********************END: Delete User Macros**************************************
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#==========================================UPDATE=================================================
#==========================================UPDATE=================================================
#==========================================UPDATE=================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
#=================================================================================================
    ind = 0
    if "update" in commons.reqdata:
        for update in commons.reqdata['update']:
            ind = ind +1
            commons._log("*************************************START: Json update iteration: "+str(ind)+"*************************************")
            templateId = ""
            templateName = ""
            description = "Template for PDC Complex Counter Automation"
            groups = ""
            if "template" in update:
                for t in update['template']:
                    templateName = update['template'][t]
                    commons._log(t + ": template name: "+templateName)
                    templateId = searchlib.searchTemplateId(templateName)
                    break
#**********************START: Update Items******************************************
            print("**********************STRT: Update Items*************************************************")
            st = "item"
            if st in update:
                i = 0
                reqstr = "{\"hostid\":\"" + templateId + "\","
                name1 = update[''+st+'']['name']
                commons._log("updating item: "+name1)
                itemid = searchlib.searchItemId(templateId, name1)
                if itemid != 0:
                    reqstr = reqstr + "\"itemid\":\"" + itemid + "\","
                    commons._log("item: "+name1 + ", item id: "+str(itemid))
                else:
                    commons._log("item \""+name1+"\" not found for update.")
                    continue
                for it in update[''+st+'']:
                    i = i+1
                    application=""
                    headers=""
                    prep=""
                    qfs=""
                    if it == "name":
                        continue
                    elif it == "update_name":
                        itvalue = update[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +str(itvalue))
                        reqstr = reqstr + "\"name\":\"" + itvalue + "\","#updating name parameter
                    elif it == "applications":
                        application = commons.prepareApplications(templateId, update[''+st+''][it])
                        commons._log(str(i) + " "+ application)
                        reqstr = reqstr + application + ","
                    elif it == "headers":
                        headers = commons.prepareHeaders(update[''+st+''][it])
                        commons._log(str(i) + " "+ headers)
                        reqstr = reqstr + headers + ","
                    elif it == "preprocessing":
                        prep = commons.preparePreprocessing(update[''+st+''][it])
                        commons._log(str(i) + " "+ prep)
                        reqstr = reqstr + prep + ","
                    elif it == "query_fields":
                        qfs = commons.prepareQueryFields(update[''+st+''][it])
                        commons._log(str(i) + " "+ qfs)
                        reqstr = reqstr + qfs + ","
                    elif it == "master_itemid":
                        masteritem = update[''+st+''][it]
                        masteritemid = searchlib.searchItemId(templateId, masteritem)
                        commons._log(str(i) + "master_itemid:"+str(masteritemid)+"")
                        reqstr = reqstr + "\"master_itemid\":\""+str(masteritemid)+"\","
                    elif it == "hostid":
                        hostname = update[''+st+''][it]
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        commons._log(str(i) + "hostid:"+str(hostid)+"")
                        reqstr = reqstr + "\"hostid\":\""+str(hostid)+"\","
                    elif("type" == it or "value_type" == it):
                        itvalue = update[''+st+''][it]
                        itvalue = commons.dictdata[itvalue]
                        commons._log(str(i) + " "+ it+ "=" +str(itvalue))
                        reqstr = reqstr + "\""+ it + "\":\"" + itvalue + "\","
                    else:
                        itvalue = update[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +itvalue)
                        reqstr = reqstr + "\""+ it + "\":\"" + itvalue + "\","
                reqstr = reqstr[:-1]+"}"
                commons._log("final request string: \n"+reqstr)
                try:
                    json_request = commons.zapi.do_request('item.update', (json.loads(reqstr)))
                    itemids = json_request.get("result")
                    itemid = itemids['itemids'][0]
                    commons._log("item '"+name1+"' updated succesfully. id: " +itemid)
                except pyzabbix.ZabbixAPIException as e: 
                    commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: Update Items*************************************************")
    #**********************END: Update Items******************************************
            ruleId = ""
    #**********************STRT: update LLD**************************************
            print("**********************STRT: update LLD**********************")
            st = "lld"
            if st in update:
                i = 0
                reqstr = "{\"hostid\":\"" + templateId + "\","
                name1 = update[''+st+'']['name']
                commons._log("updating LLD: "+name1)
                id = searchlib.searchRuleId(templateId, name1)
                if id != 0:
                    reqstr = reqstr + "\"itemid\":\"" + id + "\","
                    commons._log("LLD: "+name1 + ", LLD id: "+str(id))
                else:
                    commons._log("LLD \""+name1+"\" not found for update.")
                    continue
                for it in update[''+st+'']:
                    i = i+1
                    application=""
                    headers=""
                    prep=""
                    qfs=""
                    if it == "name":
                        continue
                    elif it == "update_name":
                        itvalue = update[''+st+''][it]
                        commons._log(str(i) + " "+ it + "=" +str(itvalue))
                        reqstr = reqstr + "\"name\":\"" + itvalue + "\","#updating name parameter
                    elif it == "applications":
                        application = commons.prepareApplications(templateId, update[''+st+''][it])
                        commons._log(str(i) + " "+ application)
                        reqstr = reqstr + application + ","
                    elif it == "headers":
                        headers = commons.prepareHeaders(update[''+st+''][it])
                        commons._log(str(i) + " "+ headers)
                        reqstr = reqstr + headers + ","
                    elif it == "preprocessing":
                        prep = commons.preparePreprocessing(update[''+st+''][it])
                        commons._log(str(i) + " "+ prep)
                        reqstr = reqstr + prep + ","
                    elif it == "query_fields":
                        qfs = commons.prepareQueryFields(update[''+st+''][it])
                        commons._log(str(i) + " "+ qfs)
                        reqstr = reqstr + qfs + ","
                    elif it == "master_itemid":
                        masteritem = update[''+st+''][it]
                        masteritemid = searchlib.searchItemId(templateId, masteritem)
                        commons._log(str(i) + "master_itemid:"+str(masteritemid)+"")
                        reqstr = reqstr + "\"master_itemid\":\""+str(masteritemid)+"\","
                    elif it == "overrides":
                        commons._log("skip overrides :)")
                        continue #skiping the logic as Avinasha told that we dont have requirements for this.
                    elif it == "filter":
                        fltr = commons.prepareLLDFilers(update[''+st+''][it])
                        commons._log(str(i) + " "+ fltr)
                        reqstr = reqstr + fltr + ","
                    elif it == "lld_macro_paths":
                        mp = commons.prepareLLDMacro(update[''+st+''][it])
                        commons._log(str(i) + " "+ mp)
                        reqstr = reqstr + mp + ","
                    elif it == "hostid":
                        hostname = update[''+st+''][it]
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        commons._log(str(i) + "hostid:"+str(hostid)+"")
                        reqstr = reqstr + "\"hostid\":\""+str(hostid)+"\","
                    elif("type" == it or "value_type" == it):
                        val = update[''+st+''][it]
                        val = commons.dictdata[val]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                    else:
                        val = update[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                reqstr = reqstr[:-1]+"}"
                commons._log("final request string: \n"+reqstr)
                try:
                    json_request = commons.zapi.do_request('discoveryrule.update', (json.loads(reqstr)))
                    ids = json_request.get("result")
                    ruleId = ids['itemids'][0]
                    commons._log("discovery rule \""+name1+"\" updated succesfully. id: " +ruleId)
                except pyzabbix.ZabbixAPIException as e: 
                    commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: update LLD**********************")
    #**********************STRT: update LLD**************************************
    #**********************STRT: update Item Prototype**************************************
            print("**********************STRT: update Item Prototype**********************")
            st = "item_prototype"
            if st in update:
                i = 0
                reqstr = "{\"hostid\":\"" + templateId + "\","
                name1 = update[''+st+'']['name']
                commons._log("updating Item Prototype: "+name1)
                id = searchlib.searchItemPrototypeId(templateId, name1)
                if id != 0:
                    reqstr = reqstr + "\"itemid\":\"" + id + "\","
                    commons._log("Item Prototype: "+name1 + ", Item Prototype id: "+str(id))
                else:
                    commons._log("Item Prototype \""+name1+"\" not found for update.")
                    continue
                for it in update[''+st+'']:
                    i = i+1
                    application=""
                    headers=""
                    prep=""
                    qfs=""
                    if it == "name":
                        continue
                    elif it == "update_name":
                        itvalue = update[''+st+''][it]
                        commons._log(str(i) + " "+ it + "=" +str(itvalue))
                        reqstr = reqstr + "\"name\":\"" + itvalue + "\","#updating name parameter
                    elif it == "applications":
                        application = commons.prepareApplications(templateId, update[''+st+''][it])
                        commons._log(str(i) + " "+ application)
                        reqstr = reqstr + application + ","
                    elif it == "headers":
                        headers = commons.prepareHeaders(update[''+st+''][it])
                        commons._log(str(i) + " "+ headers)
                        reqstr = reqstr + headers + ","
                    elif it == "preprocessing":
                        prep = commons.preparePreprocessing(update[''+st+''][it])
                        commons._log(str(i) + " "+ prep)
                        reqstr = reqstr + prep + ","
                    elif it == "query_fields":
                        qfs = commons.prepareQueryFields(update[''+st+''][it])
                        commons._log(str(i) + " "+ qfs)
                        reqstr = reqstr + qfs + ","
                    elif it == "master_itemid":
                        masteritem = update[''+st+''][it]
                        masteritemid = searchlib.searchItemId(templateId, masteritem)
                        commons._log(str(i) + "master_itemid:"+str(masteritemid)+"")
                        reqstr = reqstr + "\"master_itemid\":\""+str(masteritemid)+"\","
                    elif it == "ruleid":
                        ruleId = update[''+st+''][it]
                        ruleId = searchlib.searchRuleId(templateId, ruleId)
                        commons._log(str(i) + "ruleid:"+str(ruleId)+"")
                        reqstr = reqstr + "\"ruleid\":\""+str(ruleId)+"\","
                    elif it == "hostid":
                        hostname = update[''+st+''][it]
                        hostid = searchlib.searchHostIdByName(templateId, hostname)
                        commons._log(str(i) + "hostid:"+str(hostid)+"")
                        reqstr = reqstr + "\"hostid\":\""+str(hostid)+"\","
                    elif("type" == it or "value_type" == it):
                        val = update[''+st+''][it]
                        val = commons.dictdata[val]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                    else:
                        val = update[''+st+''][it]
                        commons._log(str(i) + " "+ it+ "=" +val)
                        reqstr = reqstr + "\""+ it + "\":\"" + val + "\","
                reqstr = reqstr[:-1]+"}"
                commons._log("final request string: \n"+reqstr)
                try:
                    json_request = commons.zapi.do_request('itemprototype.update', (json.loads(reqstr)))
                    ids = json_request.get("result")
                    id = ids['itemids'][0]
                    commons._log("item prototype '"+name1+"' updated succesfully. id: " +id)
                except pyzabbix.ZabbixAPIException as e:
                    commons._log("ZabbixAPIException: "+str(e))
            print("**********************END: update Item Prototype**********************")
    #**********************END: update Item Prototype**************************************

    #**********************STRT: update Trigger**************************************
            print("**********************STRT: update Trigger**********************")
            st = "trigger"
            if st in update:
                tr = "["
                i = 0
                name1 = ""
                for obj in update[''+st+'']:
                    i = i+1
                    commons._log("updating trigger "+str(i))
                    tr = tr +"{"
                    name1 = obj['description']
                    trid = searchlib.searchTriggerId(templateId, name1) 
                    if trid != 0:
                         tr = tr + "\"triggerid\":\"" + trid + "\","
                         commons._log("trigger: "+name1 + ", triggerid: "+str(trid))
                    else:
                        commons._log("trigger \""+name1+"\" not found for update.")
                        continue
                   
                    for j in obj:
                        if j == 'description':
                            continue
                        if j == "update_description":
                            commons._log("trigger old name: "+name1 + ", trigger new name: "+obj[j])
                            tr = tr + "\"description\":\"" + obj[j] + "\","
                        elif j == "tags":
                            tags = commons.prepareTriggerTags(obj[j])
                            commons._log("trigger tags: "+tags)
                            tr = tr + tags + ","
                        elif  j == "dependencies":
                            dep = ""
                            dep = commons.prepareTriggerDependencies(templateId, obj[j])
                            commons._log("trigger dependencies: "+dep)
                            tr = tr + dep + ","
                        else:
                            value = ""
                            value = obj[j]
                            commons._log(j+": "+value)
                            tr = tr + "\""+ j + "\":\"" + value + "\","
                        #----------------------write trigger logic here-------------------
                    tr = tr[:-1] + "},"
                tr = tr[:-1] + "]"
                commons._log("final request string: \n"+tr)
                if tr != "[]":
                    try:
                        json_request = commons.zapi.do_request('trigger.update', json.loads(tr))
                        ids = json_request.get("result")
                        for id in ids['triggerids']:
                            commons._log("trigger \""+name1+"\" updated succesfully, trigger id: " +id)
                    except pyzabbix.ZabbixAPIException as e: 
                        commons._log("ZabbixAPIException: "+str(e))
                else:
                    commons._log("no trigger for update :)")
            print("**********************END: update Trigger**********************")
    #**********************END: update Trigger**************************************


    #**********************STRT: update Trigger Prototype**************************************
            print("**********************STRT: update Trigger Prototype**********************")
            st = "trigger_prototype"
            if st in update:
                tr = "["
                i = 0
                name1 = ""
                for obj in update[''+st+'']:
                    i = i+1
                    commons._log("updating trigger prototype "+str(i))
                    tr = tr +"{"
                    name1 = obj['description']
                    trid = searchlib.searchTriggerPrototypeId(templateId, name1)
                    if trid != 0:
                         tr = tr + "\"triggerid\":\"" + trid + "\","
                         commons._log("trigger prototype: "+name1 + ", trigger prototype id: "+str(trid))
                    else:
                        commons._log("trigger prototype \""+name1+"\" not found for update.")
                        continue
                    
                    for j in obj:
                        if j == 'description':
                            continue
                        if j == "update_description":
                            commons._log("trigger prototype old name: "+name1 + ", trigger prototype new name: "+obj[j])
                            tr = tr + "\"description\":\"" + obj[j] + "\","
                        elif j == "tags":
                            tags = commons.prepareTriggerTags(obj[j])
                            commons._log("trigger prototype tags: "+tags)
                            tr = tr + tags + ","
                        elif  j == "dependencies":
                            dep = ""
                            dep = commons.prepareTriggerPrototypeDependencies(templateId, obj[j])
                            commons._log("trigger prototype dependencies: "+dep)
                            tr = tr + dep + ","
                        else:
                            value = ""
                            value = obj[j]
                            commons._log(j+": "+value)
                            tr = tr + "\""+ j + "\":\"" + value + "\","
                        #----------------------write trigger logic here-------------------
                    tr = tr[:-1] + "},"
                tr = tr[:-1] + "]"
                commons._log("final request string: \n"+tr)
                if tr != "[]":
                    try:
                        json_request = commons.zapi.do_request('triggerprototype.update', json.loads(tr))
                        ids = json_request.get("result")
                        for id in ids['triggerids']:
                            commons._log("trigger prototype \""+name1+"\" updated succesfully, trigger id: " +id)
                    except pyzabbix.ZabbixAPIException as e: 
                        commons._log("ZabbixAPIException: "+str(e))
                else:
                    commons._log("no trigger prototype for update :)")
            print("**********************END: update Trigger prototype**********************")
    #**********************END: update Trigger prototype**************************************

#**********************STRT: update User Macros**************************************
        print("**********************STRT: update User Macros**********************")
        st = "user_macro"
        if st in update:
            i = 0
            for obj in update[''+st+'']:
                i = i+1
                commons._log("*****update user macro: "+str(i)+"*****")
                if 'host_name' in obj:
                    commons._log("update host macro")
                    hostname = obj['host_name']
                    commons._log("host_name: "+hostname+", macro: "+obj['macro'] +", value: "+obj['value'])
                    hostid = searchlib.searchHostIdByName(templateId, hostname)
                    if hostid == 0:
                        commons._log("host_name: "+hostname+", not found.")
                        continue
                    macroid = searchlib.searchUserMacroId(hostid, obj['macro'])
                    if macroid == 0:
                        commons._log("host macro: "+obj['macro']+", not found.")
                        continue
                    macroid = updatelib.updateHostMacro(macroid, obj['value'])
                    if macroid == 0:
                        commons._log("failed to update macro, see the above error")
                    else: 
                        commons._log("host macro updated succesfully, id: "+macroid)
                else:
                    commons._log("update template macro")
                    commons._log("template macro: "+obj['macro'])
                    macroid = searchlib.searchUserMacroId(templateId, obj['macro'])
                    if macroid == 0:
                        commons._log("template macro: "+obj['macro']+", not found.")
                        continue
                    macroid = updatelib.updateHostMacro(macroid, obj['value'])
                    if macroid == 0:
                        commons._log("failed to update macro, see the above error")
                    else: 
                        commons._log("template macro updated succesfully, id: "+macroid)
        print("**********************END: update User Macros**********************")
#**********************END: update User Macros**************************************
if __name__=='__main__':
    main()

