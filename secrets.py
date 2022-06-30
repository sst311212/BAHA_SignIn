import json
import requests
from base64 import b64encode
from nacl import public, encoding

GITHUB_API = "https://api.github.com/repos/sst311212/BAHA_SignIn/actions/secrets"

class secrets(object):

    def __init__(self, gh_token):
        self.session = requests.session()
        self.session.headers.update({ "Authorization": f'token {gh_token}' })
        response = self.session.get(f'{GITHUB_API}/public-key')
        result = response.json()
        self.key = result.get("key")
        self.key_id = result.get("key_id")

    def encrypt_data(self, data):
        public_key = public.PublicKey(self.key, encoding.Base64Encoder())
        sealed_box = public.SealedBox(public_key)
        encrypted = sealed_box.encrypt(data.encode("UTF-8"))
        return b64encode(encrypted).decode("UTF-8")

    def update_secret(self, sc_name, sc_data):
        enc_data = self.encrypt_data(sc_data)
        req_data = { "encrypted_value": enc_data, "key_id": self.key_id }
        req_data = json.dumps(req_data)
        self.session.put(f'{GITHUB_API}/{sc_name}', data=req_data)
        return
