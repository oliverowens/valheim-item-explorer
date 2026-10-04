import os, json

with open('public/valheim_database.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

# Build case-insensitive icon map with multiple aliases
icons = [f for f in os.listdir('icons') if f.endswith('.png')]
icon_map = {}
for ic in icons:
    key = ic[:-4].lower()
    icon_map[key] = ic

# Manual aliases for known differences
ALIASES = {
    'armortrollleatherchest': 'ArmorTrollChest.png',
    'armortrollleatherlegs': 'ArmorTrollLegs.png',
    'helmettrollleather': 'HelmetTrollLeather.png',
    'trophydragon': 'TrophyDragonQueen.png',
    'trophymoder': 'TrophyDragonQueen.png',
    'trophytheelder': 'TrophyTheElder.png',
    'trophygoblinking': 'TrophyGoblinKing.png',
    'trophydeathsquito': 'TrophyDeathSquito.png',
    'ironscrap': 'blackmetalscrap.png', # fallback or iron
    'shieldbanded': 'ShieldBanded.png',
    'rawmeat': 'Meat.png',
    'boarmeat': 'Meat.png',
    'cookedmeat': 'Meat.png',
    'beechseeds': 'beechseeds.png',
    'fircone': 'PineCone.png',
    'pinecone': 'PineCone.png',
    'ancientseed': 'AncientSeed.png',
    'cultivator': 'Cultivator.png',
    'barley': 'Barley.png',
    'barleyflour': 'barleyflour.png',
    'bloodpudding': 'BloodPudding.png',
    'bread': 'Bread.png',
    'blueberries': 'blueberries.png',
    'carrot': 'carrot.png',
    'carrotseeds': 'carrotseeds.png',
    'carrotsoup': 'CarrotSoup.png',
    'cloudberry': 'Cloudberry.png',
    'fishcooked': 'FishCooked.png',
    'fishraw': 'FishRaw.png',
    'flint': 'Flint.png',
    'freezegland': 'FreezeGland.png',
    'guck': 'Guck.png',
    'hardantler': 'HardAntler.png',
    'leatherScraps': 'LeatherScraps.png',
    'linenthread': 'LinenThread.png',
    'loxmeat': 'LoxMeat.png',
    'loxpelt': 'LoxPelt.png',
    'needle': 'Needle.png',
    'obsidian': 'Obsidian.png',
    'ooze': 'Ooze.png',
    'resin': 'Resin.png',
    'roundlog': 'RoundLog.png',
    'ruby': 'Ruby.png',
    'silver': 'Silver.png',
    'silverore': 'SilverOre.png',
    'stone': 'Stone.png',
    'surtlingcore': 'SurtlingCore.png',
    'tar': 'Tar.png',
    'thistle': 'Thistle.png',
    'tin': 'Tin.png',
    'tinore': 'TinOre.png',
    'trollhide': 'TrollHide.png',
    'turnip': 'Turnip.png',
    'turnipseeds': 'TurnipSeeds.png',
    'wolffang': 'WolfFang.png',
    'wolfmeat': 'WolfMeat.png',
    'wolfpelt': 'WolfPelt.png',
    'wood': 'Wood.png',
    'ymirremains': 'YmirRemains.png'
}

# Filter out internal NPC weapons/attacks
cleaned_items = []
for it in db['items']:
    pid = it['id']
    name = it['name']
    
    # Internal filter
    if any(k in pid.lower() for k in [
        '_attack', '_melee', '_bite', '_slam', '_shoot', '_punch', '_kick', 
        '_taunt', '_spawn', 'cheat', 'test', 'uncooked', 'upgrader', 'aspect_',
        'claw_left', 'claw_right', 'firenova', 'heavyswing', 'whipflurry', 
        'whipslam', 'backslam', 'mistile', 'staffblocker', 'dverger_melee',
        'skeleton_bow', 'skeleton_mace', 'skeleton_sword', 'goblin_spear',
        'goblin_club', 'draugr_axe', 'draugr_bow'
    ]):
        continue
        
    # Check icon match
    found_icon = None
    pid_clean = pid.lower()
    name_clean = name.replace(' ', '').replace('-', '').replace('\'', '').lower()
    
    if pid_clean in ALIASES:
        found_icon = ALIASES[pid_clean]
    elif name_clean in ALIASES:
        found_icon = ALIASES[name_clean]
    elif pid_clean in icon_map:
        found_icon = icon_map[pid_clean]
    elif name_clean in icon_map:
        found_icon = icon_map[name_clean]
    elif it['recipe']:
        core = it['recipe']['id'].replace('Recipe_', '').lower()
        if core in icon_map:
            found_icon = icon_map[core]

    it['icon'] = found_icon
    cleaned_items.append(it)

print(f"Cleaned items count: {len(cleaned_items)}")
matched = sum(1 for it in cleaned_items if it['icon'])
print(f"Items with authentic game icon: {matched} ({matched/len(cleaned_items)*100:.1f}%)")
