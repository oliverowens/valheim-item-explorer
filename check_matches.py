import os, json

icons = [f for f in os.listdir('icons') if f.endswith('.png')]
icon_lookup = {}
for ic in icons:
    # Key by lowercase without extension
    clean_key = ic[:-4].lower().replace('_', '').replace(' ', '')
    icon_lookup[clean_key] = ic

with open('public/valheim_database.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

matched = 0
for it in db['items']:
    k1 = it['id'].lower().replace('_', '').replace(' ', '')
    k2 = it['name'].lower().replace('_', '').replace(' ', '').replace('-', '').replace('\'', '')
    
    found = icon_lookup.get(k1) or icon_lookup.get(k2)
    if found:
        matched += 1

print(f"Total icons in lookup: {len(icon_lookup)}")
print(f"Items matched: {matched} / {len(db['items'])}")
