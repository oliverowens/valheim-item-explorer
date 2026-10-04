import os
import json

print("Generating rich SVG icons for Valheim items...")

os.makedirs('icons', exist_ok=True)
os.makedirs('public/icons', exist_ok=True)

# Biome Theme Color Palettes
BIOME_THEMES = {
    'Meadows': {'primary': '#10b981', 'secondary': '#059669', 'accent': '#6ee7b7', 'glow': 'rgba(16,185,129,0.4)'},
    'Black Forest': {'primary': '#3b82f6', 'secondary': '#1d4ed8', 'accent': '#93c5fd', 'glow': 'rgba(59,130,246,0.4)'},
    'Swamp': {'primary': '#84cc16', 'secondary': '#4d7c0f', 'accent': '#bef264', 'glow': 'rgba(132,204,22,0.4)'},
    'Mountain': {'primary': '#38bdf8', 'secondary': '#0284c7', 'accent': '#bae6fd', 'glow': 'rgba(56,189,248,0.4)'},
    'Plains': {'primary': '#f59e0b', 'secondary': '#b45309', 'accent': '#fde68a', 'glow': 'rgba(245,158,11,0.4)'},
    'Mistlands': {'primary': '#c084fc', 'secondary': '#7e22ce', 'accent': '#f3e8ff', 'glow': 'rgba(192,132,252,0.4)'},
    'Ashlands': {'primary': '#ef4444', 'secondary': '#b91c1c', 'accent': '#fca5a5', 'glow': 'rgba(239,68,68,0.4)'},
    'Ocean': {'primary': '#06b6d4', 'secondary': '#0e7490', 'accent': '#a5f3fc', 'glow': 'rgba(6,182,212,0.4)'}
}

def get_theme(biome):
    return BIOME_THEMES.get(biome, BIOME_THEMES['Meadows'])

def make_sword_svg(theme, element=None):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    elem_glow = '#ff4500' if 'fire' in str(element).lower() else ('#00f5ff' if 'frost' in str(element).lower() else c1)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="blade" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="50%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
    <linearGradient id="hilt" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffd700"/>
      <stop offset="100%" stop-color="#8b5a2b"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feComposite in="SourceGraphic" in2="blur" operator="over"/>
    </filter>
  </defs>
  <!-- Aura glow -->
  <path d="M42 6 L48 12 L22 46 L16 40 Z" fill="{elem_glow}" opacity="0.3" filter="url(#glow)"/>
  <!-- Blade -->
  <path d="M42 8 L48 14 L22 46 L18 42 Z" fill="url(#blade)" stroke="{ca}" stroke-width="1"/>
  <path d="M45 11 L20 44" stroke="#ffffff" stroke-width="1" opacity="0.6"/>
  <!-- Fuller / Rune -->
  <path d="M40 14 L24 38" stroke="{elem_glow}" stroke-width="1.5" stroke-linecap="round"/>
  <!-- Crossguard -->
  <path d="M14 36 L26 48 L23 51 L11 39 Z" fill="url(#hilt)" stroke="#ffe082" stroke-width="0.8"/>
  <circle cx="18.5" cy="43.5" r="2.5" fill="{elem_glow}"/>
  <!-- Grip -->
  <path d="M15 47 L9 53" stroke="#4a3525" stroke-width="3.5" stroke-linecap="round"/>
  <!-- Pommel -->
  <circle cx="7" cy="55" r="3.5" fill="url(#hilt)" stroke="#ffe082" stroke-width="0.8"/>
  <circle cx="7" cy="55" r="1.5" fill="{elem_glow}"/>
</svg>'''

def make_staff_svg(theme, element=None):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <radialGradient id="orb" cx="40%" cy="40%" r="60%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="40%" stop-color="{ca}"/>
      <stop offset="80%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </radialGradient>
    <filter id="staff-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feComposite in="SourceGraphic" in2="blur" operator="over"/>
    </filter>
  </defs>
  <!-- Glowing magical aura -->
  <circle cx="46" cy="18" r="12" fill="{c1}" opacity="0.45" filter="url(#staff-glow)"/>
  <!-- Wooden Shaft -->
  <path d="M14 54 Q 28 36 42 22" stroke="#5c4033" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M14 54 Q 28 36 42 22" stroke="#8b5a2b" stroke-width="2" stroke-linecap="round"/>
  <!-- Twisting vines -->
  <path d="M18 48 Q 24 40 32 32" stroke="{ca}" stroke-width="1.2" fill="none"/>
  <!-- Prongs holding orb -->
  <path d="M38 24 Q 44 26 48 24" stroke="#d4af37" stroke-width="2" fill="none"/>
  <path d="M42 16 Q 44 22 40 26" stroke="#d4af37" stroke-width="2" fill="none"/>
  <!-- Magic Orb -->
  <circle cx="46" cy="18" r="7.5" fill="url(#orb)" stroke="#ffffff" stroke-width="1"/>
  <!-- Floating rune sparks -->
  <circle cx="54" cy="12" r="1.5" fill="#ffffff" filter="url(#staff-glow)"/>
  <circle cx="38" cy="12" r="1" fill="{ca}"/>
  <circle cx="56" cy="22" r="1" fill="{ca}"/>
</svg>'''

def make_bow_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="wood" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="50%" stop-color="#8b5a2b"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Bow Stave -->
  <path d="M14 50 Q 52 46 50 14 Q 46 22 36 34 Q 22 46 14 50 Z" fill="url(#wood)" stroke="{ca}" stroke-width="0.8"/>
  <!-- Bowstring -->
  <line x1="14" y1="50" x2="50" y2="14" stroke="#e2e8f0" stroke-width="1.2" stroke-dasharray="0"/>
  <!-- Arrow -->
  <line x1="18" y1="46" x2="44" y2="20" stroke="#f8fafc" stroke-width="1.8"/>
  <polygon points="44,20 48,16 42,18" fill="{ca}"/>
  <!-- Fletching -->
  <path d="M18 46 L14 48 L16 44 Z" fill="{c1}"/>
</svg>'''

def make_axe_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="blade" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="50%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Shaft -->
  <line x1="14" y1="52" x2="44" y2="18" stroke="#6b4423" stroke-width="4.5" stroke-linecap="round"/>
  <line x1="14" y1="52" x2="44" y2="18" stroke="#9a6735" stroke-width="2" stroke-linecap="round"/>
  <!-- Axe Head -->
  <path d="M38 14 Q 48 10 54 18 Q 50 28 36 28 Z" fill="url(#blade)" stroke="{ca}" stroke-width="1"/>
  <path d="M42 16 Q 50 16 52 20" stroke="#ffffff" stroke-width="1" fill="none" opacity="0.6"/>
  <!-- Bindings -->
  <rect x="36" y="20" width="6" height="5" rx="1" fill="#d4af37" transform="rotate(-40 39 22)"/>
</svg>'''

def make_shield_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <radialGradient id="shield-grad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="60%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </radialGradient>
  </defs>
  <!-- Outer rim -->
  <circle cx="32" cy="32" r="24" fill="#334155" stroke="{ca}" stroke-width="2"/>
  <!-- Inner shield face -->
  <circle cx="32" cy="32" r="21" fill="url(#shield-grad)"/>
  <!-- Wood planks lines -->
  <line x1="15" y1="32" x2="49" y2="32" stroke="#1e293b" stroke-width="1.2" opacity="0.6"/>
  <line x1="20" y1="20" x2="44" y2="44" stroke="#1e293b" stroke-width="1.2" opacity="0.6"/>
  <line x1="20" y1="44" x2="44" y2="20" stroke="#1e293b" stroke-width="1.2" opacity="0.6"/>
  <!-- Center Boss (Metal) -->
  <circle cx="32" cy="32" r="7" fill="#f8fafc" stroke="#64748b" stroke-width="1.5"/>
  <circle cx="32" cy="32" r="3.5" fill="{c2}"/>
</svg>'''

def make_armor_svg(theme, subtype='Chest'):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    if 'helmet' in subtype.lower():
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="helm" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="50%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Spangenhelm Cap -->
  <path d="M16 36 C 16 18, 48 18, 48 36 Z" fill="url(#helm)" stroke="{ca}" stroke-width="1.5"/>
  <!-- Center ridge -->
  <line x1="32" y1="18" x2="32" y2="46" stroke="#f1f5f9" stroke-width="2"/>
  <!-- Brow band -->
  <rect x="14" y="34" width="36" height="5" rx="1.5" fill="#d4af37" stroke="{ca}" stroke-width="1"/>
  <!-- Nasal guard / Eye spectacles -->
  <path d="M26 39 Q 32 44 38 39 L 34 48 L 30 48 Z" fill="url(#helm)" stroke="#d4af37" stroke-width="1"/>
</svg>'''
    elif 'legs' in subtype.lower():
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="legs" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="60%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Waist -->
  <rect x="20" y="16" width="24" height="6" rx="2" fill="#8b5a2b" stroke="{ca}" stroke-width="1"/>
  <!-- Left Leg -->
  <path d="M22 22 L 20 48 L 27 48 L 29 22 Z" fill="url(#legs)" stroke="{ca}" stroke-width="1"/>
  <!-- Right Leg -->
  <path d="M35 22 L 37 48 L 44 48 L 42 22 Z" fill="url(#legs)" stroke="{ca}" stroke-width="1"/>
  <!-- Knee cops -->
  <circle cx="24.5" cy="34" r="3" fill="#d4af37"/>
  <circle cx="39.5" cy="34" r="3" fill="#d4af37"/>
</svg>'''
    else: # Chest
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="chest" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="50%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Cuirass Body -->
  <path d="M18 16 L 24 14 L 32 18 L 40 14 L 46 16 L 48 38 L 40 48 L 24 48 L 16 38 Z" fill="url(#chest)" stroke="{ca}" stroke-width="1.5"/>
  <!-- Shoulder Guards -->
  <rect x="14" y="15" width="8" height="5" rx="1.5" fill="#d4af37"/>
  <rect x="42" y="15" width="8" height="5" rx="1.5" fill="#d4af37"/>
  <!-- Chest Emblem / Plates -->
  <path d="M32 22 L 38 32 L 32 42 L 26 32 Z" fill="none" stroke="#f8fafc" stroke-width="1.5" opacity="0.7"/>
  <circle cx="32" cy="32" r="2.5" fill="{ca}"/>
</svg>'''

def make_food_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="stew" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="60%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Bowl Base -->
  <path d="M14 28 C 14 46, 50 46, 50 28 Z" fill="#475569" stroke="#64748b" stroke-width="2"/>
  <!-- Stew Surface -->
  <ellipse cx="32" cy="28" rx="18" ry="6" fill="url(#stew)"/>
  <!-- Stew bits / Garnish -->
  <circle cx="28" cy="28" r="2" fill="#ffffff" opacity="0.8"/>
  <circle cx="36" cy="27" r="2.5" fill="#f59e0b"/>
  <circle cx="32" cy="30" r="1.8" fill="#10b981"/>
  <!-- Steam rising -->
  <path d="M26 20 Q 24 14 28 10" stroke="#f1f5f9" stroke-width="1.5" stroke-linecap="round" fill="none" opacity="0.6"/>
  <path d="M36 20 Q 38 14 34 10" stroke="#f1f5f9" stroke-width="1.5" stroke-linecap="round" fill="none" opacity="0.6"/>
</svg>'''

def make_potion_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="liquid" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="70%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
    <filter id="liq-glow">
      <feGaussianBlur stdDeviation="2"/>
    </filter>
  </defs>
  <!-- Cork -->
  <rect x="29" y="10" width="6" height="5" rx="1" fill="#8b5a2b" stroke="#5c4033" stroke-width="0.8"/>
  <!-- Neck -->
  <rect x="28" y="15" width="8" height="7" fill="rgba(255,255,255,0.2)" stroke="#94a3b8" stroke-width="1.2"/>
  <!-- Bottle body -->
  <circle cx="32" cy="36" r="16" fill="rgba(255,255,255,0.15)" stroke="#94a3b8" stroke-width="1.5"/>
  <!-- Liquid glow -->
  <circle cx="32" cy="38" r="12" fill="{c1}" opacity="0.4" filter="url(#liq-glow)"/>
  <!-- Liquid surface -->
  <path d="M18 36 C 22 34, 42 34, 46 36 C 46 44, 42 50, 32 50 C 22 50, 18 44, 18 36 Z" fill="url(#liquid)"/>
  <!-- Bubble highlights -->
  <circle cx="28" cy="40" r="1.5" fill="#ffffff" opacity="0.8"/>
  <circle cx="35" cy="44" r="1" fill="#ffffff" opacity="0.8"/>
  <circle cx="33" cy="38" r="2" fill="#ffffff" opacity="0.9"/>
  <!-- Glass reflection streak -->
  <path d="M22 28 A 12 12 0 0 1 28 24" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round" fill="none" opacity="0.5"/>
</svg>'''

def make_ore_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="ore1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="60%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <!-- Mineral rock chunk -->
  <polygon points="14,38 22,20 40,16 52,28 46,46 26,48" fill="#334155" stroke="#475569" stroke-width="1.5"/>
  <!-- Sparkling mineral crystals -->
  <polygon points="22,20 32,24 26,36 18,28" fill="url(#ore1)" stroke="{ca}" stroke-width="1"/>
  <polygon points="32,24 40,16 44,26 36,32" fill="{ca}" stroke="#ffffff" stroke-width="0.8"/>
  <polygon points="36,32 44,26 52,28 46,40 38,38" fill="url(#ore1)" stroke="{c1}" stroke-width="0.8"/>
  <polygon points="26,36 36,38 34,46 26,48" fill="{c2}" stroke="{ca}" stroke-width="0.8"/>
  <!-- Crystal shine -->
  <circle cx="32" cy="24" r="1.5" fill="#ffffff"/>
  <circle cx="40" cy="16" r="1.5" fill="#ffffff"/>
</svg>'''

def make_trophy_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="plaque" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8b5a2b"/>
      <stop offset="100%" stop-color="#4a3525"/>
    </linearGradient>
  </defs>
  <!-- Wooden Mount Plaque -->
  <polygon points="32,10 48,16 48,46 32,54 16,46 16,16" fill="url(#plaque)" stroke="#d4af37" stroke-width="1.5"/>
  <!-- Horns / Antlers -->
  <path d="M26 26 Q 16 18 12 12 Q 16 16 22 22" stroke="{ca}" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <path d="M38 26 Q 48 18 52 12 Q 48 16 42 22" stroke="{ca}" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <!-- Skull Face -->
  <path d="M24 24 C 24 20, 40 20, 40 24 L 38 38 C 38 42, 26 42, 26 38 Z" fill="#f8fafc" stroke="#94a3b8" stroke-width="1"/>
  <!-- Glowing Eye Sockets -->
  <circle cx="28" cy="28" r="2.5" fill="{c1}"/>
  <circle cx="36" cy="28" r="2.5" fill="{c1}"/>
  <!-- Teeth / Snout -->
  <rect x="29" y="36" width="6" height="3" rx="1" fill="#cbd5e1"/>
</svg>'''

def make_generic_rune_svg(theme):
    c1, c2, ca = theme['primary'], theme['secondary'], theme['accent']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="rune-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{ca}"/>
      <stop offset="50%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
    <filter id="rune-glow">
      <feGaussianBlur stdDeviation="2"/>
    </filter>
  </defs>
  <!-- Rune stone background -->
  <polygon points="32,8 52,22 46,50 18,50 12,22" fill="#1e293b" stroke="{ca}" stroke-width="1.5"/>
  <!-- Glowing Rune Symbol -->
  <path d="M32 16 L 32 44 M 32 20 L 42 26 L 32 32 M 32 24 L 22 30 L 32 36" fill="none" stroke="{c1}" stroke-width="3" stroke-linecap="round" opacity="0.4" filter="url(#rune-glow)"/>
  <path d="M32 16 L 32 44 M 32 20 L 42 26 L 32 32 M 32 24 L 22 30 L 32 36" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
</svg>'''

# Load database items
with open('public/valheim_database.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

# Existing PNG icons on disk
existing_icons = set(f.lower() for f in os.listdir('icons') if f.endswith('.png'))
print(f"Existing PNG icons on disk: {len(existing_icons)}")

generated_svg_count = 0

for item in db['items']:
    pid = item['id']
    name = item['name']
    cat = item.get('category', 'Misc')
    sub = item.get('subtype', '')
    biome = item.get('biome', 'Meadows')
    
    # Check if PNG exists
    k1 = pid.lower() + '.png'
    k2 = name.lower().replace(' ', '').replace('-', '').replace('\'', '') + '.png'
    
    if k1 in existing_icons or k2 in existing_icons:
        continue # Already has authentic PNG
        
    theme = get_theme(biome)
    svg_filename = f"{pid}.svg"
    svg_path = os.path.join('icons', svg_filename)
    pub_svg_path = os.path.join('public/icons', svg_filename)

    svg_content = None
    sub_lower = sub.lower()
    cat_lower = cat.lower()

    if 'sword' in sub_lower:
        svg_content = make_sword_svg(theme, element=name)
    elif 'staff' in sub_lower:
        svg_content = make_staff_svg(theme, element=name)
    elif 'bow' in sub_lower or 'crossbow' in sub_lower:
        svg_content = make_bow_svg(theme)
    elif 'axe' in sub_lower:
        svg_content = make_axe_svg(theme)
    elif 'shield' in sub_lower:
        svg_content = make_shield_svg(theme)
    elif cat_lower == 'armor':
        svg_content = make_armor_svg(theme, subtype=sub)
    elif cat_lower == 'consumable':
        if 'potion' in sub_lower or 'mead' in sub_lower:
            svg_content = make_potion_svg(theme)
        else:
            svg_content = make_food_svg(theme)
    elif 'ore' in sub_lower or 'metal' in sub_lower:
        svg_content = make_ore_svg(theme)
    elif cat_lower == 'trophy':
        svg_content = make_trophy_svg(theme)
    else:
        svg_content = make_generic_rune_svg(theme)

    with open(svg_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)
    with open(pub_svg_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)

    generated_svg_count += 1

print(f"Generated {generated_svg_count} rich full-color SVG icons!")
print(f"Total icons in icons/: {len(os.listdir('icons'))}")
