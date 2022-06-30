# -*- coding: utf-8 -*-

import os
import json
import time
import zlib
import base64
import requests
from secrets import secrets

PROFILE = "https://api.gamer.com.tw/mobile_app/bahamut/v3/profile.php"
API_DO_LOGIN = "https://api.gamer.com.tw/mobile_app/user/v4/do_login.php"
SIGNIN = "https://api.gamer.com.tw/mobile_app/bahamut/v4/sign_in.php"
SIGNIN_AD_FINISHED = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_finished.php"
SIGNIN_AD_START = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_start.php"

session = ""
BAHA_Cookie = {}
BAHA_CsrfToken = "deadc0deed0cdaed"
GH_TOKEN = ""

requestHeaders = {
    "User-Agent": "Bahadroid (https://www.gamer.com.tw/)",
    "X-Bahamut-App-Android": "tw.com.gamer.android.activecenter",
    "X-Bahamut-App-Version": "789"
}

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

def DoLogin(username, password):
    data = {
        "bahamutCsrfToken": BAHA_CsrfToken,
        "uid": username,
        "passwd": password
    }
    session.cookies.update({ "ckBahamutCsrfToken": BAHA_CsrfToken })
    response = session.post(API_DO_LOGIN, data=data)
    result = response.json()
    if result.get("data") == None:
        return False
    else:
        return True

def DoSaveCookie(cookies):
    data = json.dumps(cookies.get_dict())
    data = zlib.compress(data.encode("UTF-8"))
    data = base64.b64encode(data).decode("UTF-8")
    secrets(GH_TOKEN).update_secret("BAHA_CK", data)
    return

def DoSignin():
    data = { "bahamutCsrfToken": BAHA_CsrfToken }
    response = session.post(SIGNIN, data=data)
    result = response.json()
    print(result.get("data").get("result").get("gift"))
    print()

def DoSigninAD():
    data = { "bahamutCsrfToken": BAHA_CsrfToken }
    response = session.post(SIGNIN_AD_START, data=data)
    result = response.json()
    if result.get("data").get("finished") == 1:
        print("已領取雙倍巴幣")
        return
    time.sleep(5)
    response = session.post(SIGNIN_AD_FINISHED, data=data)
    result = response.json()
    if result.get("data").get("finished") == 1:
        print("已領取雙倍巴幣")

if __name__ == "__main__":
    username = os.getenv("BAHA_ID")
    password = os.getenv("BAHA_PW")
    if username == None or password == None:
        assert False, "尚未設定登入帳號或密碼"

    GH_TOKEN = os.getenv("GH_TOKEN")
    assert GH_TOKEN != None, "尚未設定 GH_TOKEN"
    
    BAHA_Cookie = os.getenv("BAHA_CK")
    if BAHA_Cookie != None:
        try:
            BAHA_Cookie = base64.b64decode(BAHA_Cookie)
            BAHA_Cookie = zlib.decompress(BAHA_Cookie)
            BAHA_Cookie = json.loads(BAHA_Cookie.decode("UTF-8"))
        except:
            BAHA_Cookie = {}
            pass
    
    session = requests.session()
    session.cookies.update(BAHA_Cookie)
    session.headers.update(requestHeaders)

    if CheckLogin() == False:
        assert DoLogin(username, password), "登入失敗"
        CheckLogin()
    
    DoSignin()
    DoSigninAD()
    DoSaveCookie(session.cookies)