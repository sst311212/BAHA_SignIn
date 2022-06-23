import json
import random
from time import sleep
import requests
import os

API_DO_LOGIN = "https://api.gamer.com.tw/mobile_app/user/v4/do_login.php"
API_LOGOUT = "https://api.gamer.com.tw/mobile_app/user/v1/logout.php"
SIGNIN = "https://api.gamer.com.tw/mobile_app/bahamut/v4/sign_in.php"
SIGNIN_AD_START = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_start.php"
SIGNIN_AD_FINISHED = "https://api.gamer.com.tw/mobile_app/bahamut/v1/sign_in_ad_finished.php"

HEADER_ANDROID = "X-Bahamut-App-Android"
HEADER_VERSION = "X-Bahamut-App-Version"
DEFAULT_USER_AGENT = "Bahadroid (https://www.gamer.com.tw/)"
DEFAULT_CSRF_COOKIE_KEY = "ckBahamutCsrfToken"
DEFAULT_CSRF_KEY = "bahamutCsrfToken"

session = ''
csrfToken = ''
requestHeader = ''

def login(userid, password):
    response = session.post(API_DO_LOGIN, data={ DEFAULT_CSRF_KEY: csrfToken, 'uid': userid, 'passwd': password })
    print(json.loads(response.text)['data'])

def logout():
    vcode = str(random.randint(0, 10000)).zfill(4)
    session.cookies.set('ckAPP_VCODE', vcode)
    session.post(API_LOGOUT, data={'vcode': vcode})

def signIn():
    response = session.post(SIGNIN, data={DEFAULT_CSRF_KEY: csrfToken})
    print(json.loads(response.text)['data'])

def signInAd():
    response = session.post(SIGNIN_AD_START, data={DEFAULT_CSRF_KEY: csrfToken})
    if json.loads(response.text)['data']['finished'] == 1:
        return
    sleep(5)
    session.post(SIGNIN_AD_FINISHED, data={DEFAULT_CSRF_KEY: csrfToken})

if __name__ == '__main__':
    session = requests.session()
    csrfToken = random.randbytes(8).hex()
    
    session.cookies.set(DEFAULT_CSRF_COOKIE_KEY, csrfToken)
    session.headers = { 'User-Agent': DEFAULT_USER_AGENT, HEADER_ANDROID: 'tw.com.gamer.android.activecenter', HEADER_VERSION: '789' }
    
    login(os.getenv('uid'), os.getenv('passwd'))
    signIn()
    signInAd()
    logout()
