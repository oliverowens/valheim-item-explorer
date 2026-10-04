# Valheim Item Explorer ⚔️🌲

A modern, slick, responsive web explorer for **Valheim** covering items, crafting recipes, quality upgrade costs (Level 1–4), creature drop rates with combat profiles, and reverse recipe lookup.

---

## 🌟 Features

### 1. Comprehensive Valheim Catalog (885 Legitimate Player Items)
- Covers all progression tiers from **Meadows** through the latest **Mistlands** and **Ashlands** updates.
- Categorized into **Weapons** (Swords, Bows, Crossbows, Magic Staves, Polearms/Atgeirs, Axes, Clubs/Maces, Knives, Spears, Sledges), **Armor** (Helmets, Chests, Legs, Capes, Shields), **Ammo**, **Tools**, **Materials & Ores**, **Food & Potions**, and **Trophies**.
- Authentic game icons with procedural biome-glow SVG fallbacks so every item has a visual identity (100% icon coverage).

### 2. Crafting Stations & Upgrade Breakdown (Level 1 → 4)
- **Workstations**: Identifies required station (**Workbench**, **Forge**, **Cauldron**, **Black Forge**, **Galdr Table**, **Food Prep Table**, **Mead Ketill**, **Stonecutter**, **Artisan Table**, **Inventory**).
- **Interactive Upgrade Slider / Tabs**: View base craft requirements and upgrade costs per quality level (Lv 1, 2, 3, 4).
- **Cumulative Upgrade Calculator**: Precomputes the grand total raw materials required to forge and max out an item.
- **Clickable Ingredients**: Click any ingredient to jump straight to that item in the database.

### 3. Creature Drops & Gathering Sources
- **Drop Chances & Quantities**: Shows exact drop rates (e.g., *Abomination: Root (5x, 100%), Trophy (50%), Guck (3-5x)*).
- **Combat Profiles**: Displays creature damage weaknesses, resistances, and immunities (e.g. *Weak to Fire, Resistant to Blunt, Poison Immune*).
- **Environmental Sources**: Locations and tools for un-dropped resources (e.g., *Copper & Tin Deposits, Muddy Scrap Piles, Silver Veins, Obsidian, Soft Tissue, Flametal Pillars*).

### 4. Reverse Recipe Lookup ("Used In")
- Answer the question: *"I have 50 Chitin / Iron / Eitr — what can I make with it?"*
- Displays all items crafted with that material, base amounts, and max upgrade costs.

### 5. Interactive Crafting Planner & Shopping List
- Add items to your plan with target upgrade levels (e.g., *Draugr Fang Lv 4 + Wolf Armor Chest Lv 4*).
- Aggregates all raw materials into a consolidated checklist.
- Check off materials as you farm in-game.
- Copy your shopping list to clipboard as a Markdown checklist.

### 6. Modern Norse Gaming UI
- Dark Nordic glassmorphism aesthetic with glowing runes and biome-coded accent lighting.
- Valheim game typography (`Norsebold`).
- Fast instant search (`/` or `Ctrl+K`), biome filter pills, category buttons, quick filters.
- Dual view modes: **Visual Card Grid** & **Dense Power-User Table**.
- One-click copy for in-game console commands: `/spawn <Prefab>`.

---

## 🚀 Running Locally

The app is currently running live at:
**[http://localhost:8080](http://localhost:8080)**

To run or restart the server manually at any time:
```powershell
python -m http.server 8080
```
Or open [`index.html`](file:///c:/Users/oz/Documents/antigravity/cool-einstein/index.html) directly in any browser (all data is pre-bundled in `data.js` for offline use without CORS limitations).
