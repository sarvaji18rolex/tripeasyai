/* ====================================================
   home.js — Homepage: search, autocomplete, NLP, hero
   ==================================================== */

let searchTimer = null;
let activeFilter = 'all';

// ── Hero background slideshow ────────────────────────
const heroBgImages = [
  'paris,france,travel',
  'bali,indonesia,travel',
  'tokyo,japan,travel',
  'santorini,greece,travel',
  'dubai,travel',
  'new-york,travel'
];
let bgIndex = 0;

function initHeroBg() {
  const el = document.getElementById('heroBg');
  if (!el) return;
  function setImg() {
    const q = heroBgImages[bgIndex % heroBgImages.length];
    el.style.backgroundImage = `url('https://source.unsplash.com/1920x1080/?${q}&sig=${bgIndex}')`;
    el.style.backgroundSize = 'cover';
    el.style.backgroundPosition = 'center';
    bgIndex++;
  }
  setImg();
  setInterval(setImg, 7000);
}

// ── Destination search autocomplete ──────────────────
function handleSearchInput(val) {
  clearTimeout(searchTimer);
  const dropdown = document.getElementById('searchDropdown');
  if (!val || val.length < 2) { dropdown.classList.remove('show'); return; }
  searchTimer = setTimeout(() => fetchSearchSuggestions(val, dropdown), 350);
}

async function fetchSearchSuggestions(q, dropdown) {
  try {
    const data = await apiGet(`/api/destination/search?q=${encodeURIComponent(q)}`);
    if (!data.results?.length) { dropdown.classList.remove('show'); return; }
    dropdown.innerHTML = data.results.map(r => `
      <div class="search-dropdown-item" onclick="selectSearchResult('${r.name.replace(/'/g,"\\'")}')">
        <i class="fa fa-location-dot"></i>
        <div>
          <strong>${r.name}</strong>
          <span style="font-size:12px;color:var(--text-muted)">${(r.full_name||'').split(',').slice(1,3).join(',')}</span>
        </div>
      </div>`).join('');
    dropdown.classList.add('show');
  } catch (e) { dropdown.classList.remove('show'); }
}

function selectSearchResult(name) {
  document.getElementById('heroSearch').value = name;
  document.getElementById('searchDropdown').classList.remove('show');
}

function handleSearchKey(e) {
  if (e.key === 'Enter') startPlanning();
  if (e.key === 'Escape') document.getElementById('searchDropdown').classList.remove('show');
}

document.addEventListener('click', e => {
  if (!e.target.closest('.search-field')) {
    document.getElementById('searchDropdown')?.classList.remove('show');
  }
});

// ── Start Planning ───────────────────────────────────
function startPlanning() {
  const dest = document.getElementById('heroSearch')?.value.trim();
  const days = document.getElementById('heroDays')?.value || 5;
  const travelers = document.getElementById('heroTravelers')?.value || 2;
  if (!dest) { showToast('Please enter a destination first!', 'error'); return; }
  window.location.href = `/plan?destination=${encodeURIComponent(dest)}&days=${days}&travelers=${travelers}`;
}

// ── NLP Input ────────────────────────────────────────
async function parseNlpInput() {
  const input = document.getElementById('nlpInput')?.value.trim();
  if (!input) { showToast('Please describe your trip first', 'error'); return; }

  const btn = document.querySelector('.nlp-btn');
  btn.textContent = '⏳ Analyzing...';
  btn.disabled = true;

  try {
    const data = await apiPost('/api/ai/parse-preferences', { input });
    if (data.success && data.preferences) {
      const p = data.preferences;
      if (p.destination) document.getElementById('heroSearch').value = p.destination;
      if (p.days)        document.getElementById('heroDays').value = p.days;
      showToast(`✨ Parsed: ${p.destination || 'destination'}, ${p.days || '?'} days, ${p.travel_style || 'mixed'} style`, 'success');

      // Auto-navigate
      setTimeout(() => {
        const dest = p.destination || document.getElementById('heroSearch').value;
        if (dest) {
          window.location.href = `/plan?destination=${encodeURIComponent(dest)}&days=${p.days||5}&budget=${p.budget||'mid-range'}`;
        }
      }, 1200);
    }
  } catch (e) {
    showToast('Could not parse — please check your Gemini API key', 'error');
  } finally {
    btn.textContent = 'Analyze';
    btn.disabled = false;
  }
}

function handleNlpKey(e) {
  if (e.key === 'Enter') parseNlpInput();
}

// ── Destination category filter ──────────────────────
const DEST_CATEGORIES = {
  beach:     ['Bali', 'Santorini', 'Sydney', 'Bangkok', 'Maldives'],
  culture:   ['Rome', 'Istanbul', 'Tokyo', 'Paris', 'Barcelona'],
  adventure: ['New Zealand', 'Iceland', 'Bali', 'Nepal', 'Patagonia'],
  food:      ['Bangkok', 'Rome', 'Tokyo', 'Istanbul', 'Barcelona'],
  luxury:    ['Dubai', 'Paris', 'Santorini', 'Maldives', 'Monaco'],
};

function setFilter(filter) {
  activeFilter = filter;
  document.querySelectorAll('.filter-chip').forEach(b => {
    b.classList.toggle('active', b.dataset.filter === filter);
  });
  const cards = document.querySelectorAll('.dest-card');
  cards.forEach(card => {
    const name = card.dataset.name;
    const show = filter === 'all' || (DEST_CATEGORIES[filter] || []).some(d => name.toLowerCase().includes(d.toLowerCase()));
    card.style.display = show ? '' : 'none';
    card.style.animation = show ? 'fadeIn 0.3s ease' : '';
  });
}

// ── Init ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initHeroBg();

  // Add fadeIn keyframes
  if (!document.getElementById('fadeInStyle')) {
    const s = document.createElement('style');
    s.id = 'fadeInStyle';
    s.textContent = '@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}';
    document.head.appendChild(s);
  }

  // Staggered card animation
  document.querySelectorAll('.dest-card').forEach((card, i) => {
    card.style.animationDelay = `${i * 60}ms`;
    card.style.animation = 'fadeIn 0.4s ease both';
  });
});
