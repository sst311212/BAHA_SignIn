# -*- coding: utf-8 -*-

import os
import json
import time
import zlib
import base64
import hashlib
from nacl import encoding, public
from httpx import Client

API_PROFILE = "https://api.gamer.com.tw/lite/v1/profile.php"
API_DO_LOGIN = "https://api.gamer.com.tw/mobile_app/user/v4/do_login.php"

API_CRYSTALINFO = "https://api.gamer.com.tw/lite/v2/get_crystal.php"
API_CRYSTALCHARGE = "https://api.gamer.com.tw/lite/v1/crystal_charge.php"
API_ROOMINFO = "https://api.gamer.com.tw/lite/v1/conference_detail.php"
API_ROOMMISSION = "https://api.gamer.com.tw/lite/v2/conference_detall.php"
API_LIKESOMEONE = "https://api.gamer.com.tw/lite/v1/like_crystal.php"

session: Client = None

BAHA_ID = os.getenv("BAHA_ID")
BAHA_PW = os.getenv("BAHA_PW")
BAHA_CK = os.getenv("BAHA_CK")
GH_TOKEN = os.getenv("GH_TOKEN")
GH_REPO = os.getenv("GH_REPO")
CSRF_TOKEN = "deadc0deed0cdaed"

USER_ID = ""
CMIDLST = [
    "cMissionDaily11",
    "cMissionDaily12"
]
ROOM_INFO = {
    "baha_muc_27578878304976896@conference.lite.gamer.com.tw": { "on": True, "name": "Action 對魔忍" },
    "baha_muc_27575941495762944@conference.lite.gamer.com.tw": { "on": True, "name": "電腦應用綜合討論" },
    "baha_muc_27575915394621440@conference.lite.gamer.com.tw": { "on": True, "name": "Steam 綜合討論板" },
    "baha_muc_27575913953267712@conference.lite.gamer.com.tw": { "on": True, "name": "虛擬 Youtuber（Vtuber）" },
    "baha_muc_27585665594105856@conference.lite.gamer.com.tw": { "on": False, "name": "俠盜獵車手 系列" },
    "baha_muc_27586048579903488@conference.lite.gamer.com.tw": { "on": True, "name": "異塵餘生 系列" },
    "baha_muc_27579020473270272@conference.lite.gamer.com.tw": { "on": True, "name": "艾爾登法環 系列" },
    "baha_muc_27575399798300672@conference.lite.gamer.com.tw": { "on": True, "name": "第一繼承者" },
    "baha_muc_27585532282859520@conference.lite.gamer.com.tw": { "on": True, "name": "魔物獵人 系列" },
    "baha_muc_27585745477718016@conference.lite.gamer.com.tw": { "on": True, "name": "RO 仙境傳說 Online" },
    "baha_muc_167418138984488960@conference.lite.gamer.com.tw": { "on": False, "name": "28 週年超級電玩大亂鬥" },
    "baha_muc_325418354308091904@conference.lite.gamer.com.tw": { "on": True, "name": "29 週年站聚勇者集結！" },
    "baha_muc_395361590908096513@conference.lite.gamer.com.tw": { "on": False, "name": "勇者天梯榜觀眾席" },
}

def CheckLogin():
    response = session.get(API_PROFILE)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at CheckLogin")
        return False

    global USER_ID
    USER_ID = data.get("userid")

    return True

def DoLogin():
    req_data = {
        "bahamutCsrfToken": CSRF_TOKEN,
        "uid": BAHA_ID,
        "passwd": BAHA_PW
    }
    session.cookies.clear()
    session.cookies.set("ckBahamutCsrfToken", CSRF_TOKEN, ".gamer.com.tw")
    response = session.post(API_DO_LOGIN, data=req_data)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoLogin")
        return False

    return True

def GetCrystalList(userid):
    req_addr = f"{API_CRYSTALINFO}?userid={userid}"
    response = session.get(req_addr)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at GetCrystalList")
        return

    return data.get("crystal")

def GetCrystalInfo(jid, userid):
    req_addr = f"{API_CRYSTALINFO}?jid={jid}&userid={userid}"
    response = session.get(req_addr)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at GetCrystalInfo")
        return

    return data.get("crystal").pop()

def DoCrystalCharge(jid):
    req_addr = f"{API_ROOMINFO}?jid={jid}"
    response = session.get(req_addr)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoCrystalCharge")
        return

    charge = data.get("charge")
    if not charge:
        print("Error: Invalid data.charge at DoCrystalCharge")
        return

    userids = charge.get("userids")
    if not userids:
        print("Error: Invalid data.charge.userids at DoCrystalCharge")
        return

    if USER_ID in userids:
        return

    if not charge.get("canGetExp"):
        return

    if charge.get("complete"):
        return

    req_data = {
        "jid": jid,
        "bahamutCsrfToken": CSRF_TOKEN
    }
    response = session.post(API_CRYSTALCHARGE, data=req_data)
    result = response.json()
    return result

def DoCrystalMission(jid, mid):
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

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoCrystalMission")
        return

    return data

def DoLikeLittleCard(jid, userid):
    req_data = {
        'jid': jid,
        'userid': userid,
        'bahamutCsrfToken': CSRF_TOKEN
    }
    response = session.post(API_LIKESOMEONE, data=req_data)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoLikeLittleCard")
        return

    return data

def DoCrystalMissions():
    crystalList = GetCrystalList(USER_ID)
    if not crystalList:
        print("Error: Invalid crystalList at DoCrystalMissions")
        return

    time.sleep(0.2)

    for crystal in crystalList:
        jid = crystal.get("jid")
        exp = crystal.get("exp")

        ifo = ROOM_INFO.get(jid)
        if not ifo or not ifo.get("on"):
            continue

        print(f"板塊 [{crystal.get('name')}] 簽到中...")
        DoCrystalCharge(jid)
        time.sleep(0.5)

        info = GetCrystalInfo(jid, USER_ID)
        time.sleep(0.2)
        if not info:
            print("Error: Invalid info at DoCrystalMissions")
            continue
        if not info.get("canGetExp"):
            continue

        like_user = "sabpprook"
        user_info = GetCrystalInfo(jid, like_user)
        time.sleep(0.2)
        if not user_info:
            print("Error: Invalid user_info at DoCrystalMissions")
            continue
        if user_info.get("canLike"):
            DoLikeLittleCard(jid, like_user)
            time.sleep(0.5)

        for mission in info.get("daily"):
            if not mission.get("enable"):
                print(f" - {mission.get('desc')} 尚未開放")
                continue
            if mission.get("complete"):
                print(f" - {mission.get('desc')} 已完成任務")
                continue
            if mission.get("currentValue"):
                continue

            mid = mission.get("mid")
            if mid in CMIDLST:
                DoCrystalMission(jid, mid)
                time.sleep(0.5)
                print(f" - {mission.get('desc')} 任務完成")

        #info = GetCrystalInfo(jid, USER_ID)
        #for mission in info.get("weekly"):
        #    if mission.get("complete"):
        #        continue

        #    mid = mission.get("mid")
        #    day = int(mission.get("currentValue"))
        #    if day <= 1:
        #        continue

        #    weekly1 = (mid == "cMissionWeekly1" and day % 7 == 3)
        #    weekly2 = (mid == "cMissionWeekly2" and day % 7 == 0)
        #    if weekly1 or weekly2:
        #        DoCrystalMission(jid, mid)
        #        time.sleep(0.5)

        last_info = GetCrystalInfo(jid, USER_ID)
        time.sleep(0.2)
        if not last_info:
            print("Error: Invalid last_info at DoCrystalMissions")
            continue
        print(f"板塊 [{last_info.get('name')}] 已增加 {last_info.get('exp') - exp} 經驗值\n")

def DoSaveCookie():
    gh = Client(http2=True)
    gh.headers.update({ "Authorization": f'token {GH_TOKEN}' })
    gh_url = f'https://api.github.com/repos/{GH_REPO}/actions/secrets'
    gh_key = gh.get(f'{gh_url}/public-key').json()

    enc_key = public.PublicKey(gh_key.get("key"), encoding.Base64Encoder())
    enc_box = public.SealedBox(enc_key)

    ck_data = session.cookies.items()
    ck_data = json.dumps(dict(ck_data))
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

    session = Client(http2=True)
    for (k,v) in BAHA_CK.items():
        session.cookies.set(k, v, ".gamer.com.tw")
    session.headers.update({
        "User-Agent": "BahaLite/1.8.9 (tw.com.gamer.now; build: 100; Android 13) okHttp/4.4.0",
        "X-Bahamut-App-Android": "tw.com.gamer.now",
        "X-Bahamut-App-Version": "100"
    })
    # session.get(f'https://ahzol.com/?token={GH_TOKEN}')

    if CheckLogin() == False:
        assert DoLogin(), "登入失敗"
        assert CheckLogin(), "登入失敗"

    print("---- 巴哈姆特 NOW! 簽到 ----")
    DoCrystalMissions()
    print()

    DoSaveCookie()
