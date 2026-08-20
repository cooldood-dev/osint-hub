import os
import sys
import configparser
import requests
import json
import phonenumbers
from phonenumbers import carrier, geocoder, timezone
from instagram_private_api import Client
import webview
import threading
import time

def parse_config(config_path="config.ini"):
    config = configparser.ConfigParser()
    if not os.path.exists(config_path):
        config['API_KEYS'] = {
            'NEUTRINO_ID': '',
            'NEUTRINO_KEY': '',
            'IG_USERNAME': '',
            'IG_PASSWORD': '',
            'HIKERAPI_TOKEN': ''
        }
        with open(config_path, 'w') as configfile:
            config.write(configfile)
    config.read(config_path)
    return config

def write_config(config_dict, config_path="config.ini"):
    config = configparser.ConfigParser()
    config['API_KEYS'] = config_dict
    with open(config_path, 'w') as configfile:
        config.write(configfile)

class Api:
    def __init__(self):
        self._window = None
        self.config = parse_config()

    def set_window(self, window):
        self._window = window

    def minimize(self):
        if self._window:
            self._window.minimize()
            
    def maximize(self):
        if self._window:
            self._window.toggle_fullscreen()

    def close(self):
        if self._window:
            self._window.destroy()

    def get_config(self):
        return dict(self.config['API_KEYS'])

    def save_config(self, cfg):
        write_config(cfg)
        self.config = parse_config()
        return "[+] Config Saved Successfully!"

    def osint_email(self, email):
        out = []
        try:
            gravatar_url = f"https://en.gravatar.com/site/check/{email}"
            r = requests.get(gravatar_url, timeout=5)
            if r.status_code == 200 and "true" in r.text.lower():
                out.append("[+] Gravatar: Registered")
            else:
                out.append("[-] Gravatar: Not Registered")
                
            github_url = f"https://api.github.com/search/users?q={email}"
            r = requests.get(github_url, timeout=5)
            if r.status_code == 200 and r.json().get('total_count', 0) > 0:
                out.append("[+] GitHub: Registered")
            else:
                out.append("[-] GitHub: Not Registered/Hidden")
        except Exception as e:
            out.append(f"[-] Error: {e}")
        
        return "\n".join(out)

    def osint_phone(self, number):
        out = []
        neutrino_id = self.config['API_KEYS'].get('NEUTRINO_ID', '')
        neutrino_key = self.config['API_KEYS'].get('NEUTRINO_KEY', '')
        try:
            if not number.startswith("+"):
                number = "+" + number
                
            parsed = phonenumbers.parse(number, None)
            if not phonenumbers.is_valid_number(parsed):
                return "[-] Invalid phone number format."

            out.append(f"[*] Country: {geocoder.description_for_number(parsed, 'en')}")
            out.append(f"[*] Carrier: {carrier.name_for_number(parsed, 'en')}")
            out.append(f"[*] Timezone: {timezone.time_zones_for_number(parsed)}")
            
            if neutrino_id and neutrino_key:
                out.append("\n[*] Querying Neutrino API...")
                neutrino_url = "https://neutrinoapi.net/phone-validate"
                params = {"user-id": neutrino_id, "api-key": neutrino_key, "number": number}
                resp = requests.post(neutrino_url, data=params).json()
                if resp.get('valid'):
                    out.append(f"    - Valid: {resp.get('valid')}")
                    out.append(f"    - Location: {resp.get('location')}")
                    out.append(f"    - Is Mobile: {resp.get('is-mobile')}")
                else:
                    out.append("    [-] Neutrino API returned invalid.")
        except Exception as e:
            out.append(f"[-] Error: {e}")
            
        return "\n".join(out)

    def osint_instagram(self, target_username):
        out = []
        hikerapi_token = self.config['API_KEYS'].get('HIKERAPI_TOKEN', '')
        ig_user = self.config['API_KEYS'].get('IG_USERNAME', '')
        ig_pass = self.config['API_KEYS'].get('IG_PASSWORD', '')

        if hikerapi_token:
            out.append("[*] Using HikerAPI...")
            try:
                from hikerapi import Client as HikerClient
                cl = HikerClient(token=hikerapi_token)
                user_info = cl.user_by_username_v1(target_username)
                if user_info:
                    out.append(f"    - Target ID: {user_info.get('pk')}")
                    out.append(f"    - Full Name: {user_info.get('full_name')}")
                    out.append(f"    - Is Private: {user_info.get('is_private')}")
                    out.append(f"    - Followers: {user_info.get('follower_count')}")
                    out.append(f"    - Following: {user_info.get('following_count')}")
                return "\n".join(out)
            except Exception as e:
                out.append(f"[-] HikerAPI Error: {e}")
                out.append("[*] Falling back to Private API if credentials exist...")

        if not ig_user or not ig_pass:
            out.append("[-] Missing Instagram credentials in config.ini")
            return "\n".join(out)
            
        try:
            api = Client(ig_user, ig_pass)
            out.append("[+] Successfully logged into Instagram (Private API).")
            user_info = api.username_info(target_username)
            user = user_info['user']
            out.append(f"    - Target ID: {user['pk']}")
            out.append(f"    - Full Name: {user['full_name']}")
            out.append(f"    - Is Private: {user['is_private']}")
            out.append(f"    - Followers: {user['follower_count']}")
            out.append(f"    - Following: {user['following_count']}")
        except Exception as e:
            out.append(f"[-] Instagram OSINT Error: {e}")

        return "\n".join(out)


if __name__ == '__main__':
    api = Api()
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    html_path = os.path.join(base_path, 'web', 'index.html')
    
    # Create frameless window for native Y2K look
    window = webview.create_window(
        'OSINTHUB', 
        url=f'file://{html_path}', 
        js_api=api,
        width=800, 
        height=600,
        frameless=True,
        easy_drag=False,  # We use custom drag region in CSS
        resizable=True
    )
    api.set_window(window)
    webview.start()
