// Valheim Item Explorer - Interactive Application
(function() {
  'use strict';

  // State
  let allItems = [];
  let allCreatures = [];
  let filteredItems = [];
  let currentBiome = 'All';
  let currentCategory = 'All';
  let currentStation = 'All';
  let currentSort = 'tier-asc';
  let searchQuery = '';
  let filterCraftableOnly = false;
  let filterUpgradeableOnly = false;
  let filterDroppableOnly = false;
  let filterPurchasableOnly = false;
  let filterFavoritesOnly = false;
  let viewMode = 'grid'; // 'grid' | 'table'

  let displayedCount = 48;
  const BATCH_SIZE = 48;

  let favorites = new Set(JSON.parse(localStorage.getItem('valheim_favorites') || '[]'));
  let plannerItems = JSON.parse(localStorage.getItem('valheim_planner') || '[]');
  let plannerChecked = new Set(JSON.parse(localStorage.getItem('valheim_planner_checked') || '[]'));
  let soundEnabled = localStorage.getItem('valheim_sound') === 'true';

  // DOM Elements
  const searchInput = document.getElementById('search-input');
  const searchClearBtn = document.getElementById('search-clear-btn');
  const biomeFilterBar = document.getElementById('biome-filter-bar');
  const categoryFilters = document.getElementById('category-filters');
  const stationSelect = document.getElementById('station-select');
  const stationPillContainer = document.getElementById('station-pill-container');
  const stationPillBtn = document.getElementById('station-pill-btn');
  const stationPillIcon = document.getElementById('station-pill-icon');
  const stationPillLabel = document.getElementById('station-pill-label');
  const stationPillClear = document.getElementById('station-pill-clear');
  const stationDropdownMenu = document.getElementById('station-dropdown-menu');

  const STATION_METADATA = {
    'All': { label: 'All Crafting Stations', icon: 'icons/workbench.png' },
    'Workbench': { label: 'Workbench', icon: 'icons/workbench.png' },
    'Forge': { label: 'Forge', icon: 'icons/forge.png' },
    'Cauldron': { label: 'Cauldron', icon: 'icons/cauldron.png' },
    'Black Forge': { label: 'Black Forge', icon: 'icons/forge_ext1.png' },
    'Galdr Table': { label: 'Galdr Table', icon: 'icons/table.png' },
    'Food Preparation Table': { label: 'Food Prep Table', icon: 'icons/table.png' },
    'Mead Ketill': { label: 'Mead Ketill', icon: 'icons/cauldron.png' },
    'Inventory / Hand': { label: 'Inventory / Hand', icon: 'assets/workstation-level-icon.png' }
  };
  const sortSelect = document.getElementById('sort-select');
  const itemsContainer = document.getElementById('items-container');
  const resultsCount = document.getElementById('results-count');
  const loadMoreBtn = document.getElementById('load-more-btn');
  const loadMoreContainer = document.getElementById('load-more-container');
  const viewGridBtn = document.getElementById('view-grid-btn');
  const viewTableBtn = document.getElementById('view-table-btn');
  const favFilterToggle = document.getElementById('fav-filter-toggle');
  const toastNotice = document.getElementById('toast-notice');

  // Modal elements
  const itemModal = document.getElementById('item-modal');
  const modalCloseBtn = document.getElementById('modal-close-btn');

  // Planner elements
  const plannerDrawer = document.getElementById('planner-drawer');
  const drawerOverlay = document.getElementById('drawer-overlay');
  const openPlannerBtn = document.getElementById('open-planner-btn');
  const closePlannerBtn = document.getElementById('close-planner-btn');
  const plannerCountBadge = document.getElementById('planner-count-badge');
  const plannerItemsList = document.getElementById('planner-items-list');
  const plannerTotalsList = document.getElementById('planner-totals-list');
  const clearPlannerBtn = document.getElementById('clear-planner-btn');
  const copyPlannerBtn = document.getElementById('copy-planner-btn');

  // Audio Context for Rune Clicks
  let audioCtx = null;
  function playClickSound(freq = 440, type = 'sine') {
    if (!soundEnabled) return;
    try {
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      gain.gain.setValueAtTime(0.04, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.12);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 0.12);
    } catch(e) {}
  }

  // Toast notification
  let toastTimeout = null;
  function showToast(message) {
    if (toastTimeout) clearTimeout(toastTimeout);
    toastNotice.textContent = message;
    toastNotice.classList.add('show');
    toastTimeout = setTimeout(() => {
      toastNotice.classList.remove('show');
    }, 2400);
  }

  // Tier Colors
  const BIOME_COLORS = {
    'Meadows': '#10b981',
    'Black Forest': '#3b82f6',
    'Swamp': '#84cc16',
    'Mountain': '#38bdf8',
    'Plains': '#f59e0b',
    'Mistlands': '#c084fc',
    'Ashlands': '#ef4444',
    'Ocean': '#06b6d4'
  };

  const BIOME_GLOWS = {
    'Meadows': 'rgba(16, 185, 129, 0.25)',
    'Black Forest': 'rgba(59, 130, 246, 0.25)',
    'Swamp': 'rgba(132, 204, 22, 0.25)',
    'Mountain': 'rgba(56, 189, 248, 0.25)',
    'Plains': 'rgba(245, 158, 11, 0.25)',
    'Mistlands': 'rgba(192, 132, 252, 0.25)',
    'Ashlands': 'rgba(239, 68, 68, 0.25)',
    'Ocean': 'rgba(6, 182, 212, 0.25)'
  };

  // Dynamic SVG Icon Generator
  function getSvgIcon(subtype, category, color = '#e5a93b') {
    const s = subtype ? subtype.toLowerCase() : '';
    const c = category ? category.toLowerCase() : '';

    if (s.includes('sword')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M14.5 4l5 5L7 21.5 2 22l.5-5L14.5 4z"/>
        <path d="M12 6.5l5.5 5.5"/>
        <path d="M4 20l4-4"/>
        <path d="M17 2l5 5"/>
      </svg>`;
    }
    if (s.includes('bow')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M3 21C6 14 14 6 21 3"/>
        <path d="M3 21l3-8M21 3l-8 3"/>
        <line x1="3" y1="21" x2="21" y2="3"/>
      </svg>`;
    }
    if (s.includes('crossbow')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M3 12h18M12 3v18"/>
        <path d="M6 7l6 5-6 5M18 7l-6 5 6 5"/>
      </svg>`;
    }
    if (s.includes('staff')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M5 21L17 5"/>
        <circle cx="18" cy="4" r="3" fill="${color}" fill-opacity="0.2"/>
        <path d="M15 7l2-2M19 3l2 2"/>
      </svg>`;
    }
    if (s.includes('axe')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M4 20L17 7"/>
        <path d="M14 4c3 0 6 2 7 5-2 3-5 3-7 1z"/>
      </svg>`;
    }
    if (s.includes('mace') || s.includes('club') || s.includes('sledge')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M4 20L14 10"/>
        <rect x="13" y="4" width="7" height="7" rx="1.5" transform="rotate(45 16.5 7.5)" fill="${color}" fill-opacity="0.2"/>
      </svg>`;
    }
    if (s.includes('spear') || s.includes('polearm') || s.includes('atgeir')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <line x1="3" y1="21" x2="19" y2="5"/>
        <path d="M18 2l4 4-7 2 1-7z" fill="${color}" fill-opacity="0.2"/>
      </svg>`;
    }
    if (s.includes('knife')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M3 21l6-6M9 15l10-10a3 3 0 0 1 3 3L12 18l-3-3z"/>
      </svg>`;
    }
    if (s.includes('shield')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="${color}" fill-opacity="0.15"/>
        <circle cx="12" cy="11" r="3"/>
      </svg>`;
    }
    if (s.includes('helmet')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M4 14a8 8 0 0 1 16 0v2H4v-2z"/>
        <path d="M12 6v10M9 16v3M15 16v3"/>
      </svg>`;
    }
    if (s.includes('chest') || s.includes('legs') || c.includes('armor')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M4 4l4-2h8l4 2v6c0 6-8 11-8 11S4 16 4 10V4z" fill="${color}" fill-opacity="0.15"/>
      </svg>`;
    }
    if (s.includes('cape')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M6 3h12l3 18-9-3-9 3 3-18z" fill="${color}" fill-opacity="0.15"/>
      </svg>`;
    }
    if (c.includes('ammo')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <line x1="5" y1="19" x2="19" y2="5"/>
        <path d="M15 5h4v4M5 15v4h4"/>
      </svg>`;
    }
    if (c.includes('tool')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
      </svg>`;
    }
    if (c.includes('consumable')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 2a5 5 0 0 0-5 5v2h10V7a5 5 0 0 0-5-5zM6 9h12v9a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5V9z" fill="${color}" fill-opacity="0.15"/>
      </svg>`;
    }
    if (c.includes('trophy')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M4 4h16v4c0 4-4 8-8 8s-8-4-8-8V4z" fill="${color}" fill-opacity="0.15"/>
        <path d="M12 16v4M8 20h8"/>
      </svg>`;
    }
    if (s.includes('ore') || s.includes('metal')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M7 6l10-2 4 4-10 2L7 6z"/>
        <path d="M3 14l10-2 4 4-10 2L3 14z"/>
      </svg>`;
    }
    if (s.includes('wood')) {
      return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <ellipse cx="6" cy="12" rx="3" ry="6"/>
        <path d="M6 6h12a3 6 0 0 1 0 12H6"/>
      </svg>`;
    }

    // Default Rune Diamond
    return `<svg viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <polygon points="12 2 22 12 12 22 2 12" fill="${color}" fill-opacity="0.15"/>
      <path d="M12 6v12M8 12h8"/>
    </svg>`;
  }

  // Expose globally for inline onerror
  window.getSvgIcon = getSvgIcon;
  window.handleImgError = function(img, subtype, category, color) {
    if (!img) return;
    img.onerror = null;
    img.outerHTML = getSvgIcon(subtype, category, color || '#e5a93b');
  };

  // Render Icon (PNG or SVG)
  function renderItemIcon(item) {
    if (!item) return getSvgIcon('', '', '#e5a93b');
    const tierColor = BIOME_COLORS[item.biome] || '#e5a93b';
    if (item.icon) {
      const safeSub = (item.subtype || '').replace(/'/g, "\\'");
      const safeCat = (item.category || '').replace(/'/g, "\\'");
      return `<img src="icons/${item.icon}" alt="${escapeHtml(item.name)}" loading="lazy" onerror="window.handleImgError(this, '${safeSub}', '${safeCat}', '${tierColor}')">`;
    }
    return getSvgIcon(item.subtype, item.category, tierColor);
  }

  // Mini Icon resolver for ingredients & materials
  function renderMiniIcon(nameOrId) {
    if (!nameOrId) return getSvgIcon('', '', '#e5a93b');
    const n = nameOrId.toLowerCase().trim();
    const item = allItems.find(it => it.id.toLowerCase() === n || it.name.toLowerCase() === n);
    if (item) {
      return renderItemIcon(item);
    }
    return getSvgIcon(nameOrId, 'Resource', '#e5a93b');
  }

  // HTML Escape
  function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  // Format Item Descriptions & Parse Unity Rich Text (e.g. <color=yellow>Valuable)
  function formatDescription(str) {
    if (!str) return '';
    let safe = escapeHtml(str);

    const colorMap = {
      'yellow': '#facc15',
      'gold': '#e5a93b',
      'orange': '#fb923c',
      'red': '#f87171',
      'green': '#4ade80',
      'blue': '#60a5fa',
      'cyan': '#38bdf8',
      'white': '#ffffff'
    };

    // Replace &lt;color=yellow&gt;Valuable or &lt;color=#ffff00&gt;text&lt;/color&gt;
    safe = safe.replace(/&lt;color=([a-zA-Z0-9#]+)&gt;(.*?)(?:&lt;\/color&gt;|$)/gi, (match, colorName, content) => {
      const lowerColor = colorName.toLowerCase();
      const cssColor = colorMap[lowerColor] || colorName;
      return `<span class="unity-color ${lowerColor}" style="color: ${cssColor}; font-weight: 600;">${content}</span>`;
    });

    safe = safe.replace(/&lt;b&gt;(.*?)&lt;\/b&gt;/gi, '<b>$1</b>');
    safe = safe.replace(/&lt;i&gt;(.*?)&lt;\/i&gt;/gi, '<i>$1</i>');
    safe = safe.replace(/\\n|\n/g, '<br>');

    return safe;
  }

  // Load Database
  async function loadDatabase() {
    try {
      if (window.VALHEIM_DB) {
        initData(window.VALHEIM_DB);
      } else {
        const resp = await fetch('valheim_database.json');
        const data = await resp.json();
        initData(data);
      }
    } catch(err) {
      console.error("Failed to load valheim_database.json, checking window.VALHEIM_DB:", err);
      if (window.VALHEIM_DB) {
        initData(window.VALHEIM_DB);
      } else {
        itemsContainer.innerHTML = `
          <div class="empty-state">
            <h3>Failed to load item database</h3>
            <p>Please make sure you are serving this folder via HTTP (e.g. <code>python -m http.server</code>) or data.js is loaded.</p>
          </div>
        `;
      }
    }
  }

  function initData(db) {
    allItems = db.items || [];
    allCreatures = db.creatures || [];

    // Update banner counters
    document.getElementById('stat-total-items').textContent = allItems.length.toLocaleString();
    document.getElementById('stat-craftable').textContent = (db.craftable_items || 0).toLocaleString();
    document.getElementById('stat-upgradeable').textContent = (db.upgradeable_items || 0).toLocaleString();
    document.getElementById('stat-droppable').textContent = (db.droppable_items || 0).toLocaleString();
    const purchStat = document.getElementById('stat-purchasable');
    if (purchStat) {
      purchStat.textContent = (db.purchasable_items || 0).toLocaleString();
    }

    updatePlannerBadge();
    applyFilters();
  }

  // Filter & Search Logic
  function applyFilters() {
    const query = searchQuery.trim().toLowerCase();

    filteredItems = allItems.filter(item => {
      // Biome
      if (currentBiome !== 'All' && item.biome !== currentBiome) {
        return false;
      }

      // Category
      if (currentCategory !== 'All' && item.category !== currentCategory) {
        return false;
      }

      // Station
      if (currentStation !== 'All') {
        if (!item.recipe || item.recipe.station !== currentStation) {
          return false;
        }
      }

      // Quick Toggles
      if (filterCraftableOnly && !item.has_crafting) return false;
      if (filterUpgradeableOnly && !item.has_upgrades) return false;
      if (filterDroppableOnly && !item.has_drops) return false;
      if (filterPurchasableOnly && !item.is_purchasable) return false;
      if (filterFavoritesOnly && !favorites.has(item.id)) return false;

      // Query Search
      if (query) {
        const nameMatch = item.name.toLowerCase().includes(query);
        const idMatch = item.id.toLowerCase().includes(query);
        const descMatch = item.desc && item.desc.toLowerCase().includes(query);
        const subtypeMatch = item.subtype && item.subtype.toLowerCase().includes(query);
        
        // Search in ingredients
        let ingredientMatch = false;
        if (item.recipe && item.recipe.cumulative_materials) {
          for (let mat in item.recipe.cumulative_materials) {
            if (mat.toLowerCase().includes(query)) {
              ingredientMatch = true;
              break;
            }
          }
        }

        // Search in drops
        let dropMatch = false;
        if (item.drops) {
          for (let d of item.drops) {
            if (d.creature_name.toLowerCase().includes(query)) {
              dropMatch = true;
              break;
            }
          }
        }

        // Search in trader & sources & acquisition methods
        let traderMatch = false;
        if (item.trader) {
          if (
            item.trader.trader.toLowerCase().includes(query) ||
            item.trader.currency.toLowerCase().includes(query) ||
            item.trader.requirement.toLowerCase().includes(query) ||
            (query === 'trader' || query === 'traders' || query === 'merchant' || query === 'merchants' || query === 'vendor' || query === 'vendors' || query === 'shop' || query === 'shops' || query === 'coins' || query === 'coin' || query === 'purchasable' || query === 'buy')
          ) {
            traderMatch = true;
          }
        }
        if (item.obtain_type && item.obtain_type.toLowerCase().includes(query)) {
          traderMatch = true;
        }
        if (item.alt_way && item.alt_way.toLowerCase().includes(query)) {
          traderMatch = true;
        }

        let sourceMatch = false;
        if (item.sources) {
          for (let s of item.sources) {
            if (s.type.toLowerCase().includes(query) || s.source.toLowerCase().includes(query)) {
              sourceMatch = true;
              break;
            }
          }
        }

        if (!nameMatch && !idMatch && !descMatch && !subtypeMatch && !ingredientMatch && !dropMatch && !traderMatch && !sourceMatch) {
          return false;
        }
      }

      return true;
    });

    // Sort
    sortItems();

    // Reset pagination
    displayedCount = BATCH_SIZE;

    // Render
    renderResults();
  }

  function sortItems() {
    switch(currentSort) {
      case 'tier-asc':
        filteredItems.sort((a, b) => a.tier - b.tier || a.name.localeCompare(b.name));
        break;
      case 'tier-desc':
        filteredItems.sort((a, b) => b.tier - a.tier || a.name.localeCompare(b.name));
        break;
      case 'name-asc':
        filteredItems.sort((a, b) => a.name.localeCompare(b.name));
        break;
      case 'name-desc':
        filteredItems.sort((a, b) => b.name.localeCompare(a.name));
        break;
      case 'upgrades-desc':
        filteredItems.sort((a, b) => {
          const maxA = a.recipe ? a.recipe.max_level : 0;
          const maxB = b.recipe ? b.recipe.max_level : 0;
          return maxB - maxA || a.name.localeCompare(b.name);
        });
        break;
      case 'uses-desc':
        filteredItems.sort((a, b) => (b.used_in ? b.used_in.length : 0) - (a.used_in ? a.used_in.length : 0));
        break;
    }
  }

  // Render Results
  function renderResults() {
    resultsCount.innerHTML = `Showing <b>${Math.min(displayedCount, filteredItems.length)}</b> of <b>${filteredItems.length}</b> items`;

    if (filteredItems.length === 0) {
      itemsContainer.innerHTML = `
        <div class="empty-state">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
          <h3>No Items Found</h3>
          <p>Try clearing your filters or search terms to explore more of the Norse realm.</p>
        </div>
      `;
      loadMoreContainer.style.display = 'none';
      return;
    }

    const itemsToRender = filteredItems.slice(0, displayedCount);

    if (viewMode === 'grid') {
      renderGridView(itemsToRender);
    } else {
      renderTableView(itemsToRender);
    }

    if (displayedCount < filteredItems.length) {
      loadMoreContainer.style.display = 'flex';
      loadMoreBtn.textContent = `Load More (${filteredItems.length - displayedCount} remaining)`;
    } else {
      loadMoreContainer.style.display = 'none';
    }
  }

  // Grid View Rendering
  function renderGridView(items) {
    let html = '<div class="items-grid">';

    for (const item of items) {
      const tierColor = BIOME_COLORS[item.biome] || '#e5a93b';
      const tierGlow = BIOME_GLOWS[item.biome] || 'rgba(229,169,59,0.2)';
      const isFav = favorites.has(item.id);

      // Upgrade pip bar
      let upgradeHtml = '';
      if (item.recipe && item.recipe.max_level > 1) {
        upgradeHtml = `<div class="upgrade-pips" title="Upgrades up to Level ${item.recipe.max_level}">`;
        for (let l = 1; l <= 4; l++) {
          upgradeHtml += `<div class="pip ${l <= item.recipe.max_level ? 'filled' : ''}"></div>`;
        }
        upgradeHtml += `</div>`;
      }

      // Feature summary
      let featuresHtml = '';
      if (item.recipe) {
        const ingCount = Object.keys(item.recipe.cumulative_materials || {}).length;
        featuresHtml += `
          <div class="feature-pill">
            <span class="feature-label">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v20M2 12h20"/></svg>
              Crafting
            </span>
            <span class="feature-value">${item.recipe.station} (${ingCount} mats)</span>
          </div>
        `;
      }

      if (item.drops && item.drops.length > 0) {
        const topDrop = item.drops[0];
        const moreDropText = item.drops.length > 1 ? ` +${item.drops.length - 1}` : '';
        featuresHtml += `
          <div class="feature-pill">
            <span class="feature-label">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
              Drops
            </span>
            <span class="feature-value" style="color:#34d399;">${escapeHtml(topDrop.creature_name)} (${topDrop.chance})${moreDropText}</span>
          </div>
        `;
      } else if (item.sources && item.sources.length > 0) {
        featuresHtml += `
          <div class="feature-pill">
            <span class="feature-label">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 2v7M12 15v7"/></svg>
              Source
            </span>
            <span class="feature-value">${escapeHtml(item.sources[0].type)}</span>
          </div>
        `;
      }

      if (item.is_purchasable) {
        featuresHtml += `
          <div class="feature-pill trader-pill" title="Purchasable from ${escapeHtml(item.trader.trader)}: ${item.trader.cost} ${item.trader.currency}">
            <span class="feature-label">
              <img src="icons/coins.png" width="13" height="13" alt="Coins" style="vertical-align:middle; margin-right:3px;">
              ${escapeHtml(item.trader.trader)}
            </span>
            <span class="feature-value">${item.trader.cost} Coins</span>
          </div>
        `;
      }

      if (item.used_in && item.used_in.length > 0) {
        featuresHtml += `
          <div class="feature-pill">
            <span class="feature-label">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15 8 22 9 17 14 18 21 12 17 6 21 7 14 2 9 9 8 12 2"/></svg>
              Used in
            </span>
            <span class="feature-value" style="color:var(--gold);">${item.used_in.length} recipes</span>
          </div>
        `;
      }

      if (!item.is_purchasable && !item.recipe && (!item.drops || !item.drops.length) && (!item.sources || !item.sources.length)) {
        featuresHtml += `
          <div class="feature-pill">
            <span class="feature-label">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
              Acquisition
            </span>
            <span class="feature-value" style="color:var(--text-muted);">${escapeHtml(item.obtain_type)}</span>
          </div>
        `;
      }

      html += `
        <div class="item-card" data-id="${item.id}" style="--tier-color:${tierColor}; --tier-glow:${tierGlow};">
          <div class="card-top">
            <div class="card-icon-frame">
              ${renderItemIcon(item)}
            </div>
            <div class="card-info">
              <div class="card-name" title="${escapeHtml(item.name)}">${escapeHtml(item.name)}</div>
              <div class="card-prefab">/spawn ${escapeHtml(item.id)}</div>
              <div class="card-badges">
                <span class="badge badge-biome">${escapeHtml(item.biome)}</span>
                <span class="badge badge-type">${escapeHtml(item.subtype || item.category)}</span>
                ${item.recipe && item.recipe.max_level > 1 ? `<span class="badge" style="background:rgba(229,169,59,0.15);color:var(--gold);">Lv 1-${item.recipe.max_level}</span>` : ''}
                ${item.is_purchasable && item.obtain_type === 'Trader Exclusive' ? `<span class="badge badge-trader-exclusive" title="Exclusively sold by ${escapeHtml(item.trader.trader)}">Trader Exclusive</span>` : ''}
                ${item.is_purchasable && item.has_crafting ? `<span class="badge badge-craftable-purchasable" title="Can be crafted or bought from ${escapeHtml(item.trader.trader)}">Craft or Buy</span>` : ''}
              </div>
            </div>
          </div>

          <div class="card-body">
            ${item.desc ? `<div class="card-desc">"${formatDescription(item.desc)}"</div>` : ''}
            <div class="feature-row">
              ${featuresHtml}
            </div>
          </div>

          <div class="card-footer">
            <button class="btn-fav ${isFav ? 'active' : ''}" data-fav-id="${item.id}" title="${isFav ? 'Remove Favorite' : 'Save to Favorites'}">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="${isFav ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
              </svg>
            </button>

            ${item.has_crafting ? `
              <button class="btn-plan-quick" data-plan-id="${item.id}">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
                Plan Craft
              </button>
            ` : ''}
          </div>
        </div>
      `;
    }

    html += '</div>';
    itemsContainer.innerHTML = html;
  }

  // Table View Rendering
  function renderTableView(items) {
    let html = `
      <div class="table-view-container">
        <table class="explorer-table">
          <thead>
            <tr>
              <th style="width: 50px;">Icon</th>
              <th>Name / ID</th>
              <th>Category</th>
              <th>Biome / Tier</th>
              <th>Crafting Station</th>
              <th>Upgrades</th>
              <th>Drop / Sources</th>
              <th style="text-align: right;">Actions</th>
            </tr>
          </thead>
          <tbody>
    `;

    for (const item of items) {
      const tierColor = BIOME_COLORS[item.biome] || '#e5a93b';
      const isFav = favorites.has(item.id);

      let dropsSummary = '—';
      if (item.is_purchasable) {
        dropsSummary = `🪙 ${item.trader.trader} (${item.trader.cost} Coins)`;
        if (item.has_crafting) dropsSummary += ` • Craftable`;
        else if (item.obtain_type === 'Trader Exclusive') dropsSummary += ` • Exclusive`;
      } else if (item.drops && item.drops.length > 0) {
        dropsSummary = `${item.drops[0].creature_name} (${item.drops[0].chance})`;
        if (item.drops.length > 1) dropsSummary += ` +${item.drops.length - 1}`;
      } else if (item.sources && item.sources.length > 0) {
        dropsSummary = item.sources[0].type;
      } else {
        dropsSummary = item.obtain_type || '—';
      }

      html += `
        <tr class="table-row" data-id="${item.id}" style="cursor: pointer;">
          <td>
            <div class="table-icon-mini" style="border-color: ${tierColor};">
              ${renderItemIcon(item)}
            </div>
          </td>
          <td>
            <div style="font-family:'Norsebold',serif; color:#fff; font-size:0.95rem;">${escapeHtml(item.name)}</div>
            <div style="font-family:monospace; font-size:0.7rem; color:var(--text-dim);">${escapeHtml(item.id)}</div>
          </td>
          <td><span class="badge badge-type">${escapeHtml(item.subtype || item.category)}</span></td>
          <td><span class="badge badge-biome" style="border-color:${tierColor}; color:${tierColor};">${escapeHtml(item.biome)}</span></td>
          <td>${item.recipe ? `<span class="badge badge-station">${escapeHtml(item.recipe.station)}</span>` : '<span style="color:var(--text-dim)">—</span>'}</td>
          <td>
            ${item.recipe && item.recipe.max_level > 1 ? `<span style="color:var(--gold);font-weight:700;">Lv 1 → ${item.recipe.max_level}</span>` : '<span style="color:var(--text-dim)">Lv 1</span>'}
          </td>
          <td style="color:${item.is_purchasable ? 'var(--gold-bright)' : (item.drops && item.drops.length ? '#34d399' : 'var(--text-dim)')}; font-weight:${item.is_purchasable ? '600' : 'normal'};">${escapeHtml(dropsSummary)}</td>
          <td style="text-align: right;" onclick="event.stopPropagation();">
            <button class="btn-fav ${isFav ? 'active' : ''}" data-fav-id="${item.id}">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="${isFav ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
              </svg>
            </button>
          </td>
        </tr>
      `;
    }

    html += `</tbody></table></div>`;
    itemsContainer.innerHTML = html;
  }

  // Open Item Detail Modal
  function openItemModal(itemId) {
    const item = allItems.find(it => it.id === itemId);
    if (!item) return;

    playClickSound(520, 'sine');
    const tierColor = BIOME_COLORS[item.biome] || '#e5a93b';
    const tierGlow = BIOME_GLOWS[item.biome] || 'rgba(229,169,59,0.2)';

    // Icon & Header
    document.getElementById('modal-icon-box').innerHTML = renderItemIcon(item);
    document.getElementById('modal-icon-box').style.borderColor = tierColor;
    document.getElementById('modal-icon-box').style.boxShadow = `0 0 20px ${tierGlow}`;

    document.getElementById('modal-title').textContent = item.name;
    document.getElementById('modal-prefab-text').textContent = item.id;
    document.getElementById('modal-copy-spawn-btn').setAttribute('data-copy', `/spawn ${item.id}`);

    // Badges
    const badgesContainer = document.getElementById('modal-badges');
    let extraBadges = '';
    if (item.is_purchasable && item.trader) {
      if (item.recipe) {
        extraBadges += `<span class="badge badge-craftable-purchasable">Craft or Buy (${item.trader.cost.toLocaleString()} ${item.trader.currency})</span>`;
      } else {
        extraBadges += `<span class="badge badge-trader-exclusive">Trader Exclusive (${item.trader.cost.toLocaleString()} ${item.trader.currency})</span>`;
      }
    }
    badgesContainer.innerHTML = `
      <span class="badge badge-biome" style="border-color:${tierColor}; color:${tierColor};">${item.biome} (Tier ${item.tier})</span>
      <span class="badge badge-type">${item.subtype || item.category}</span>
      ${item.recipe ? `<span class="badge badge-station">${item.recipe.station}</span>` : ''}
      ${item.recipe && item.recipe.max_level > 1 ? `<span class="badge" style="background:rgba(229,169,59,0.18); color:var(--gold);">Upgradable to Lv ${item.recipe.max_level}</span>` : ''}
      ${extraBadges}
    `;

    document.getElementById('modal-desc').innerHTML = item.desc ? `"${formatDescription(item.desc)}"` : '';

    // Sourcing / Acquisition Box
    const acqBox = document.getElementById('modal-acquisition-box');
    if (acqBox) {
      if (item.is_purchasable && item.trader) {
        const t = item.trader;
        let altStatusClass = 'status-exclusive';
        let altStatusIcon = '🔒';
        let altStatusText = `<b>Trader Exclusive:</b> ${item.alt_way}`;

        if (item.recipe) {
          altStatusClass = 'status-craftable';
          altStatusIcon = '🔨';
          altStatusText = `<b>Alternative Way:</b> ${item.alt_way} (Crafting Station: <b>${item.recipe.station}</b>). You do NOT have to spend ${t.cost.toLocaleString()} Coins if you craft it yourself!`;
        } else if (item.drops && item.drops.length > 0) {
          altStatusClass = 'status-droppable';
          altStatusIcon = '⚔️';
          altStatusText = `<b>Alternative Way:</b> ${item.alt_way}. Check the "Where to Get & Trader Sources" tab for drop chances!`;
        } else if (item.sources && item.sources.length > 0) {
          altStatusClass = 'status-droppable';
          altStatusIcon = '🌿';
          altStatusText = `<b>Alternative Way:</b> ${item.alt_way}. Check the "Where to Get & Trader Sources" tab for environmental harvesting!`;
        }

        acqBox.innerHTML = `
          <div class="acquisition-card purchasable">
            <div class="acq-header">
              <div class="acq-trader-info">
                <span class="acq-trader-badge">
                  <img src="icons/Coins.png" class="acq-coin-icon" alt="Coins" onerror="this.src='icons/Amber.png'">
                  Sold by <b>${escapeHtml(t.trader)}</b> (${escapeHtml(t.biome)})
                </span>
                <span class="acq-cost-tag">${t.cost.toLocaleString()} ${escapeHtml(t.currency)}</span>
              </div>
              ${t.requirement ? `<span class="acq-requirement">Requires: <b>${escapeHtml(t.requirement)}</b></span>` : ''}
            </div>
            ${t.desc ? `<div class="acq-desc">${escapeHtml(t.desc)}</div>` : ''}
            <div class="acq-alt-status ${altStatusClass}">
              ${altStatusIcon} ${altStatusText}
            </div>
          </div>
        `;
      } else {
        // Not purchasable from traders
        let howToGetHtml = '';
        if (item.recipe) {
          howToGetHtml = `Craftable at <b>${escapeHtml(item.recipe.station)}</b> (Station Level ${item.recipe.min_station_level || 1}). See the <b>Crafting & Upgrades</b> tab below for recipe ingredients.`;
        } else if (item.drops && item.drops.length > 0) {
          const firstDrops = item.drops.slice(0, 3).map(d => `${d.creature_name} (${d.chance})`).join(', ');
          howToGetHtml = `Obtained as a creature drop from: <b>${escapeHtml(firstDrops)}</b>${item.drops.length > 3 ? ` and ${item.drops.length - 3} more` : ''}. See the <b>Where to Get & Trader Sources</b> tab below.`;
        } else if (item.sources && item.sources.length > 0) {
          howToGetHtml = `Obtained via environmental harvesting: <b>${escapeHtml(item.sources[0].source)}</b> (${escapeHtml(item.sources[0].biome)}). See the <b>Where to Get & Trader Sources</b> tab below.`;
        } else {
          howToGetHtml = escapeHtml(item.alt_way || 'Obtained through gameplay / exploration.');
        }

        acqBox.innerHTML = `
          <div class="acquisition-card not-purchasable">
            <div class="acq-header" style="margin-bottom:0.35rem;">
              <span class="acq-not-badge">Not Sold by Traders</span>
              <span style="font-size:0.75rem; color:var(--text-dim);">Cannot be bought with Coins</span>
            </div>
            <div class="acq-how-to-get">
              <b>How to Get:</b> ${howToGetHtml}
            </div>
          </div>
        `;
      }
    }

    // Render Tabs
    renderCraftingTab(item);
    renderDropsTab(item);
    renderUsedInTab(item);

    // Switch to first relevant tab
    if (item.has_crafting) {
      switchTab('tab-crafting');
    } else if (item.is_purchasable || item.has_drops || (item.sources && item.sources.length > 0)) {
      switchTab('tab-drops');
    } else {
      switchTab('tab-crafting');
    }

    itemModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  // Render Crafting Tab with Upgrade Level Selector
  function renderCraftingTab(item) {
    const panel = document.getElementById('tab-crafting-panel');
    if (!item.recipe) {
      if (item.is_purchasable && item.trader) {
        panel.innerHTML = `
          <div style="padding: 2.5rem 1rem; text-align: center; color: var(--text-dim);">
            <div style="width:48px; height:48px; margin:0 auto 0.75rem;">
              <img src="icons/Coins.png" style="width:100%; height:100%; object-fit:contain;" alt="Coins" onerror="this.src='icons/Amber.png'">
            </div>
            <h4 style="font-family:'Norsebold',serif; color:#fff; margin-bottom:0.4rem; font-size:1.2rem;">Trader Purchase Only</h4>
            <p style="font-size:0.88rem; max-width:480px; margin:0 auto 1.25rem; color:var(--text-muted);">
              This item cannot be crafted at any workbench. It is sold by <b style="color:#fff;">${escapeHtml(item.trader.trader)}</b> in the <b style="color:var(--gold);">${escapeHtml(item.trader.biome)}</b> for <b style="color:var(--gold-bright);">${item.trader.cost.toLocaleString()} ${escapeHtml(item.trader.currency)}</b>.
            </p>
            <button class="btn-action" onclick="document.querySelector('[data-tab=tab-drops]').click();" style="border-color:var(--gold); color:var(--gold-bright); margin:0 auto;">
              View Trader Details in Sourcing Tab →
            </button>
          </div>
        `;
      } else {
        panel.innerHTML = `
          <div style="padding: 2.5rem 1rem; text-align: center; color: var(--text-dim);">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="margin-bottom:0.75rem;">
              <circle cx="12" cy="12" r="10"/>
              <line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/>
            </svg>
            <h4 style="font-family:'Norsebold',serif; color:#fff; margin-bottom:0.4rem; font-size:1.2rem;">Not Craftable at Workstations</h4>
            <p style="font-size:0.86rem; max-width:440px; margin:0 auto;">This is a raw resource, natural forage, or creature drop. Check the <b>"Where to Get & Trader Sources"</b> tab to see where to find it.</p>
          </div>
        `;
      }
      return;
    }

    const rec = item.recipe;
    const maxLvl = rec.max_level || 1;

    let html = `
      <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:1.2rem; flex-wrap:wrap; gap:0.75rem;">
        <div style="display:flex; align-items:center; gap:0.6rem;">
          <img src="assets/workstation-level-icon.png" style="width:28px; height:28px; object-fit:contain;" alt="Station">
          <div>
            <div style="font-weight:700; color:#fff; font-size:0.95rem;">${rec.station}</div>
            <div style="font-size:0.75rem; color:var(--text-dim);">Crafting Station Level ${rec.min_station_level} Required</div>
          </div>
        </div>
        ${rec.yield > 1 ? `<span class="badge" style="background:var(--gold); color:#111; font-weight:800; font-size:0.8rem;">Yields ${rec.yield}x</span>` : ''}
      </div>
    `;

    // Level selector buttons
    if (maxLvl > 1) {
      html += `
        <div class="level-selector-bar">
          <span style="font-size:0.82rem; color:var(--text-muted); font-weight:600;">Upgrade Quality Level:</span>
          <div class="level-buttons">
      `;
      for (let l = 1; l <= maxLvl; l++) {
        html += `<button class="lvl-btn ${l === 1 ? 'active' : ''}" data-lvl="${l}">${l === 1 ? 'Level 1 (Base)' : `Level ${l}`}</button>`;
      }
      html += `</div></div>`;
    }

    // Container for dynamic level ingredients
    html += `<div id="modal-level-ingredients-container"></div>`;

    // Cumulative materials summary if upgradable
    if (maxLvl > 1 && rec.cumulative_materials) {
      html += `
        <div class="cumulative-box">
          <div class="cumulative-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="12 2 15 8 22 9 17 14 18 21 12 17 6 21 7 14 2 9 9 8 12 2"/>
            </svg>
            Total Cumulative Materials (Level 1 → Level ${maxLvl} Max)
          </div>
          <div style="display:grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap:0.6rem;">
      `;
      for (let [matName, totalAmt] of Object.entries(rec.cumulative_materials)) {
        html += `
          <div class="ing-card" data-ing-name="${escapeHtml(matName)}">
            <div class="ing-left">
              <div class="ing-mini-icon">${renderMiniIcon(matName)}</div>
              <span class="ing-name">${escapeHtml(matName)}</span>
            </div>
            <span class="ing-amount">${totalAmt}</span>
          </div>
        `;
      }
      html += `</div></div>`;
    }

    panel.innerHTML = html;

    // Render initial Level 1 ingredients
    renderLevelIngredients(rec, 1);

    // Bind level click events
    panel.querySelectorAll('.lvl-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        panel.querySelectorAll('.lvl-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const lvl = parseInt(btn.getAttribute('data-lvl'));
        renderLevelIngredients(rec, lvl);
        playClickSound(580, 'sine');
      });
    });

    // Ingredient click to jump
    panel.querySelectorAll('.ing-card').forEach(card => {
      card.addEventListener('click', () => {
        const matName = card.getAttribute('data-ing-name');
        jumpToItem(matName);
      });
    });
  }

  function renderLevelIngredients(recipe, level) {
    const container = document.getElementById('modal-level-ingredients-container');
    if (!container) return;

    const ingList = recipe.levels[level] || recipe.levels[1] || [];
    let html = `
      <div style="font-size:0.82rem; color:var(--text-dim); margin-bottom:0.6rem; text-transform:uppercase; letter-spacing:0.06em; font-weight:700;">
        ${level === 1 ? 'Base Crafting Cost' : `Upgrade to Level ${level} Cost`}
      </div>
      <div class="ingredients-list">
    `;

    for (let ing of ingList) {
      html += `
        <div class="ing-card" data-ing-name="${escapeHtml(ing.item)}" title="Click to view ${escapeHtml(ing.item)}">
          <div class="ing-left">
            <div class="ing-mini-icon">${renderMiniIcon(ing.item)}</div>
            <span class="ing-name">${escapeHtml(ing.item)}</span>
          </div>
          <span class="ing-amount">${ing.amount}</span>
        </div>
      `;
    }

    html += `</div>`;
    container.innerHTML = html;

    container.querySelectorAll('.ing-card').forEach(card => {
      card.addEventListener('click', () => {
        const matName = card.getAttribute('data-ing-name');
        jumpToItem(matName);
      });
    });
  }

  // Render Drops Tab
  function renderDropsTab(item) {
    const panel = document.getElementById('tab-drops-panel');
    let html = '';

    const hasCreatures = item.drops && item.drops.length > 0;
    const hasSources = item.sources && item.sources.length > 0;
    const isPurchasable = item.is_purchasable && item.trader;

    // 1. Trader Shop Card if Purchasable
    if (isPurchasable) {
      const t = item.trader;
      let altNote = '';
      if (item.recipe) {
        altNote = `<div class="acq-alt-status status-craftable" style="margin-top:0.75rem;">
          🔨 <b>Also Craftable:</b> You can craft this item at the <b>${escapeHtml(item.recipe.station)}</b> (Station Level ${item.recipe.min_station_level || 1}) without spending coins! Check the Crafting tab.
        </div>`;
      } else if (hasCreatures) {
        altNote = `<div class="acq-alt-status status-droppable" style="margin-top:0.75rem;">
          ⚔️ <b>Also Dropped:</b> Can also drop from creatures listed below in addition to being bought!
        </div>`;
      } else if (hasSources) {
        altNote = `<div class="acq-alt-status status-droppable" style="margin-top:0.75rem;">
          🌿 <b>Also Foraged/Gathered:</b> Can also be gathered from environmental sources listed below!
        </div>`;
      } else {
        altNote = `<div class="acq-alt-status status-exclusive" style="margin-top:0.75rem;">
          🔒 <b>Trader Exclusive:</b> There is no other way to obtain this item in Valheim. It cannot be crafted or dropped.
        </div>`;
      }

      html += `
        <div class="trader-shop-card">
          <div class="trader-shop-top">
            <div class="trader-shop-name">
              <img src="icons/Coins.png" style="width:26px; height:26px; object-fit:contain;" alt="Coins" onerror="this.src='icons/Amber.png'">
              <span>Merchant: ${escapeHtml(t.trader)}</span>
              <span class="badge badge-biome" style="border-color:${BIOME_COLORS[t.biome] || '#e5a93b'}; color:${BIOME_COLORS[t.biome] || '#e5a93b'};">${escapeHtml(t.biome)} Biome</span>
            </div>
            <div class="trader-price-badge">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                <circle cx="12" cy="12" r="10"/>
              </svg>
              <span>${t.cost.toLocaleString()} ${escapeHtml(t.currency)}</span>
            </div>
          </div>
          ${t.requirement ? `
            <div style="font-size:0.8rem; color:var(--text-muted); margin-bottom:0.4rem;">
              Unlock Requirement: <b style="color:var(--gold-bright);">${escapeHtml(t.requirement)}</b>
            </div>
          ` : ''}
          ${t.desc ? `
            <div style="font-size:0.84rem; color:var(--text-dim); line-height:1.45; margin-bottom:0.3rem;">
              ${escapeHtml(t.desc)}
            </div>
          ` : ''}
          ${altNote}
        </div>
      `;
    }

    if (!hasCreatures && !hasSources && !isPurchasable) {
      panel.innerHTML = `
        <div style="padding: 2.5rem 1rem; text-align: center; color: var(--text-dim);">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="margin-bottom:0.75rem;">
            <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>
          </svg>
          <h4 style="font-family:'Norsebold',serif; color:#fff; margin-bottom:0.4rem; font-size:1.2rem;">Crafted or Specialized Item</h4>
          <p style="font-size:0.86rem; max-width:440px; margin:0 auto;">This item is not sold by traders and does not drop naturally from standard creatures in Valheim. It is crafted at a workstation or obtained via world interactions.</p>
        </div>
      `;
      return;
    }

    if (hasCreatures) {
      html += `
        <div style="font-size:0.82rem; color:var(--text-dim); margin-bottom:0.75rem; text-transform:uppercase; letter-spacing:0.06em; font-weight:700;">
          Dropped by Creatures (${item.drops.length})
        </div>
      `;

      for (let drop of item.drops) {
        const dropBiomeColor = BIOME_COLORS[drop.biome] || '#e5a93b';

        // Combat chips
        let modsHtml = '';
        if (drop.weaknesses && drop.weaknesses.length) {
          for (let w of drop.weaknesses) {
            modsHtml += `<span class="mod-chip weak">Weak: ${escapeHtml(w)}</span>`;
          }
        }
        if (drop.resistances && drop.resistances.length) {
          for (let r of drop.resistances) {
            modsHtml += `<span class="mod-chip resist">Resist: ${escapeHtml(r)}</span>`;
          }
        }
        if (drop.immunities && drop.immunities.length) {
          for (let im of drop.immunities) {
            modsHtml += `<span class="mod-chip immune">Immune: ${escapeHtml(im)}</span>`;
          }
        }

        html += `
          <div class="creature-drop-card">
            <div class="creature-top">
              <div class="creature-title">
                <span>${escapeHtml(drop.creature_name)}</span>
                <span class="badge badge-biome" style="border-color:${dropBiomeColor}; color:${dropBiomeColor};">${escapeHtml(drop.biome)}</span>
              </div>
              <div style="display:flex; align-items:center; gap:0.5rem;">
                <span style="font-size:0.82rem; color:var(--text-dim); font-weight:600;">Amount: <b>${escapeHtml(drop.amount)}</b></span>
                <span class="drop-rate-pill">Chance: ${escapeHtml(drop.chance)}</span>
              </div>
            </div>
            ${modsHtml ? `
              <div style="font-size:0.7rem; color:var(--text-dim); margin-top:0.35rem;">Combat Profile:</div>
              <div class="combat-mods-row">${modsHtml}</div>
            ` : ''}
          </div>
        `;
      }
    }

    if (hasSources) {
      html += `
        <div style="font-size:0.82rem; color:var(--text-dim); margin: 1.25rem 0 0.75rem; text-transform:uppercase; letter-spacing:0.06em; font-weight:700;">
          Environmental & Gathering Sources
        </div>
      `;

      for (let src of item.sources) {
        const sBiomeColor = BIOME_COLORS[src.biome] || '#e5a93b';
        html += `
          <div class="creature-drop-card" style="border-left: 3px solid ${sBiomeColor};">
            <div class="creature-top">
              <div class="creature-title">
                <span>${escapeHtml(src.type)}</span>
                <span class="badge badge-biome" style="border-color:${sBiomeColor}; color:${sBiomeColor};">${escapeHtml(src.biome)}</span>
              </div>
            </div>
            <div style="color:var(--text-muted); font-size:0.84rem; margin-top:0.25rem;">
              Location / Method: <b>${escapeHtml(src.source)}</b>
            </div>
          </div>
        `;
      }
    }

    panel.innerHTML = html;
  }

  // Render "Used In" Tab (Reverse Crafting)
  function renderUsedInTab(item) {
    const panel = document.getElementById('tab-used-in-panel');
    const uses = item.used_in || [];

    if (uses.length === 0) {
      panel.innerHTML = `
        <div style="padding: 2.5rem 1rem; text-align: center; color: var(--text-dim);">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="margin-bottom:0.75rem;">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="12"/>
            <line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          <h4 style="font-family:'Norsebold',serif; color:#fff; margin-bottom:0.4rem; font-size:1.2rem;">Final End-Product</h4>
          <p style="font-size:0.86rem; max-width:440px; margin:0 auto;">This item is not currently used as an ingredient to craft other items.</p>
        </div>
      `;
      return;
    }

    let html = `
      <div style="font-size:0.82rem; color:var(--text-dim); margin-bottom:0.75rem; text-transform:uppercase; letter-spacing:0.06em; font-weight:700;">
        Used as Material in ${uses.length} Recipes
      </div>
      <div class="used-in-grid">
    `;

    for (let u of uses) {
      html += `
        <div class="used-in-item" data-used-id="${escapeHtml(u.id)}" title="Click to view ${escapeHtml(u.name)}">
          <div style="display:flex; align-items:center; gap:0.6rem;">
            <div class="ing-mini-icon">${renderMiniIcon(u.id || u.name)}</div>
            <div>
              <div style="font-weight:700; color:#fff; font-size:0.88rem;">${escapeHtml(u.name)}</div>
              <div style="font-size:0.72rem; color:var(--text-dim);">${escapeHtml(u.station)}</div>
            </div>
          </div>
          <div style="text-align:right;">
            <div style="font-family:'Norsebold',serif; font-size:1.05rem; color:var(--gold-bright);">${u.base_amount || u.total_max}x</div>
            <div style="font-size:0.65rem; color:var(--text-dim);">Max: ${u.total_max}x</div>
          </div>
        </div>
      `;
    }

    html += `</div>`;
    panel.innerHTML = html;

    panel.querySelectorAll('.used-in-item').forEach(el => {
      el.addEventListener('click', () => {
        const id = el.getAttribute('data-used-id');
        jumpToItem(id);
      });
    });
  }

  // Switch Tab in Modal
  function switchTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-tab') === tabId);
    });
    document.querySelectorAll('.tab-panel').forEach(panel => {
      panel.classList.toggle('active', panel.id === `${tabId}-panel`);
    });
  }

  // Jump to item by Name or ID
  function jumpToItem(query) {
    const target = allItems.find(it => it.id.toLowerCase() === query.toLowerCase() || it.name.toLowerCase() === query.toLowerCase());
    if (target) {
      openItemModal(target.id);
    } else {
      showToast(`Item "${query}" not found in catalog.`);
    }
  }

  // Close Modal
  function closeModal() {
    itemModal.classList.remove('open');
    document.body.style.overflow = '';
  }

  // Crafting Planner Functions
  function updatePlannerBadge() {
    plannerCountBadge.textContent = plannerItems.length;
    plannerCountBadge.style.display = plannerItems.length > 0 ? 'inline-block' : 'none';
  }

  function addToPlanner(itemId, targetLevel = null) {
    const item = allItems.find(it => it.id === itemId);
    if (!item || !item.recipe) {
      showToast("Only craftable items can be added to the planner.");
      return;
    }

    const lvl = targetLevel || item.recipe.max_level || 1;
    const existingIndex = plannerItems.findIndex(p => p.id === itemId);

    if (existingIndex >= 0) {
      plannerItems[existingIndex].level = lvl;
    } else {
      plannerItems.push({
        id: itemId,
        name: item.name,
        level: lvl,
        max_level: item.recipe.max_level || 1,
        station: item.recipe.station,
        recipe: item.recipe
      });
    }

    localStorage.setItem('valheim_planner', JSON.stringify(plannerItems));
    updatePlannerBadge();
    renderPlanner();
    showToast(`Added ${item.name} (Lv ${lvl}) to Crafting Planner!`);
    playClickSound(640, 'triangle');
  }

  function removeFromPlanner(itemId) {
    plannerItems = plannerItems.filter(p => p.id !== itemId);
    localStorage.setItem('valheim_planner', JSON.stringify(plannerItems));
    updatePlannerBadge();
    renderPlanner();
    playClickSound(360, 'sine');
  }

  function renderPlanner() {
    if (plannerItems.length === 0) {
      plannerItemsList.innerHTML = `
        <div style="text-align:center; padding:2rem 1rem; color:var(--text-dim);">
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="margin-bottom:0.5rem;">
            <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/>
            <rect x="9" y="3" width="6" height="4" rx="2"/>
          </svg>
          <p>Your planner is empty.</p>
          <p style="font-size:0.75rem; margin-top:0.25rem;">Click "Plan Craft" on any weapon, armor, or tool to calculate total required materials!</p>
        </div>
      `;
      plannerTotalsList.innerHTML = `<span style="font-size:0.8rem; color:var(--text-dim);">No materials required yet.</span>`;
      return;
    }

    // Render items list
    let itemsHtml = '';
    const grandTotals = {};

    for (let plan of plannerItems) {
      // Calculate materials for this item up to plan.level
      const itemMatCosts = {};
      for (let l = 1; l <= plan.level; l++) {
        const ingredients = plan.recipe.levels[l] || [];
        for (let ing of ingredients) {
          itemMatCosts[ing.item] = (itemMatCosts[ing.item] || 0) + ing.amount;
          grandTotals[ing.item] = (grandTotals[ing.item] || 0) + ing.amount;
        }
      }

      itemsHtml += `
        <div class="planner-item-row" style="display:flex; align-items:center; justify-content:space-between; padding:0.6rem; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.06); border-radius:6px; margin-bottom:0.4rem;">
          <div style="display:flex; align-items:center; gap:0.6rem;">
            <div class="ing-mini-icon">${renderMiniIcon(plan.id)}</div>
            <div>
              <div style="font-weight:700; color:#fff; font-size:0.9rem;">${escapeHtml(plan.name)}</div>
              <div style="font-size:0.72rem; color:var(--text-dim);">${escapeHtml(plan.station)} • Target: <b>Level ${plan.level}</b></div>
            </div>
          </div>
          <div style="display:flex; align-items:center; gap:0.5rem;">
            <button class="btn-plan-remove" data-remove-plan="${escapeHtml(plan.id)}" title="Remove item">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="pointer-events:none;"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
            </button>
          </div>
        </div>
      `;
    }

    plannerItemsList.innerHTML = itemsHtml;

    // Render Grand Totals Checklist
    let totalsHtml = '<div style="display:flex; flex-direction:column; gap:0.5rem;">';
    for (let [matName, totalAmt] of Object.entries(grandTotals)) {
      const isChecked = plannerChecked.has(matName);
      totalsHtml += `
        <label class="planner-checklist-item ${isChecked ? 'checked' : ''}" data-mat="${escapeHtml(matName)}">
          <span style="display:flex; align-items:center; gap:0.6rem;">
            <input type="checkbox" class="planner-mat-checkbox" data-mat="${escapeHtml(matName)}" ${isChecked ? 'checked' : ''} style="accent-color:var(--gold); cursor:pointer;">
            <div class="ing-mini-icon" style="width:24px; height:24px;">${renderMiniIcon(matName)}</div>
            <span class="planner-mat-name" style="font-weight:600; color:#fff;">${escapeHtml(matName)}</span>
          </span>
          <span class="planner-mat-amount" style="font-family:'Norsebold',serif; color:var(--gold-bright); font-size:1.05rem;">${totalAmt}</span>
        </label>
      `;
    }
    totalsHtml += '</div>';
    plannerTotalsList.innerHTML = totalsHtml;
  }

  // Copy Planner Shopping List as Markdown
  function copyPlannerMarkdown() {
    if (plannerItems.length === 0) return;

    let md = `# Valheim Crafting Plan\n\n## Targeted Equipment\n`;
    const grandTotals = {};

    for (let plan of plannerItems) {
      md += `- **${plan.name}** (Level ${plan.level}) [${plan.station}]\n`;
      for (let l = 1; l <= plan.level; l++) {
        const ingredients = plan.recipe.levels[l] || [];
        for (let ing of ingredients) {
          grandTotals[ing.item] = (grandTotals[ing.item] || 0) + ing.amount;
        }
      }
    }

    md += `\n## Total Required Materials Checklist\n`;
    for (let [mat, amt] of Object.entries(grandTotals)) {
      md += `- [ ] ${amt}x ${mat}\n`;
    }

    navigator.clipboard.writeText(md).then(() => {
      showToast("Shopping list copied to clipboard (Markdown)!");
    });
  }

  // Favorite Toggle
  function toggleFavorite(itemId) {
    if (favorites.has(itemId)) {
      favorites.delete(itemId);
      showToast("Removed from favorites.");
    } else {
      favorites.add(itemId);
      showToast("Added to favorites!");
      playClickSound(600, 'triangle');
    }
    localStorage.setItem('valheim_favorites', JSON.stringify(Array.from(favorites)));
    renderResults();
  }

  // Event Listeners Initialization
  function initEvents() {
    // Search input
    searchInput.addEventListener('input', (e) => {
      searchQuery = e.target.value;
      searchClearBtn.style.display = searchQuery ? 'flex' : 'none';
      applyFilters();
    });

    searchClearBtn.addEventListener('click', () => {
      searchInput.value = '';
      searchQuery = '';
      searchClearBtn.style.display = 'none';
      searchInput.focus();
      applyFilters();
    });

    // Biome pills
    biomeFilterBar.addEventListener('click', (e) => {
      const pill = e.target.closest('.biome-pill');
      if (!pill) return;
      const targetBiome = pill.getAttribute('data-biome');

      if (currentBiome === targetBiome && targetBiome !== 'All') {
        currentBiome = 'All';
        biomeFilterBar.querySelectorAll('.biome-pill').forEach(p => {
          p.classList.toggle('active', p.getAttribute('data-biome') === 'All');
        });
      } else {
        biomeFilterBar.querySelectorAll('.biome-pill').forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        currentBiome = targetBiome;
      }
      playClickSound(480, 'sine');
      applyFilters();
    });

    // Category buttons
    categoryFilters.addEventListener('click', (e) => {
      const btn = e.target.closest('.cat-btn');
      if (!btn) return;
      const targetCat = btn.getAttribute('data-cat');

      if (currentCategory === targetCat && targetCat !== 'All') {
        currentCategory = 'All';
        categoryFilters.querySelectorAll('.cat-btn').forEach(b => {
          b.classList.toggle('active', b.getAttribute('data-cat') === 'All');
        });
      } else {
        categoryFilters.querySelectorAll('.cat-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentCategory = targetCat;
      }
      playClickSound(480, 'sine');
      applyFilters();
    });

    // Station filter handler
    function setStationFilter(station, shouldApply = true) {
      currentStation = station || 'All';
      if (stationSelect) stationSelect.value = currentStation;

      const meta = STATION_METADATA[currentStation] || { label: currentStation, icon: 'icons/workbench.png' };
      if (stationPillLabel) stationPillLabel.textContent = meta.label;
      if (stationPillIcon) stationPillIcon.src = meta.icon;

      const isFiltered = currentStation !== 'All';
      if (stationPillBtn) {
        stationPillBtn.classList.toggle('active', isFiltered);
      }
      if (stationPillClear) {
        stationPillClear.style.display = isFiltered ? 'inline-flex' : 'none';
      }

      if (stationDropdownMenu) {
        const items = stationDropdownMenu.querySelectorAll('.station-dropdown-item');
        items.forEach(item => {
          const isMatch = item.getAttribute('data-station') === currentStation;
          item.classList.toggle('active', isMatch);
          item.setAttribute('aria-selected', isMatch ? 'true' : 'false');
        });
      }

      if (shouldApply) {
        applyFilters();
      }
    }

    // Station Pill and Dropdown Listeners
    if (stationPillBtn && stationPillContainer) {
      stationPillBtn.addEventListener('click', (e) => {
        if (e.target.closest('#station-pill-clear')) return;
        const isOpen = stationPillContainer.classList.toggle('open');
        stationPillBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        playClickSound(480, 'sine');
      });

      // Keyboard navigation on button
      stationPillBtn.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowDown' || e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          stationPillContainer.classList.add('open');
          stationPillBtn.setAttribute('aria-expanded', 'true');
          const activeItem = (stationDropdownMenu && (stationDropdownMenu.querySelector('.station-dropdown-item.active') || stationDropdownMenu.querySelector('.station-dropdown-item')));
          if (activeItem) activeItem.focus();
        }
      });
    }

    if (stationPillClear) {
      stationPillClear.addEventListener('click', (e) => {
        e.stopPropagation();
        setStationFilter('All');
        if (stationPillContainer) stationPillContainer.classList.remove('open');
        if (stationPillBtn) stationPillBtn.setAttribute('aria-expanded', 'false');
        playClickSound(400, 'sine');
      });
    }

    if (stationDropdownMenu) {
      const items = Array.from(stationDropdownMenu.querySelectorAll('.station-dropdown-item'));
      items.forEach((item, index) => {
        item.addEventListener('click', () => {
          const station = item.getAttribute('data-station');
          setStationFilter(station);
          if (stationPillContainer) stationPillContainer.classList.remove('open');
          if (stationPillBtn) {
            stationPillBtn.setAttribute('aria-expanded', 'false');
            stationPillBtn.focus();
          }
          playClickSound(520, 'sine');
        });

        item.addEventListener('keydown', (e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            item.click();
          } else if (e.key === 'ArrowDown') {
            e.preventDefault();
            const next = items[index + 1] || items[0];
            if (next) next.focus();
          } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            const prev = items[index - 1] || items[items.length - 1];
            if (prev) prev.focus();
          } else if (e.key === 'Escape') {
            e.preventDefault();
            if (stationPillContainer) stationPillContainer.classList.remove('open');
            if (stationPillBtn) {
              stationPillBtn.setAttribute('aria-expanded', 'false');
              stationPillBtn.focus();
            }
          }
        });
      });
    }

    // Close station dropdown on click outside
    document.addEventListener('click', (e) => {
      if (stationPillContainer && !stationPillContainer.contains(e.target)) {
        stationPillContainer.classList.remove('open');
        if (stationPillBtn) stationPillBtn.setAttribute('aria-expanded', 'false');
      }
    });

    // Close on Escape anywhere
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && stationPillContainer && stationPillContainer.classList.contains('open')) {
        stationPillContainer.classList.remove('open');
        if (stationPillBtn) {
          stationPillBtn.setAttribute('aria-expanded', 'false');
          stationPillBtn.focus();
        }
      }
    });

    // Hidden select change listener
    if (stationSelect) {
      stationSelect.addEventListener('change', (e) => {
        setStationFilter(e.target.value);
      });
    }

    // Sort select
    sortSelect.addEventListener('change', (e) => {
      currentSort = e.target.value;
      applyFilters();
    });

    // Quick filter checkboxes
    document.getElementById('craftable-filter').addEventListener('change', (e) => {
      filterCraftableOnly = e.target.checked;
      applyFilters();
    });

    document.getElementById('upgrades-filter').addEventListener('change', (e) => {
      filterUpgradeableOnly = e.target.checked;
      applyFilters();
    });

    document.getElementById('drops-filter').addEventListener('change', (e) => {
      filterDroppableOnly = e.target.checked;
      applyFilters();
    });

    const purchFilterEl = document.getElementById('purchasable-filter');
    if (purchFilterEl) {
      purchFilterEl.addEventListener('change', (e) => {
        filterPurchasableOnly = e.target.checked;
        applyFilters();
      });
    }

    favFilterToggle.addEventListener('click', () => {
      filterFavoritesOnly = !filterFavoritesOnly;
      favFilterToggle.classList.toggle('active', filterFavoritesOnly);
      applyFilters();
      playClickSound(500, 'sine');
    });

    // Random item discovery button
    document.getElementById('random-item-btn').addEventListener('click', () => {
      if (!allItems.length) return;
      const randItem = allItems[Math.floor(Math.random() * allItems.length)];
      openItemModal(randItem.id);
    });

    // View mode toggle
    viewGridBtn.addEventListener('click', () => {
      viewMode = 'grid';
      viewGridBtn.classList.add('active');
      viewTableBtn.classList.remove('active');
      renderResults();
    });

    viewTableBtn.addEventListener('click', () => {
      viewMode = 'table';
      viewTableBtn.classList.add('active');
      viewGridBtn.classList.remove('active');
      renderResults();
    });

    // Load More
    loadMoreBtn.addEventListener('click', () => {
      displayedCount += BATCH_SIZE;
      renderResults();
    });

    // Card & Table row click delegation
    itemsContainer.addEventListener('click', (e) => {
      const favBtn = e.target.closest('.btn-fav');
      if (favBtn) {
        e.stopPropagation();
        const id = favBtn.getAttribute('data-fav-id');
        toggleFavorite(id);
        return;
      }

      const planBtn = e.target.closest('.btn-plan-quick');
      if (planBtn) {
        e.stopPropagation();
        const id = planBtn.getAttribute('data-plan-id');
        addToPlanner(id);
        return;
      }

      const card = e.target.closest('.item-card') || e.target.closest('.table-row');
      if (card) {
        const id = card.getAttribute('data-id');
        openItemModal(id);
      }
    });

    // Modal controls
    modalCloseBtn.addEventListener('click', closeModal);
    itemModal.addEventListener('click', (e) => {
      if (e.target === itemModal) closeModal();
    });

    document.querySelectorAll('.tab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const tab = btn.getAttribute('data-tab');
        switchTab(tab);
        playClickSound(500, 'sine');
      });
    });

    // Modal copy spawn button
    document.getElementById('modal-copy-spawn-btn').addEventListener('click', () => {
      const cmd = document.getElementById('modal-copy-spawn-btn').getAttribute('data-copy');
      if (cmd) {
        navigator.clipboard.writeText(cmd).then(() => {
          showToast(`Copied "${cmd}" to clipboard!`);
        });
      }
    });

    // Modal Add to Planner button
    document.getElementById('modal-add-planner-btn').addEventListener('click', () => {
      const prefab = document.getElementById('modal-prefab-text').textContent;
      addToPlanner(prefab);
    });

    // Planner Drawer controls
    openPlannerBtn.addEventListener('click', () => {
      renderPlanner();
      plannerDrawer.classList.add('open');
      drawerOverlay.classList.add('open');
      document.body.style.overflow = 'hidden';
      playClickSound(480, 'sine');
    });

    function closePlanner() {
      plannerDrawer.classList.remove('open');
      drawerOverlay.classList.remove('open');
      document.body.style.overflow = '';
    }

    closePlannerBtn.addEventListener('click', closePlanner);
    drawerOverlay.addEventListener('click', closePlanner);

    // Planner items list removal
    plannerItemsList.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-remove-plan]');
      if (!btn) return;
      const id = btn.getAttribute('data-remove-plan');
      removeFromPlanner(id);
    });

    // Planner totals checklist cross-off toggle
    plannerTotalsList.addEventListener('change', (e) => {
      const cb = e.target.closest('.planner-mat-checkbox');
      if (!cb) return;
      const mat = cb.getAttribute('data-mat');
      if (cb.checked) {
        plannerChecked.add(mat);
      } else {
        plannerChecked.delete(mat);
      }
      localStorage.setItem('valheim_planner_checked', JSON.stringify(Array.from(plannerChecked)));
      const row = cb.closest('.planner-checklist-item');
      if (row) {
        row.classList.toggle('checked', cb.checked);
      }
      playClickSound(520, 'sine');
    });

    clearPlannerBtn.addEventListener('click', () => {
      plannerItems = [];
      plannerChecked.clear();
      localStorage.setItem('valheim_planner', '[]');
      localStorage.setItem('valheim_planner_checked', '[]');
      updatePlannerBadge();
      renderPlanner();
      showToast("Crafting planner cleared.");
    });

    copyPlannerBtn.addEventListener('click', copyPlannerMarkdown);

    // Keyboard Shortcuts
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (itemModal.classList.contains('open')) closeModal();
        if (plannerDrawer.classList.contains('open')) closePlanner();
      }
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
      if (e.key === '/' && document.activeElement !== searchInput) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
    });
  }

  // Initialize
  document.addEventListener('DOMContentLoaded', () => {
    initEvents();
    loadDatabase();
  });
})();
