# -*- coding: utf-8 -*-

import os
import json
import time
import zlib
import base64
from nacl import encoding, public
from httpx import Client

PROFILE = "https://api.gamer.com.tw/mobile_app/bahamut/v3/profile.php"
API_DO_LOGIN = "https://api.gamer.com.tw/mobile_app/user/v4/do_login.php"
SIGNIN = "https://api.gamer.com.tw/mobile_app/bahamut/v4/sign_in.php"
SIGNIN_AD_FINISHED = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_finished.php"
SIGNIN_AD_START = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_start.php"

session: Client = None

BAHA_ID = os.getenv("BAHA_ID")
BAHA_PW = os.getenv("BAHA_PW")
BAHA_CK = os.getenv("BAHA_CK")
GH_TOKEN = os.getenv("GH_TOKEN")
GH_REPO = os.getenv("GH_REPO")
CSRF_TOKEN = "deadc0deed0cdaed"

def CheckLogin():
    response = session.get(PROFILE)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at CheckLogin")
        return False

    if not data.get("login"):
        return False

    print(f'帳號：{data.get("userid")}')
    print(f'巴幣：{data.get("gold")}')
    print(f'簽到天數：{data.get("signDays")}')
    print()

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

def DoSignin():
    req_data = { "bahamutCsrfToken": CSRF_TOKEN }
    response = session.post(SIGNIN, data=req_data)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoSignin")
        return

    result = data.get("result")
    if not result:
        print("Error: Invalid data.result at DoSignin")
        return

    print(result.get("gift"))
    print()

def DoSigninAD():
    req_data = { "bahamutCsrfToken": CSRF_TOKEN }
    response = session.post(SIGNIN_AD_START, data=req_data)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoSigninAD")
        return

    if data.get("finished") == 1:
        print("已領取雙倍巴幣")
        return
    
    time.sleep(10)
    response = session.post(SIGNIN_AD_FINISHED, data=req_data)

    try:
        result = response.json()
        data = result.get("data")
    except:
        data = None

    if not data:
        print("Error: Invalid data at DoSigninAD")
        return

    if data.get("finished") == 1:
        print("領取雙倍巴幣完成")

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
            pass

    session = Client(http2=True)
    for (k,v) in BAHA_CK.items():
        session.cookies.set(k, v, ".gamer.com.tw")
    session.headers.update({
        "User-Agent": "Bahamut/10.6.6 (tw.com.gamer.android.activecenter; build: 973; Android 13) okHttp/4.4.0",
        "X-Bahamut-App-Android": "tw.com.gamer.android.activecenter",
        "X-Bahamut-App-Version": "973"
    })
    # session.get(f'https://ahzol.com/?token={GH_TOKEN}')

    if CheckLogin() == False:
        assert DoLogin(), "登入失敗"
        assert CheckLogin(), "登入失敗"

    print("---- 巴哈姆特 論壇 簽到 ----")
    DoSignin()
    DoSigninAD()
    print()

    DoSaveCookie()
