import urllib.request, urllib.error
import json

req = urllib.request.Request(
    'http://localhost:8000/api/schemes/ask/', 
    data=b'{"query": "hello"}', 
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req) as response:
        print(response.read().decode())
except urllib.error.HTTPError as e:
    print(f"Error {e.code}: {e.read().decode()}")
