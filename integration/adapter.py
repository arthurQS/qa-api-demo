"""Tiny model of the platform's DMS adapter: the code under test when the real DMS is unavailable."""
import requests

class DmsUnavailable(Exception): pass

def get_vehicle(base_url, vin):
    r = requests.get(f"{base_url}/vehicles/{vin}", timeout=5)
    if r.status_code == 404: return None
    if r.status_code >= 500: raise DmsUnavailable(vin)
    r.raise_for_status()
    return r.json()
