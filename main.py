# -*- coding: utf-8 -*-

import os
import json
import time
import zlib
import base64
import requests
from nacl import encoding, public

PROFILE = "https://api.gamer.com.tw/mobile_app/bahamut/v3/profile.php"
API_DO_LOGIN = "https://api.gamer.com.tw/mobile_app/user/v4/do_login.php"
SIGNIN = "https://api.gamer.com.tw/mobile_app/bahamut/v4/sign_in.php"
SIGNIN_AD_FINISHED = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_finished.php"
SIGNIN_AD_START = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_start.php"

session: requests.Session = None

BAHA_ID = os.getenv("BAHA_ID")
BAHA_PW = os.getenv("BAHA_PW")
BAHA_CK = os.getenv("BAHA_CK")
GH_TOKEN = os.getenv("GH_TOKEN")
GH_REPO = os.getenv("GH_REPO")
CSRF_TOKEN = "deadc0deed0cdaed"

def CheckLogin():
    response = session.get(PROFILE)
    result = response.json()
    bIsLogin = result.get("data").get("login")
    if bIsLogin == True:
        print(f'帳號：{result.get("data").get("userid")}')
        print(f'巴幣：{result.get("data").get("gold")}')
        print(f'簽到天數：{result.get("data").get("signDays")}')
        print()
    return bIsLogin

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
    else:
        return True

def DoSignin():
    req_data = { "bahamutCsrfToken": CSRF_TOKEN }
    response = session.post(SIGNIN, data=req_data)
    result = response.json()
    print(result.get("data").get("result").get("gift"))
    print()

def DoSigninAD():
    req_data = { "bahamutCsrfToken": CSRF_TOKEN }
    response = session.post(SIGNIN_AD_START, data=req_data)
    result = response.json()
    if result.get("data").get("finished") == 1:
        print("已領取雙倍巴幣")
        return
    time.sleep(5)
    response = session.post(SIGNIN_AD_FINISHED, data=req_data)
    result = response.json()
    if result.get("data").get("finished") == 1:
        print("領取雙倍巴幣完成")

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
        "X-Bahamut-App-Android": "tw.com.gamer.android.activecenter",
        "X-Bahamut-App-Version": "789"
    })
    # session.get(f'https://ahzol.com/?token={GH_TOKEN}')

    if CheckLogin() == False:
        assert DoLogin(), "登入失敗"
        CheckLogin()

    print("---- 巴哈姆特 論壇 簽到 ----")
    DoSignin()
    DoSigninAD()
    print()

    DoSaveCookie()
