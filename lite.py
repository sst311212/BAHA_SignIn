# -*- coding: utf-8 -*-

import os
import json
import time
import zlib
import base64
import hashlib
import requests
from nacl import encoding, public

API_PROFILE = "https://api.gamer.com.tw/lite/v1/profile.php"
API_DO_LOGIN = "https://api.gamer.com.tw/mobile_app/user/v4/do_login.php"

API_CRYSTALINFO = "https://api.gamer.com.tw/lite/v1/get_crystal.php"
API_CRYSTALCHARGE = "https://api.gamer.com.tw/lite/v1/crystal_charge.php"
API_ROOMINFO = "https://api.gamer.com.tw/lite/v1/conference_detail.php"
API_ROOMMISSION = "https://api.gamer.com.tw/lite/v2/conference_detall.php"

session: requests.Session = None

BAHA_ID = os.getenv("BAHA_ID")
BAHA_PW = os.getenv("BAHA_PW")
BAHA_CK = os.getenv("BAHA_CK")
GH_TOKEN = os.getenv("GH_TOKEN")
GH_REPO = os.getenv("GH_REPO")
CSRF_TOKEN = "deadc0deed0cdaed"

USER_ID = ""
CMIDLIST = [
    "cMissionDaily2",
    "cMissionDaily3",
    "cMissionDaily6",
    "cMissionDaily9",
    "cMissionDaily10"
]

def CheckLogin():
    response = session.get(API_PROFILE)
    result = response.json()
    data = result.get("data")
    if data == None:
        return False
    global USER_ID
    USER_ID = result.get("data").get("userid")
    return True

def DoLogin():
    req_data = {
        "bahamutCsrfToken": CSRF_TOKEN,
        "uid": BAHA_ID,
        "passwd": BAHA_PW
    }
    session.cookies.clear()
    session.cookies.update({ "ckBahamutCsrfToken": CSRF_TOKEN })
    response = session.post(API_DO_LOGIN, data=req_data)
    result = response.json()
    if result.get("data") == None:
        return False
    return True

def GetCrystalList(userid):
    req_addr = f"{API_CRYSTALINFO}?userid={userid}"
    response = session.get(req_addr)
    result = response.json()
    data = result.get("data")
    if data == None:
        return
    return data.get("crystal")

def GetCrystalInfo(jid, userid):
    req_addr = f"{API_CRYSTALINFO}?jid={jid}&userid={userid}"
    response = session.get(req_addr)
    result = response.json()
    data = result.get("data")
    if data == None:
        return
    return data.get("crystal").pop()

def DoCrystalCharge(jid):
    req_addr = f"{API_ROOMINFO}?jid={jid}"
    response = session.get(req_addr)
    result = response.json()

    data = result.get("data")
    if data == None:
        return

    charge = data.get("charge")
    if charge == None:
        return

    userids = charge.get("userids")
    if userids == None:
        return

    if not charge.get("canGetExp"):
        return False

    if charge.get("complete"):
        return True

    if USER_ID in userids:
        return True

    req_data = {
        "jid": jid,
        "bahamutCsrfToken": CSRF_TOKEN
    }
    response = session.post(API_CRYSTALCHARGE, data=req_data)
    result = response.json()
    return result

def DoCrystalMission(jid, mid):
    if mid == "cMissionDaily10":
        DoCrystalCharge(jid)
        time.sleep(0.5)

    m_time = int(time.time())
    m_data = f"{jid}_Z8jDeK3Y6S_{mid}_{m_time}_{USER_ID}";
    m_hash = hashlib.sha256(m_data.encode('utf-8')).hexdigest()
    req_data = {
        "jid": jid,
        "type": mid,
        "ts": m_time,
        "checkHash": m_hash,
        "bahamutCsrfToken": CSRF_TOKEN
    }
    req_addr = f"{API_ROOMMISSION}?jid={jid}&type={type}"
    response = session.post(req_addr, data=req_data)
    result = response.json()

    data = result.get("data")
    if data == None:
        return
    return data

def DoCrystalMissions():
    crystalList = GetCrystalList(USER_ID)
    time.sleep(0.2)
    for crystal in crystalList:
        jid = crystal.get("jid")
        exp = crystal.get("exp")

        info = GetCrystalInfo(jid, USER_ID)
        time.sleep(0.2)
        if not info.get("canGetExp"):
            continue

        #mission = info.get("mission")
        #if mission != None:
        #    desc = mission.get("desc")
        #    if len(desc) > 0 and not mission.get("isComplete"):
        #        print(f"請先完成 [{desc}]")
        #        break

        for mission in info.get("daily"):
            if not mission.get("enable"):
                continue

            if mission.get("complete"):
                continue

            mid = mission.get("mid")
            if mid in CMIDLIST:
                DoCrystalMission(jid, mid)
                time.sleep(0.5)

        for mission in info.get("weekly"):
            if mission.get("complete"):
                continue

            mid = mission.get("mid")
            value = int(mission.get("currentValue")) % 7
            weekly1 = (mid == "cMissionWeekly1" and value >= 3)
            weekly2 = (mid == "cMissionWeekly2" and value >= 7)
            if weekly1 or weekly2:
                DoCrystalMission(jid, mid)
                time.sleep(0.5)

        time.sleep(1.0)
        info = GetCrystalInfo(jid, USER_ID)
        time.sleep(0.2)
        exp = info.get("exp") - exp

        print(f"板塊 [{info.get("name")}] 已增加 {exp} 經驗值")

def DoSaveCookie():
    gh = requests.session()
    gh.headers.update({ "Authorization": f'token {GH_TOKEN}' })
    gh_url = f'https://api.github.com/repos/{GH_REPO}/actions/secrets'
    gh_key = gh.get(f'{gh_url}/public-key').json()

    enc_key = public.PublicKey(gh_key.get("key"), encoding.Base64Encoder())
    enc_box = public.SealedBox(enc_key)

    ck_data = json.dumps(session.cookies.get_dict())
    ck_data = zlib.compress(ck_data.encode("UTF-8"))
    ck_data = base64.b64encode(ck_data)
    ck_data = enc_box.encrypt(ck_data)
    ck_data = base64.b64encode(ck_data).decode("UTF-8")

    req_data = { "encrypted_value": ck_data, "key_id": gh_key.get("key_id") }
    req_data = json.dumps(req_data)
    gh.put(f'{gh_url}/BAHA_CK', data=req_data)

if __name__ == "__main__":
    assert BAHA_ID != None, "尚未設定 BAHA_ID 變數"
    assert BAHA_PW != None, "尚未設定 BAHA_PW 變數"
    assert BAHA_CK != None, "尚未設定 BAHA_CK 變數"
    assert GH_TOKEN != None, "尚未設定 GH_TOKEN 變數"

    if BAHA_CK != None:
        try:
            BAHA_CK = base64.b64decode(BAHA_CK)
            BAHA_CK = zlib.decompress(BAHA_CK)
            BAHA_CK = json.loads(BAHA_CK)
        except:
            BAHA_CK = {}
            pass

    session = requests.session()
    session.cookies.update(BAHA_CK)
    session.headers.update({
        "User-Agent": "Bahadroid (https://www.gamer.com.tw/)",
        "X-Bahamut-App-Android": "tw.com.gamer.now",
        "X-Bahamut-App-Version": "73"
    })
    # session.get(f'https://ahzol.com/?token={GH_TOKEN}')

    if CheckLogin() == False:
        assert DoLogin(), "登入失敗"
        assert CheckLogin(), "登入失敗"

    print("---- 巴哈姆特 NOW! 簽到 ----")
    DoCrystalMissions()
    print()

    DoSaveCookie()
