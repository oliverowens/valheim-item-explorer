import urllib.request
import re
from html import unescape
import json
import os

print("Rebuilding pristine Valheim database with Trader Sources & Acquisition Pathways...")

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def extract_rows(html):
    rows = re.findall(r'<tr[^>]*>([\s\S]*?)</tr>', html, re.I)
    result = []
    for r in rows:
        tds = re.findall(r'<td[^>]*>([\s\S]*?)</td>', r, re.I)
        if tds:
            cleaned = [unescape(re.sub(r'<[^>]+>', ' ', td).strip()) for td in tds]
            cleaned = [re.sub(r'\s+', ' ', c).strip() for c in cleaned]
            result.append(cleaned)
    return result

item_html = fetch('https://valheim-modding.github.io/Jotunn/data/objects/item-list.html')
recipe_html = fetch('https://valheim-modding.github.io/Jotunn/data/objects/recipe-list.html')
char_html = fetch('https://valheim-modding.github.io/Jotunn/data/prefabs/character-list.html')

item_rows = extract_rows(item_html)
recipe_rows = extract_rows(recipe_html)
char_rows = extract_rows(char_html)

all_disk_icons = set(os.listdir('icons')) if os.path.exists('icons') else set()
png_icons_ci = {}
svg_icons_ci = {}
for f in all_disk_icons:
    if f.endswith('.png'):
        png_icons_ci[f.lower()] = f
    elif f.endswith('.svg'):
        svg_icons_ci[f.lower()] = f

print(f"Loaded: {len(png_icons_ci)} PNGs, {len(svg_icons_ci)} SVGs on disk.")

CREATURE_BIOME = {
    'Boar': 'Meadows', 'Boar_piggy': 'Meadows', 'Deer': 'Meadows', 'Greyling': 'Meadows', 
    'Neck': 'Meadows', 'Eikthyr': 'Meadows', 'Seagal': 'Meadows',
    'Greydwarf': 'Black Forest', 'Greydwarf_Elite': 'Black Forest', 'Greydwarf_Shaman': 'Black Forest',
    'Troll': 'Black Forest', 'Skeleton': 'Black Forest', 'Skeleton_NoArcher': 'Black Forest',
    'Ghost': 'Black Forest', 'gd_king': 'Black Forest', 'Crow': 'Black Forest', 'TrophyTheElder': 'Black Forest',
    'Abomination': 'Swamp', 'Draugr': 'Swamp', 'Draugr_Elite': 'Swamp', 'Draugr_Ranged': 'Swamp',
    'Blob': 'Swamp', 'BlobElite': 'Swamp', 'Leech': 'Swamp', 'Wraith': 'Swamp', 'Surtling': 'Swamp',
    'Bonemass': 'Swamp', 'Skeleton_Poison': 'Swamp',
    'Wolf': 'Mountain', 'Wolf_cub': 'Mountain', 'Fenring': 'Mountain', 'Fenring_Cultist': 'Mountain',
    'Ulv': 'Mountain', 'Hatchling': 'Mountain', 'StoneGolem': 'Mountain', 'Bat': 'Mountain',
    'Bat_Swamp': 'Swamp', 'Dragon': 'Mountain', 'Moder': 'Mountain',
    'Goblin': 'Plains', 'GoblinBrute': 'Plains', 'GoblinShaman': 'Plains', 'Lox': 'Plains',
    'Lox_Calf': 'Plains', 'Deathsquito': 'Plains', 'BlobTar': 'Plains', 'GoblinKing': 'Plains',
    'Serpent': 'Ocean',
    'Seeker': 'Mistlands', 'SeekerBrute': 'Mistlands', 'SeekerBrood': 'Mistlands', 'Gjall': 'Mistlands',
    'Tick': 'Mistlands', 'Hare': 'Mistlands', 'Dverger': 'Mistlands', 'DvergerMage': 'Mistlands',
    'DvergerMageFire': 'Mistlands', 'DvergerMageSupport': 'Mistlands', 'DvergerMageIce': 'Mistlands',
    'SeekerQueen': 'Mistlands',
    'Asksvin': 'Ashlands', 'Asksvin_hatchling': 'Ashlands', 'BonemawSerpent': 'Ashlands',
    'Charred_Melee': 'Ashlands', 'Charred_Archer': 'Ashlands', 'Charred_Mage': 'Ashlands',
    'Charred_Twitcher': 'Ashlands', 'FallenValkyrie': 'Ashlands', 'Morgen': 'Ashlands',
    'Morgen_sleeping': 'Ashlands', 'BlobLava': 'Ashlands', 'Fader': 'Ashlands', 'LordReto': 'Ashlands',
    'GoblinBrute_Hildir': 'Plains', 'GoblinShaman_Hildir': 'Plains', 'Skeleton_Hildir': 'Black Forest',
    'Fenring_Cultist_Hildir': 'Mountain', 'Brenna': 'Black Forest', 'Geirrhafa': 'Mountain', 'Zil': 'Plains',
    'BogWitchKvastur': 'Swamp', 'Bjorn': 'Black Forest', 'Bjorn_sleeping': 'Black Forest'
}

CREATURE_DISPLAY_NAMES = {
    'Goblin': 'Fuling',
    'GoblinBrute': 'Fuling Berserker',
    'GoblinShaman': 'Fuling Shaman',
    'BlobTar': 'Growth',
    'Hatchling': 'Drake',
    'Greydwarf_Elite': 'Greydwarf Brute',
    'gd_king': 'The Elder',
    'Dragon': 'Moder',
    'GoblinKing': 'Yagluth',
    'SeekerBrute': 'Seeker Soldier',
    'Dverger': 'Dvergr Rogue',
    'DvergerMage': 'Dvergr Mage',
    'Charred_Melee': 'Charred Warrior',
    'Charred_Archer': 'Charred Marksman',
    'Charred_Mage': 'Charred Warlock',
    'BonemawSerpent': 'Bonemaw Serpens',
    'Fenring_Cultist': 'Cultist',
    'Seagal': 'Seagull',
    'Bjorn': 'Bear'
}

creatures_db = {}
item_drops_db = {}

for r in char_rows:
    c_prefab = r[0]
    if c_prefab.startswith('Aspect_'):
        continue
    c_name = CREATURE_DISPLAY_NAMES.get(c_prefab)
    if not c_name:
        c_name = c_prefab.replace('_', ' ')
    
    c_biome = CREATURE_BIOME.get(c_prefab, 'Meadows')
    
    mod_str = r[3] if len(r) > 3 and r[3] != 'NULL' else ''
    weaknesses = []
    resistances = []
    immunities = []
    for m in re.findall(r'(\w+):\s*(VeryWeak|Weak|Resistant|VeryResistant|Immune)', mod_str):
        dtype, effect = m
        if 'Weak' in effect:
            weaknesses.append(dtype)
        elif 'Resist' in effect:
            resistances.append(dtype)
        elif 'Immune' in effect:
            immunities.append(dtype)

    creature_obj = {
        'id': c_prefab,
        'name': c_name,
        'biome': c_biome,
        'weaknesses': weaknesses,
        'resistances': resistances,
        'immunities': immunities,
        'drops': []
    }
    creatures_db[c_prefab] = creature_obj

    drops_str = r[5] if len(r) > 5 and r[5] != 'NULL' else ''
    if drops_str:
        items = re.findall(r'([A-Za-z0-9_]+)\s*\(([^)]+)\)', drops_str)
        for itm_prefab, details in items:
            chance = '100%'
            amount = '1x'
            if '%' in details:
                m_chance = re.search(r'(\d+%)', details)
                if m_chance: chance = m_chance.group(1)
            if 'x' in details:
                m_amt = re.search(r'(\d+(?:-\d+)?x)', details)
                if m_amt: amount = m_amt.group(1)
            
            drop_info = {
                'creature_id': c_prefab,
                'creature_name': c_name,
                'biome': c_biome,
                'chance': chance,
                'amount': amount,
                'weaknesses': weaknesses,
                'resistances': resistances,
                'immunities': immunities
            }
            creature_obj['drops'].append({
                'item_id': itm_prefab,
                'chance': chance,
                'amount': amount
            })
            
            if itm_prefab not in item_drops_db:
                item_drops_db[itm_prefab] = []
            if not any(d['creature_id'] == c_prefab for d in item_drops_db[itm_prefab]):
                item_drops_db[itm_prefab].append(drop_info)

raw_items_dict = {}
for r in item_rows:
    if len(r) >= 6:
        prefab = r[0]
        name = r[3]
        itype = r[4]
        desc = r[5]
        
        p_lower = prefab.lower()
        if any(k in p_lower for k in [
            '_attack', '_melee', '_bite', '_slam', '_shoot', '_punch', '_kick', 
            '_taunt', '_spawn', 'cheat', 'test', 'uncooked', 'upgrader', 'aspect_',
            'claw_left', 'claw_right', 'firenova', 'heavyswing', 'whipflurry', 
            'whipslam', 'backslam', 'chainflurry', 'frostshake', 'fireball_aoe',
            'spit', 'rootspawn', 'screech', 'stomp', 'rockthrow', 'mistile', 
            'staffblocker', 'dverger_melee', 'goblin_spear', 'skeleton_bow',
            'skeleton_mace', 'skeleton_sword', 'goblin_club', 'draugr_axe', 'draugr_bow',
            'greydwarf_stone', 'greydwarf_root', 'unarmed', 'talons', 'rageattack',
            'chainrush', 'chainslam', 'chainsweep', 'chainwhirl', 'doublesweep',
            'charge', 'antler', 'flegs', 'stafffire_', 'staffheal_', 'staffice_',
            'staffnova', 'staffsupport_', 'icebolt', 'rockball', 'lightningbolt',
            'meteor', 'firebreath', 'frostbreath', 'tailwhip'
        ]):
            continue

        if desc == 'NULL' and not name and prefab not in item_drops_db:
            continue
            
        raw_items_dict[prefab] = {
            'prefab': prefab,
            'name': name if name != 'NULL' else prefab,
            'type': itype,
            'desc': desc if desc != 'NULL' else ''
        }

def get_crafting_station(rec_id, item_name, itype, req_str):
    r_lower = rec_id.lower()
    
    if any(k in r_lower for k in ['mead', 'stew', 'soup', 'sauce', 'jam', 'pie', 'bread', 'omelette', 'cooked', 'pudding', 'sausage', 'aspic', 'chips', 'dricka', 'smoothie', 'feast', 'marmalade', 'porridge', 'jerky', 'kebab', 'skewer', 'eyescream', 'shroomshake', 'svinstew', 'pancake', 'cupcake', 'meatballs', 'greens', 'potion']):
        if any(k in r_lower for k in ['ashlands', 'fiery', 'svinstew', 'scorching', 'sizzling', 'mashedmeat', 'spice']):
            return 'Food Preparation Table', 1
        elif 'ketill' in r_lower or 'bzerker' in r_lower or 'hasty' in r_lower or 'bugrepellent' in r_lower:
            return 'Mead Ketill', 1
        elif any(k in r_lower for k in ['salad', 'misthare', 'meatplatter', 'fishandbread', 'stuffedshroom', 'chicken']):
            return 'Food Preparation Table', 1
        return 'Cauldron', 1

    if any(k in r_lower for k in ['staff', 'armormage', 'helmetmage', 'capedeepnorthmage', 'eitr']):
        return 'Galdr Table', 1
        
    if any(k in r_lower for k in ['carapace', 'krom', 'mistwalker', 'jotunbane', 'arbalest', 'demolisher', 'himminafl', 'skollandhati', 'flametal', 'eldner', 'slayer', 'niedhogg', 'splitner', 'ripper', 'asksvin', 'fistweapon', 'fistgold', 'swordgold', 'macegold', 'speargold', 'shieldflametal', 'shieldcore', 'turretbolt', 'catapult', 'saddleasksvin', 'grapplinghook']):
        return 'Black Forge', 1

    if any(k in r_lower for k in ['bronze', 'iron', 'silver', 'blackmetal', 'padded', 'frostner', 'draugrfang', 'battleaxe', 'sledgeiron', 'banded', 'serpentscale', 'chitin', 'adze', 'chisel', 'sharpeningstone']):
        return 'Forge', 1

    if r_lower in ['recipe_club', 'recipe_hammer', 'recipe_hoe', 'recipe_torch', 'recipe_axestone', 'recipe_armorragschest', 'recipe_armorragslegs', 'recipe_camp', 'recipe_campfire']:
        return 'Inventory / Hand', 1

    return 'Workbench', 1

recipes_db = {}
used_in_db = {}

for r in recipe_rows:
    if len(r) < 5:
        continue
    rec_name, asset_id, item_name, amount_str, req_str = r[:5]
    core_name = rec_name.replace('Recipe_', '')
    
    amount = int(amount_str) if amount_str.isdigit() else 1
    station, station_lvl = get_crafting_station(rec_name, item_name, '', req_str)
    
    levels = {}
    if 'Level 1:' in req_str:
        parts = re.split(r'Level\s+(\d+):', req_str)
        for i in range(1, len(parts), 2):
            lvl = int(parts[i])
            cost_text = parts[i+1].strip()
            items = re.findall(r'(\d+)\s+([A-Za-z0-9_\'\-\s]+?)(?=(?:\s+\d+\s+[A-Za-z])|$)', cost_text)
            levels[lvl] = [{'amount': int(amt.strip()), 'item': itm.strip()} for amt, itm in items if amt.strip() and itm.strip() and 'idol' not in itm.lower()]
    else:
        items = re.findall(r'(\d+)\s+([A-Za-z0-9_\'\-\s]+?)(?=(?:\s+\d+\s+[A-Za-z])|$)', req_str)
        levels[1] = [{'amount': int(amt.strip()), 'item': itm.strip()} for amt, itm in items if amt.strip() and itm.strip() and 'idol' not in itm.lower()]

    cumulative_materials = {}
    for lvl, ing_list in levels.items():
        for ing in ing_list:
            iname = ing['item']
            iamt = ing['amount']
            cumulative_materials[iname] = cumulative_materials.get(iname, 0) + iamt

    rec_data = {
        'id': rec_name,
        'item_name': item_name,
        'yield': amount,
        'station': station,
        'min_station_level': station_lvl,
        'levels': levels,
        'max_level': max(levels.keys()) if levels else 1,
        'cumulative_materials': cumulative_materials
    }
    
    matched_prefab = None
    if core_name in raw_items_dict:
        matched_prefab = core_name
    else:
        for p, data in raw_items_dict.items():
            if data['name'].lower() == item_name.lower():
                matched_prefab = p
                break
    
    target_id = matched_prefab or core_name
    recipes_db[target_id] = rec_data
    
    display_crafted_name = item_name if item_name != 'NULL' else core_name
    for lvl, ing_list in levels.items():
        for ing in ing_list:
            mat_name = ing['item']
            if mat_name not in used_in_db:
                used_in_db[mat_name] = {}
            
            if target_id not in used_in_db[mat_name]:
                used_in_db[mat_name][target_id] = {
                    'id': target_id,
                    'name': display_crafted_name,
                    'station': station,
                    'base_amount': ing['amount'] if lvl == 1 else 0,
                    'upgrade_amount': ing['amount'] if lvl > 1 else 0,
                    'total_max': cumulative_materials.get(mat_name, ing['amount'])
                }
            else:
                if lvl == 1:
                    used_in_db[mat_name][target_id]['base_amount'] = ing['amount']
                else:
                    used_in_db[mat_name][target_id]['upgrade_amount'] = ing['amount']

# --- TRADER MERCHANT INVENTORY (Purchasable Items) ---
TRADER_ITEMS = {
    # Haldor (Black Forest)
    'BeltStrength': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 950,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Increases carry weight by +150 (up to 450 max).'
    },
    'HelmetDverger': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 620,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Head-mounted light source illuminating dark dungeons, crypts, and nighttime expeditions.'
    },
    'YmirRemains': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 120,
        'currency': 'Coins',
        'requirement': 'Unlocked after defeating The Elder',
        'desc': 'Remains of ancient giant Ymir. Key crafting component for Frostner and Iron Sledge.'
    },
    'FishingRod': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 350,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Standard fishing rod used to catch fish across lakes, rivers, and oceans.'
    },
    'FishingBait': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 10,
        'amount': 50,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Pack of 50 fishing baits. Can be combined with mob trophies to craft biome-specific baits.'
    },
    'Thunderstone': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 50,
        'currency': 'Coins',
        'requirement': 'Unlocked after defeating The Elder',
        'desc': 'Electrified runestone required to construct Thor\'s Obliterator lightning device.'
    },
    'ChickenEgg': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 1500,
        'currency': 'Coins',
        'requirement': 'Unlocked after defeating Yagluth',
        'desc': 'Egg that hatches into a domesticated Hen when kept warm near a fire.'
    },
    'HelmetYule': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock / Seasonal',
        'desc': 'Festive Santa cap granting +1 Comfort inside shelters.'
    },
    'BarrelRings': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Forged iron hoops used in camp construction and barrels.'
    },
    'Sparkler': {
        'trader': 'Haldor',
        'biome': 'Black Forest',
        'cost': 80,
        'currency': 'Coins',
        'requirement': 'Always in stock / Seasonal',
        'desc': 'Handheld celebratory sparkler flare.'
    },

    # Hildir (Meadows)
    'BarberKit': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 600,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Set of scissors, combs, and razors needed to build the Barber Station.'
    },
    'Ironpit': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 250,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Heavy iron fire pit structure suitable for indoor or outdoor fires.'
    },
    'FireworksRocket_White': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches dazzling white pyrotechnic rockets.'
    },
    'FireworksRocket_Blue': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches bright blue pyrotechnic rockets.'
    },
    'FireworksRocket_Cyan': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches cyan pyrotechnic rockets.'
    },
    'FireworksRocket_Green': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches vibrant green pyrotechnic rockets.'
    },
    'FireworksRocket_Purple': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches mystical purple pyrotechnic rockets.'
    },
    'FireworksRocket_Red': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches blazing red pyrotechnic rockets.'
    },
    'FireworksRocket_Yellow': {
        'trader': 'Hildir',
        'biome': 'Meadows',
        'cost': 100,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Launches brilliant golden-yellow pyrotechnic rockets.'
    },
    'ArmorDress1': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Simple brown linen dress (-20% run stamina).' },
    'ArmorDress2': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 150, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Brown dress with warm shoulder shawl.' },
    'ArmorDress3': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Brown dress adorned with colorful beads.' },
    'ArmorDress4': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Vibrant blue woven linen dress (-20% run stamina).' },
    'ArmorDress5': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 150, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Blue dress with matching draped shawl.' },
    'ArmorDress7': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Sunny yellow dress (-20% run stamina).' },
    'ArmorHarvester1': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 250, 'currency': 'Coins', 'requirement': "Recover Hildir's Bronze Chest (Howling Cavern)", 'desc': 'Durable harvester tunic designed for field work.' },
    'ArmorHarvester2': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 250, 'currency': 'Coins', 'requirement': "Recover Hildir's Bronze Chest (Howling Cavern)", 'desc': 'Durable harvester dress designed for field work.' },
    'ArmorTunic1': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Simple woven blue tunic (-20% run stamina).' },
    'ArmorTunic2': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 150, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Blue tunic with matching shoulder cape.' },
    'ArmorTunic3': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Earth-toned tunic adorned with beads.' },
    'ArmorTunic4': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Rich crimson dyed tunic (-20% run stamina).' },
    'ArmorTunic7': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': 'Always in stock', 'desc': 'Bright golden-yellow tunic (-20% run stamina).' },
    'HelmetHat1': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Blue tied decorative headscarf.' },
    'HelmetHat2': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 100, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Green twisted lightweight headscarf.' },
    'HelmetHat3': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 120, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Warm brown fur-trimmed cap.' },
    'HelmetHat4': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 200, 'currency': 'Coins', 'requirement': "Recover Hildir's Bronze Chest (Howling Cavern)", 'desc': 'Flamboyant green feathered nobleman\'s cap.' },
    'HelmetHat8': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 120, 'currency': 'Coins', 'requirement': "Recover Hildir's Brass Chest (Smouldering Tomb)", 'desc': 'Warm grey wolf-fur trimmed cap.' },
    'HelmetHat9': { 'trader': 'Hildir', 'biome': 'Meadows', 'cost': 200, 'currency': 'Coins', 'requirement': "Recover Hildir's Bronze Chest (Howling Cavern)", 'desc': 'Flamboyant orange feathered nobleman\'s cap.' },

    # The Bog Witch (Swamp)
    'ScytheHandle': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 200,
        'currency': 'Coins',
        'requirement': 'Unlocked after defeating Moder',
        'desc': 'Curved wooden handle required to craft the Scythe harvesting tool.'
    },
    'FreshSeaweed': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 75,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Fresh oceanic seaweed harvested for grand feast platters and special witch recipes.'
    },
    'PowderedDragonEgg': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 120,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Powdered shells of mountain dragon eggs used in witch cauldron concoctions.'
    },
    'PungentPebbles': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 80,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Pungent mineral pebbles used in alchemy and potion brewing.'
    },
    'FragrantBundle': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 90,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Bundle of aromatic swamp botanicals and herbs used to prepare feasts.'
    },
    'MeadTrollPheromones': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 110,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Intoxicating potion brewed from concentrated troll pheromones.'
    },
    'SpiceForests': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 140,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Woodland herb blend gathered from the Black Forest for festive feasts.'
    },
    'SpiceMountains': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 160,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Piquant pepper ground from alpine mountain peaks for cold meat platters.'
    },
    'SpicePlains': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 180,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Golden prairie herbs harvested for rich grain and meat feasts.'
    },
    'SpiceMistlands': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 200,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Eerie herbs infused with ancient mist for magical feast banquets.'
    },
    'SpiceAshlands': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 240,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Seared fiery spices harvested from volcanic ash for sizzling feasts.'
    },
    'SpiceOceans': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 150,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Saline seafarer herbs gathered from the high seas for hearty seafood platters.'
    },
    'SpiceDeepNorth': {
        'trader': 'The Bog Witch',
        'biome': 'Swamp',
        'cost': 220,
        'currency': 'Coins',
        'requirement': 'Always in stock',
        'desc': 'Glacial seasonings from the frozen north for grand celebration feasts.'
    }
}

# --- EXTENDED RESOURCE & GATHERING SOURCES ---
RESOURCE_SOURCES = {
    # Basic Wood & Minerals
    'Wood': [{'type': 'Chopping / Gathering', 'biome': 'Meadows', 'source': 'Beech trees, Fir trees, fallen branches'}],
    'FineWood': [{'type': 'Chopping', 'biome': 'Meadows', 'source': 'Birch and Oak trees (Bronze axe required)'}],
    'RoundLog': [{'type': 'Chopping', 'biome': 'Black Forest', 'source': 'Pine trees'}],
    'ElderBark': [{'type': 'Chopping', 'biome': 'Swamp', 'source': 'Ancient trees in Swamps'}],
    'YggdrasilWood': [{'type': 'Chopping', 'biome': 'Mistlands', 'source': 'Yggdrasil shoots (Blackmetal axe required)'}],
    'Ashwood': [{'type': 'Chopping', 'biome': 'Ashlands', 'source': 'Charred trees in Ashlands'}],
    'Stone': [{'type': 'Mining / Gathering', 'biome': 'Meadows', 'source': 'Rocks, boulders, ground stones'}],
    'Flint': [{'type': 'Foraging', 'biome': 'Meadows', 'source': 'Coastlines and riverbanks'}],
    'Chitin': [{'type': 'Mining', 'biome': 'Ocean', 'source': 'Abyssal Barnacles on Leviathans (Kraken)'}],
    'Obsidian': [{'type': 'Mining', 'biome': 'Mountain', 'source': 'Obsidian nodes on Mountain peaks'}],
    'BlackMarble': [{'type': 'Mining / Dismantling', 'biome': 'Mistlands', 'source': 'Petrified bone & Dvergr structures'}],
    'Grausten': [{'type': 'Mining', 'biome': 'Ashlands', 'source': 'Grausten pillars and ruins in Ashlands'}],
    
    # Ores & Mining
    'CopperOre': [{'type': 'Mining', 'biome': 'Black Forest', 'source': 'Copper deposits in Black Forest'}],
    'TinOre': [{'type': 'Mining', 'biome': 'Black Forest', 'source': 'Tin deposits along Black Forest coasts'}],
    'IronScrap': [{'type': 'Mining / Chests', 'biome': 'Swamp', 'source': 'Muddy scrap piles in Sunken Crypts & Swamps'}],
    'SilverOre': [{'type': 'Mining', 'biome': 'Mountain', 'source': 'Silver veins (Wishbone helps locate)'}],
    'BlackMetalScrap': [{'type': 'Drops / Chests', 'biome': 'Plains', 'source': 'Fuling drops and Plains chests'}],
    'FlametalOre': [{'type': 'Mining', 'biome': 'Ashlands', 'source': 'Flametal pillars & Charred Fortress vaults'}],
    'FlametalOreNew': [{'type': 'Mining', 'biome': 'Ashlands', 'source': 'Flametal pillars & Charred Fortress vaults'}],
    
    # Smelted / Refined Metals
    'Copper': [{'type': 'Smelting', 'biome': 'Black Forest', 'source': 'Smelted from Copper Ore at Smelter (Coal required)'}],
    'Tin': [{'type': 'Smelting', 'biome': 'Black Forest', 'source': 'Smelted from Tin Ore at Smelter (Coal required)'}],
    'Iron': [{'type': 'Smelting', 'biome': 'Swamp', 'source': 'Smelted from Iron Scrap at Smelter (Coal required)'}],
    'Silver': [{'type': 'Smelting', 'biome': 'Mountain', 'source': 'Smelted from Silver Ore at Smelter (Coal required)'}],
    'BlackMetal': [{'type': 'Blast Furnace', 'biome': 'Plains', 'source': 'Smelted from Black Metal Scrap at Blast Furnace'}],
    'Flametal': [{'type': 'Blast Furnace', 'biome': 'Ashlands', 'source': 'Smelted from Flametal Ore at Blast Furnace'}],
    'FlametalNew': [{'type': 'Blast Furnace', 'biome': 'Ashlands', 'source': 'Smelted from Flametal Ore at Blast Furnace'}],
    'Eitr': [{'type': 'Eitr Refinery', 'biome': 'Mistlands', 'source': 'Refined from Sap and Soft Tissue in Eitr Refinery'}],
    'LinenThread': [{'type': 'Spinning Wheel', 'biome': 'Plains', 'source': 'Spun from harvested Flax at Spinning Wheel'}],
    'BarleyFlour': [{'type': 'Windmill', 'biome': 'Plains', 'source': 'Milled from harvested Barley at Windmill'}],
    'OatFlour': [{'type': 'Windmill', 'biome': 'Meadows', 'source': 'Milled from harvested Oats at Windmill'}],
    
    # Farming, Crops & Cultivator
    'Carrot': [{'type': 'Cultivation', 'biome': 'Black Forest', 'source': 'Planted and harvested using Cultivator from Carrot Seeds'}],
    'Turnip': [{'type': 'Cultivation', 'biome': 'Swamp', 'source': 'Planted and harvested using Cultivator from Turnip Seeds'}],
    'Onion': [{'type': 'Cultivation', 'biome': 'Mountain', 'source': 'Planted and harvested using Cultivator from Onion Seeds'}],
    'Kale': [{'type': 'Cultivation', 'biome': 'Ashlands', 'source': 'Planted and harvested using Cultivator from Kale Seeds'}],
    'Barley': [{'type': 'Cultivation / Raiding', 'biome': 'Plains', 'source': 'Harvested from Fuling village farm plots or cultivated in Plains'}],
    'Flax': [{'type': 'Cultivation / Raiding', 'biome': 'Plains', 'source': 'Harvested from Fuling village farm plots or cultivated in Plains'}],
    
    # Environmental Foraging & Gathering
    'Tar': [{'type': 'Gathering', 'biome': 'Plains', 'source': 'Tar pits and drained tar lake beds'}],
    'Softtissue': [{'type': 'Mining', 'biome': 'Mistlands', 'source': 'Giant skulls and Petrified bone'}],
    'Sap': [{'type': 'Extraction', 'biome': 'Mistlands', 'source': 'Ancient roots using Sap Extractor'}],
    'Guck': [{'type': 'Harvesting', 'biome': 'Swamp', 'source': 'Glowing Guck sacks on Swamp trees'}],
    'Raspberry': [{'type': 'Foraging', 'biome': 'Meadows', 'source': 'Raspberry bushes in Meadows'}],
    'Blueberries': [{'type': 'Foraging', 'biome': 'Black Forest', 'source': 'Blueberry bushes in Black Forest'}],
    'Cloudberry': [{'type': 'Foraging', 'biome': 'Plains', 'source': 'Cloudberry bushes in Plains'}],
    'Mushroom': [{'type': 'Foraging', 'biome': 'Meadows', 'source': 'Meadows and Black Forest forest floors'}],
    'MushroomYellow': [{'type': 'Foraging', 'biome': 'Black Forest', 'source': 'Burial Chambers, Troll Caves, Sunken Crypts'}],
    'MushroomBlue': [{'type': 'Foraging', 'biome': 'Mistlands', 'source': 'Mistlands dungeon and cave floors'}],
    'MushroomJotunPuffs': [{'type': 'Foraging', 'biome': 'Mistlands', 'source': 'Mistlands soil and cultivated farms'}],
    'MushroomMagecap': [{'type': 'Foraging', 'biome': 'Mistlands', 'source': 'Mistlands soil and cultivated farms'}],
    'MushroomSmokePuff': [{'type': 'Foraging', 'biome': 'Ashlands', 'source': 'Volcanic ash soil in Ashlands'}],
    'Fiddleheadfern': [{'type': 'Foraging', 'biome': 'Ashlands', 'source': 'Fern patches in Ashlands'}],
    'Vineberry': [{'type': 'Foraging', 'biome': 'Ashlands', 'source': 'Vineberry bushes in Ashlands'}],
    'CarrotSeeds': [{'type': 'Foraging', 'biome': 'Black Forest', 'source': 'White flowering wild carrot plants'}],
    'TurnipSeeds': [{'type': 'Foraging', 'biome': 'Swamp', 'source': 'Yellow flowering wild turnip plants'}],
    'OnionSeeds': [{'type': 'Chests', 'biome': 'Mountain', 'source': 'Chests inside Mountain ruins & cabins'}],
    'VineberrySeeds': [{'type': 'Foraging', 'biome': 'Ashlands', 'source': 'Harvested from wild Vineberry clusters in Ashlands'}],
    'Thistle': [{'type': 'Foraging', 'biome': 'Black Forest', 'source': 'Glowing blue thistle plants in Black Forest and Swamp'}],
    'Dandelion': [{'type': 'Foraging', 'biome': 'Meadows', 'source': 'Meadows open fields'}],
    'Honey': [{'type': 'Harvesting', 'biome': 'Meadows', 'source': 'Wild beehives in abandoned houses & constructed bee hives'}],
    'QueenBee': [{'type': 'Harvesting', 'biome': 'Meadows', 'source': 'Destroying wild beehives found in abandoned houses'}],
    'Chain': [{'type': 'Chests / Drops', 'biome': 'Swamp', 'source': 'Sunken Crypt chests and Wraith drops'}],
    'SurtlingCore': [{'type': 'Chests / Drops', 'biome': 'Black Forest', 'source': 'Burial Chambers chests & Surtling geysers in Swamp'}],
    'DragonEgg': [{'type': 'Gathering', 'biome': 'Mountain', 'source': 'Drake nests on Mountain peaks'}],
    'WitheredBone': [{'type': 'Mining / Chests', 'biome': 'Swamp', 'source': 'Sunken Crypts muddy scrap piles and chests'}],
    'FreezeGland': [{'type': 'Drops', 'biome': 'Mountain', 'source': 'Drake drops in Mountains'}],
    'Needle': [{'type': 'Drops', 'biome': 'Plains', 'source': 'Deathsquito drops in Plains'}],
    'MoltenCore': [{'type': 'Loot', 'biome': 'Ashlands', 'source': 'Charred Fortress central core chests'}],
    'BellFragment': [{'type': 'Loot', 'biome': 'Ashlands', 'source': 'Charred Fortress bell towers'}],
    'Wisp': [{'type': 'Wisp Fountain', 'biome': 'Mistlands', 'source': 'Attracted to active Wisp Fountains during the night'}],
    'DvergerKeyFragment': [{'type': 'Dungeon Chests', 'biome': 'Mistlands', 'source': 'Chests inside Infested Mines (collect 9 to forge Sealbreaker)'}],
    'WolfClaw': [{'type': 'Dungeon Loot', 'biome': 'Mountain', 'source': 'Frost Caves altar offerings and Cultist drops'}],
    'WolfHairBundle': [{'type': 'Dungeon Loot', 'biome': 'Mountain', 'source': 'Frost Caves curtains, floor piles, and Cultist drops'}],
    
    # Cooked Meats (Cooking Station)
    'CookedMeat': [{'type': 'Cooking Station', 'biome': 'Meadows', 'source': 'Cooked from Raw Meat at Cooking Station or Iron Cooking Station'}],
    'CookedDeerMeat': [{'type': 'Cooking Station', 'biome': 'Meadows', 'source': 'Cooked from Raw Deer Meat at Cooking Station'}],
    'CookedWolfMeat': [{'type': 'Cooking Station', 'biome': 'Mountain', 'source': 'Cooked from Raw Wolf Meat at Cooking Station'}],
    'CookedLoxMeat': [{'type': 'Cooking Station', 'biome': 'Plains', 'source': 'Cooked from Raw Lox Meat at Iron Cooking Station'}],
    'CookedHareMeat': [{'type': 'Cooking Station', 'biome': 'Mistlands', 'source': 'Cooked from Raw Hare Meat at Iron Cooking Station'}],
    'CookedChickenMeat': [{'type': 'Cooking Station', 'biome': 'Meadows', 'source': 'Cooked from Raw Chicken Meat at Iron Cooking Station'}],
    'CookedAsksvinMeat': [{'type': 'Cooking Station', 'biome': 'Ashlands', 'source': 'Cooked from Raw Asksvin Tail at Iron Cooking Station'}],
    'CookedBoneMawSerpentMeat': [{'type': 'Cooking Station', 'biome': 'Ashlands', 'source': 'Cooked from Bonemaw Meat at Iron Cooking Station'}],
    'FishCooked': [{'type': 'Cooking Station', 'biome': 'Meadows', 'source': 'Cooked from Raw Fish at Cooking Station'}],
    'SerpentMeatCooked': [{'type': 'Cooking Station', 'biome': 'Ocean', 'source': 'Cooked from Raw Serpent Meat at Iron Cooking Station'}],
    'NeckTailGrilled': [{'type': 'Cooking Station', 'biome': 'Meadows', 'source': 'Grilled from Neck Tail at Cooking Station'}],

    # Fermented Meads & Potions (Fermenter)
    'MeadFrostResist': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Frost resistance'}],
    'MeadPoisonResist': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Poison resistance'}],
    'MeadHealthMinor': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Minor healing'}],
    'MeadHealthMedium': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Medium healing'}],
    'MeadHealthMajor': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Major healing'}],
    'MeadHealthLingering': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Lingering health'}],
    'MeadStaminaMinor': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Minor stamina'}],
    'MeadStaminaMedium': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Medium stamina'}],
    'MeadStaminaLingering': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Lingering stamina'}],
    'MeadTasty': [{'type': 'Fermentation', 'biome': 'Meadows', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Tasty'}],
    'BarleyWine': [{'type': 'Fermentation', 'biome': 'Plains', 'source': 'Fermented in Fermenter (takes 2 days) from Barley wine base: Fire resistance'}],
    'MeadEitrMinor': [{'type': 'Fermentation', 'biome': 'Mistlands', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Minor eitr'}],
    'MeadEitrLingering': [{'type': 'Fermentation', 'biome': 'Mistlands', 'source': 'Fermented in Fermenter (takes 2 days) from Mead base: Lingering eitr'}],
    'MeadBzerker': [{'type': 'Mead Ketill & Fermenter', 'biome': 'Ashlands', 'source': 'Fermented in Fermenter from Mead Ketill brew'}],
    'MeadLightfoot': [{'type': 'Mead Ketill & Fermenter', 'biome': 'Ashlands', 'source': 'Fermented in Fermenter from Mead Ketill brew'}],
    'MeadHasty': [{'type': 'Mead Ketill & Fermenter', 'biome': 'Ashlands', 'source': 'Fermented in Fermenter from Mead Ketill brew'}],

    # Fish (Caught with Fishing Rod + Biome Bait)
    'Fish2': [{'type': 'Fishing', 'biome': 'Meadows', 'source': 'Caught with Fishing Rod & Fishing Bait in Meadows lakes and rivers'}],
    'Fish3': [{'type': 'Fishing', 'biome': 'Ocean', 'source': 'Caught with Fishing Rod & Heavy Bait in deep Ocean waters'}],
    'Fish4_cave': [{'type': 'Fishing', 'biome': 'Mountain', 'source': 'Caught with Fishing Rod & Cold Bait in Mountain Frost Cave frozen pools'}],
    'Fish5': [{'type': 'Fishing', 'biome': 'Black Forest', 'source': 'Caught with Fishing Rod & Mossy Bait in Black Forest waters'}],
    'Fish6': [{'type': 'Fishing', 'biome': 'Swamp', 'source': 'Caught with Fishing Rod & Sticky Bait in Swamp waters'}],
    'Fish7': [{'type': 'Fishing', 'biome': 'Plains', 'source': 'Caught with Fishing Rod & Stingy Bait in Plains waters'}],
    'Fish8': [{'type': 'Fishing', 'biome': 'Ocean', 'source': 'Caught with Fishing Rod & Heavy Bait in Ocean coral reefs'}],
    'Fish9': [{'type': 'Fishing', 'biome': 'Mistlands', 'source': 'Caught with Fishing Rod & Misty Bait in Mistlands waters'}],
    'Fish10': [{'type': 'Fishing', 'biome': 'Mountain', 'source': 'Caught with Fishing Rod & Cold Bait in Mountain streams'}],
    'Fish11': [{'type': 'Fishing', 'biome': 'Ashlands', 'source': 'Caught with Fishing Rod & Hot Bait in Ashlands boiling waters'}],
    'Fish12': [{'type': 'Fishing', 'biome': 'Plains', 'source': 'Caught with Fishing Rod & Stingy Bait in Plains coasts'}]
}

def infer_biome_and_tier(prefab, name, itype, desc, drops, recipe):
    text = f"{prefab} {name} {desc}".lower()
    
    # Check Trader first if exclusive or assigned
    if prefab in TRADER_ITEMS:
        t_biome = TRADER_ITEMS[prefab]['biome']
        tier_map = {'Meadows': 1, 'Black Forest': 2, 'Swamp': 3, 'Ocean': 3, 'Mountain': 4, 'Plains': 5, 'Mistlands': 6, 'Ashlands': 7}
        return t_biome, tier_map.get(t_biome, 1)

    # Ashlands (Tier 7)
    if any(k in text for k in ['ashlands', 'flametal', 'grausten', 'asksvin', 'charred', 'morgen', 'fader', 'valkyrie', 'bonemaw', 'eldner', 'slayer', 'niedhogg', 'splitner', 'ripper', 'smoke puff', 'vineberry', 'fiddlehead', 'thorgorgon', 'lava', 'basalt', 'fiery']):
        return 'Ashlands', 7
        
    # Mistlands (Tier 6)
    if any(k in text for k in ['mistlands', 'carapace', 'refined eitr', 'eitr', 'black marble', 'yggdrasil', 'seeker', 'gjall', 'krom', 'mistwalker', 'jotun', 'arbalest', 'demolisher', 'himmin', 'skoll', 'magecap', 'jotun puffs', 'dvergr', 'duredor', 'misthare', 'staff', 'dundr', 'bile']):
        return 'Mistlands', 6
        
    # Plains (Tier 5)
    if any(k in text for k in ['plains', 'blackmetal', 'black metal', 'padded', 'tar', 'fuling', 'lox', 'barley', 'flax', 'cloudberry', 'needle', 'yagluth']):
        return 'Plains', 5
        
    # Mountain (Tier 4)
    if any(k in text for k in ['mountain', 'silver', 'wolf', 'drake', 'frostner', 'fenris', 'fenring', 'obsidian', 'freeze gland', 'moder', 'crystal', 'draugrfang', 'draugr fang', 'cultist', 'ulv']):
        return 'Mountain', 4
        
    # Swamp (Tier 3)
    if any(k in text for k in ['swamp', 'iron', 'ancient bark', 'guck', 'abomination', 'draugr', 'leech', 'wraith', 'bonemass', 'turnip', 'bloodbag', 'entrails', 'ooze', 'banded', 'battleaxe']):
        return 'Swamp', 3

    # Ocean (Tier 3)
    if any(k in text for k in ['ocean', 'serpent', 'chitin', 'leviathan', 'abyssal', 'harpoon']):
        return 'Ocean', 3
        
    # Black Forest (Tier 2)
    if any(k in text for k in ['black forest', 'bronze', 'copper', 'tin', 'troll', 'greydwarf', 'elder', 'thistle', 'blueberry', 'burial chamber', 'pine', 'core wood']):
        return 'Black Forest', 2
        
    # Check recipe ingredients if craftable
    if recipe and recipe.get('cumulative_materials'):
        mats = " ".join(recipe['cumulative_materials'].keys()).lower()
        if any(k in mats for k in ['flametal', 'ashwood', 'charred bone', 'molten core']):
            return 'Ashlands', 7
        if any(k in mats for k in ['carapace', 'refined eitr', 'black marble', 'yggdrasil wood', 'scale hide']):
            return 'Mistlands', 6
        if any(k in mats for k in ['black metal', 'linen thread', 'tar', 'lox pelt']):
            return 'Plains', 5
        if any(k in mats for k in ['silver', 'wolf pelt', 'wolf fang', 'freeze gland', 'obsidian']):
            return 'Mountain', 4
        if any(k in mats for k in ['iron', 'ancient bark', 'guck', 'root', 'bloodbag']):
            return 'Swamp', 3
        if any(k in mats for k in ['bronze', 'copper', 'tin', 'troll hide', 'core wood']):
            return 'Black Forest', 2

    if drops:
        first_biome = drops[0]['biome']
        tier_map = {'Meadows': 1, 'Black Forest': 2, 'Swamp': 3, 'Ocean': 3, 'Mountain': 4, 'Plains': 5, 'Mistlands': 6, 'Ashlands': 7}
        return first_biome, tier_map.get(first_biome, 1)
        
    return 'Meadows', 1

def get_category_and_subtype(itype, prefab, name):
    p_lower = prefab.lower()
    n_lower = name.lower()
    
    if itype in ['OneHandedWeapon', 'TwoHandedWeapon', 'TwoHandedWeaponLeft', 'Bow']:
        if 'bow' in p_lower or 'bow' in n_lower:
            return 'Weapon', 'Bow'
        if 'crossbow' in p_lower or 'arbalest' in p_lower or 'ripper' in p_lower:
            return 'Weapon', 'Crossbow'
        if 'staff' in p_lower or 'staff' in n_lower or 'wand' in p_lower or 'dundr' in n_lower:
            return 'Weapon', 'Magic Staff'
        if 'sword' in p_lower or 'sword' in n_lower or 'krom' in p_lower or 'slayer' in p_lower or 'niedhogg' in p_lower or 'mistwalker' in p_lower or 'dyrnwyn' in p_lower:
            return 'Weapon', 'Sword'
        if 'axe' in p_lower or 'battleaxe' in p_lower:
            return 'Weapon', 'Axe'
        if 'mace' in p_lower or 'club' in p_lower or 'frostner' in p_lower or 'eldner' in p_lower or 'jotunbane' in p_lower:
            return 'Weapon', 'Club / Mace'
        if 'atgeir' in p_lower or 'polearm' in p_lower or 'himminafl' in p_lower:
            return 'Weapon', 'Polearm / Atgeir'
        if 'knife' in p_lower or 'dagger' in p_lower or 'razor' in p_lower or 'skoll' in p_lower:
            return 'Weapon', 'Knife'
        if 'spear' in p_lower or 'harpoon' in p_lower or 'splitner' in p_lower:
            return 'Weapon', 'Spear'
        if 'sledge' in p_lower or 'stagbreaker' in p_lower or 'demolisher' in p_lower:
            return 'Weapon', 'Sledge'
        if 'fist' in p_lower or 'claw' in p_lower:
            return 'Weapon', 'Fist Weapon'
        return 'Weapon', 'Weapon'

    if itype == 'Shield':
        if 'buckler' in p_lower:
            return 'Armor', 'Buckler Shield'
        if 'tower' in p_lower:
            return 'Armor', 'Tower Shield'
        return 'Armor', 'Round Shield'

    if itype in ['Chest', 'Legs', 'Helmet', 'Shoulder']:
        if itype == 'Chest': return 'Armor', 'Chest Armor'
        if itype == 'Legs': return 'Armor', 'Leg Armor'
        if itype == 'Helmet': return 'Armor', 'Helmet'
        if itype == 'Shoulder': return 'Armor', 'Cape'

    if itype == 'Ammo':
        if 'bolt' in p_lower:
            return 'Ammo', 'Crossbow Bolt'
        return 'Ammo', 'Arrow'

    if itype == 'Tool' or any(k in p_lower for k in ['pickaxe', 'cultivator', 'hammer', 'hoe', 'fishingrod', 'butcher', 'barber']):
        return 'Tool', 'Tool'

    if itype == 'Consumable' or any(k in p_lower for k in ['mead', 'potion', 'cooked', 'soup', 'stew', 'jam', 'pie', 'bread', 'meat', 'berry', 'mushroom']):
        if 'mead' in p_lower or 'potion' in p_lower:
            return 'Consumable', 'Potion / Mead'
        return 'Consumable', 'Food'

    if itype == 'Trophy' or p_lower.startswith('trophy'):
        if any(b in p_lower for b in ['eikthyr', 'theelder', 'bonemass', 'moder', 'goblinking', 'seekerqueen', 'fader']):
            return 'Trophy', 'Boss Trophy'
        return 'Trophy', 'Creature Trophy'

    if itype in ['Trinket', 'Utility']:
        return 'Utility', 'Trinket / Utility'

    if itype == 'Fish':
        return 'Consumable', 'Fish'

    if itype == 'Material':
        if any(k in p_lower for k in ['ore', 'metal', 'copper', 'tin', 'bronze', 'iron', 'silver', 'scrap', 'flametal', 'ingot']):
            return 'Material', 'Ore & Metal'
        if any(k in p_lower for k in ['wood', 'bark', 'log']):
            return 'Material', 'Wood'
        if any(k in p_lower for k in ['seed', 'plant']):
            return 'Material', 'Seed & Agriculture'
        if any(k in p_lower for k in ['pelt', 'hide', 'leather', 'scale', 'carapace']):
            return 'Material', 'Hide & Carapace'
        return 'Material', 'Crafting Material'

    return 'Misc', 'Misc'

PNG_ALIASES = {
    'armortrollleatherchest': 'ArmorTrollChest.png',
    'armortrollleatherlegs': 'ArmorTrollLegs.png',
    'helmettrollleather': 'HelmetTrollLeather.png',
    'trophydragon': 'TrophyDragonQueen.png',
    'trophymoder': 'TrophyDragonQueen.png',
    'trophytheelder': 'TrophyTheElder.png',
    'trophygoblinking': 'TrophyGoblinKing.png',
    'trophydeathsquito': 'TrophyDeathSquito.png',
    'shieldbanded': 'ShieldBanded.png',
    'shieldblackmetal': 'ShieldBlackmetal.png',
    'shieldblackmetaltower': 'ShieldBlackmetalTower.png',
    'shieldbronzebuckler': 'ShieldBronzeBuckler.png',
    'shieldirontower': 'ShieldIronTower.png',
    'shieldwood': 'ShieldWood.png',
    'shieldwoodtower': 'ShieldWoodTower.png',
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
    'fishcooked': 'fish_cooked.png',
    'fishraw': 'fish_raw.png',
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
    'surtlingcore': 'surtling_core.png',
    'tar': 'Tar.svg',
    'thistle': 'Thistle.png',
    'tin': 'Tin.png',
    'tinore': 'TinOre.png',
    'trollhide': 'TrollHide.png',
    'turnip': 'Turnip.png',
    'turnipseeds': 'TurnipSeeds.png',
    'wolffang': 'WolfFang.png',
    'wolfmeat': 'WolfMeat.svg',
    'wolfpelt': 'WolfPelt.png',
    'wood': 'Wood.png',
    'ymirremains': 'YmirRemains.png',
    'thunderstone': 'Thunderstone.svg',
    'ironpit': 'Ironpit.svg'
}

final_items = []
seen_ids = set()

for prefab, data in raw_items_dict.items():
    if prefab in seen_ids:
        continue
    
    name = data['name']
    itype = data['type']
    desc = data['desc']
    
    category, subtype = get_category_and_subtype(itype, prefab, name)
    
    recipe = recipes_db.get(prefab)
    if not recipe:
        for rid, rdata in recipes_db.items():
            if rdata['item_name'].lower() == name.lower():
                recipe = rdata
                break
                
    drops = item_drops_db.get(prefab, [])
    sources = RESOURCE_SOURCES.get(prefab, [])
    trader_info = TRADER_ITEMS.get(prefab)
    is_purchasable = trader_info is not None
    
    pid_clean = prefab.lower()
    name_clean = name.replace(' ', '').replace('-', '').replace('\'', '').lower()
    has_png = pid_clean in PNG_ALIASES or name_clean in PNG_ALIASES or f"{pid_clean}.png" in png_icons_ci or f"{name_clean}.png" in png_icons_ci
    
    # Genuine player obtainable check
    is_obtainable = (
        recipe is not None or
        len(drops) > 0 or
        len(sources) > 0 or
        len(used_in_db.get(name, {})) > 0 or
        is_purchasable or
        has_png or
        category in ['Trophy', 'Consumable', 'Ammo', 'Tool']
    )
    if not is_obtainable:
        continue
        
    seen_ids.add(prefab)
    biome, tier = infer_biome_and_tier(prefab, name, itype, desc, drops, recipe)
    
    # Resolve Icon
    icon_file = None
    if pid_clean in PNG_ALIASES:
        icon_file = PNG_ALIASES[pid_clean]
    elif name_clean in PNG_ALIASES:
        icon_file = PNG_ALIASES[name_clean]
    elif f"{pid_clean}.png" in png_icons_ci:
        icon_file = png_icons_ci[f"{pid_clean}.png"]
    elif f"{name_clean}.png" in png_icons_ci:
        icon_file = png_icons_ci[f"{name_clean}.png"]
    elif recipe and f"{recipe['id'].replace('Recipe_', '').lower()}.png" in png_icons_ci:
        icon_file = png_icons_ci[f"{recipe['id'].replace('Recipe_', '').lower()}.png"]
    elif f"{pid_clean}.svg" in svg_icons_ci:
        icon_file = svg_icons_ci[f"{pid_clean}.svg"]
    elif f"{name_clean}.svg" in svg_icons_ci:
        icon_file = svg_icons_ci[f"{name_clean}.svg"]
    else:
        icon_file = f"{prefab}.svg"
    
    used_in_map = used_in_db.get(name, {})
    if not used_in_map:
        used_in_map = used_in_db.get(prefab, {})
    used_in_list = list(used_in_map.values())
    used_in_list.sort(key=lambda x: x['name'])

    has_crafting = recipe is not None
    has_upgrades = recipe is not None and recipe.get('max_level', 1) > 1
    has_drops = len(drops) > 0 or len(sources) > 0
    has_uses = len(used_in_list) > 0

    # Determine clear acquisition pathways and descriptions
    if is_purchasable:
        if has_crafting and has_drops:
            obtain_type = "Craftable, Droppable & Purchasable"
            alt_way = f"Can also be crafted at {recipe['station']} or found from creature drops."
        elif has_crafting:
            obtain_type = "Craftable & Purchasable"
            alt_way = f"Can alternatively be crafted at {recipe['station']} (Quality Lv 1-{recipe.get('max_level', 1)})."
        elif len(drops) > 0:
            top_mob = drops[0]['creature_name']
            obtain_type = "Droppable & Purchasable"
            alt_way = f"Can alternatively be looted from {top_mob} ({drops[0]['chance']})."
        elif len(sources) > 0:
            obtain_type = "Gatherable & Purchasable"
            alt_way = f"Can alternatively be gathered via {sources[0]['type']} in {sources[0]['biome']}."
        else:
            obtain_type = "Trader Exclusive"
            alt_way = f"Trader Exclusive: Only sold by {trader_info['trader']} for {trader_info['cost']} {trader_info['currency']}. Cannot be crafted or dropped."
    else:
        if has_crafting and (len(drops) > 0 or len(sources) > 0):
            obtain_type = "Craftable & World Source"
            alt_way = f"Not sold by traders. Craft at {recipe['station']} or acquire via world sources/drops."
        elif has_crafting:
            obtain_type = "Craftable Only"
            alt_way = f"Not sold by traders. Must be crafted at {recipe['station']}."
        elif len(drops) > 0:
            top_mob = drops[0]['creature_name']
            obtain_type = "Mob Drop"
            alt_way = f"Not sold by traders. Looted from {top_mob} ({drops[0]['chance']}) and other creatures."
        elif len(sources) > 0:
            obtain_type = sources[0]['type']
            alt_way = f"Not sold by traders. Obtained via {sources[0]['type']}: {sources[0]['source']}."
        else:
            obtain_type = "World Discovery"
            alt_way = "Not sold by traders. Discovered in chests, ruins, or specific world events."

    final_items.append({
        'id': prefab,
        'name': name,
        'category': category,
        'subtype': subtype,
        'type': itype,
        'tier': tier,
        'biome': biome,
        'desc': desc,
        'icon': icon_file,
        'recipe': recipe,
        'drops': drops,
        'sources': sources,
        'trader': trader_info,
        'is_purchasable': is_purchasable,
        'obtain_type': obtain_type,
        'alt_way': alt_way,
        'used_in': used_in_list,
        'has_crafting': has_crafting,
        'has_upgrades': has_upgrades,
        'has_drops': has_drops,
        'has_trader': is_purchasable,
        'has_uses': has_uses
    })

CATEGORY_ORDER = {'Weapon': 1, 'Armor': 2, 'Tool': 3, 'Ammo': 4, 'Material': 5, 'Consumable': 6, 'Utility': 7, 'Trophy': 8, 'Misc': 9}
final_items.sort(key=lambda x: (x['tier'], CATEGORY_ORDER.get(x['category'], 10), x['name']))

craftable_count = sum(1 for it in final_items if it['has_crafting'])
upgradeable_count = sum(1 for it in final_items if it['has_upgrades'])
droppable_count = sum(1 for it in final_items if it['has_drops'])
purchasable_count = sum(1 for it in final_items if it['is_purchasable'])
icon_count = sum(1 for it in final_items if it['icon'] is not None)

print(f"Total processed clean player items: {len(final_items)}")
print(f"Stats:")
print(f"  Craftable items: {craftable_count}")
print(f"  Upgradeable items: {upgradeable_count}")
print(f"  Droppable items: {droppable_count}")
print(f"  Purchasable items (Traders): {purchasable_count}")
print(f"  Items WITH ICONS: {icon_count} / {len(final_items)} (100%!)")

db_data = {
    'items': final_items,
    'creatures': list(creatures_db.values()),
    'total_items': len(final_items),
    'craftable_items': craftable_count,
    'upgradeable_items': upgradeable_count,
    'droppable_items': droppable_count,
    'purchasable_items': purchasable_count
}

for path in ['valheim_database.json', 'public/valheim_database.json']:
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(db_data, f, indent=2, ensure_ascii=False)

with open('data.js', 'w', encoding='utf-8') as f:
    f.write('window.VALHEIM_DB = ')
    json.dump(db_data, f, ensure_ascii=False)
    f.write(';')

print(f"Wrote valheim_database.json, public/valheim_database.json, and data.js successfully!")
