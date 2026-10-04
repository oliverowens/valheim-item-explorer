import urllib.request
import json
import os

os.makedirs('icons', exist_ok=True)
os.makedirs('public/icons', exist_ok=True)

url = 'https://api.github.com/repos/Codeh4ck/Valheim-Character-Editor/contents/ValheimCharacterEditor/Images'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})

try:
    with urllib.request.urlopen(req) as resp:
        items = json.loads(resp.read().decode('utf-8'))
        print(f"Found {len(items)} items to download from Codeh4ck...")
        new_downloads = 0
        for it in items:
            name = it['name']
            if not name.endswith('.png'):
                continue
            dl_url = it['download_url']
            local_path = os.path.join('icons', name)
            pub_path = os.path.join('public/icons', name)
            if not os.path.exists(local_path) or os.path.getsize(local_path) == 0:
                img_req = urllib.request.Request(dl_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(img_req) as img_resp:
                    content = img_resp.read()
                    with open(local_path, 'wb') as f:
                        f.write(content)
                    with open(pub_path, 'wb') as f:
                        f.write(content)
                new_downloads += 1
        print(f"Downloaded {new_downloads} new icons from Codeh4ck! Total icons now in icons/: {len(os.listdir('icons'))}")
except Exception as e:
    print("Error:", e)
