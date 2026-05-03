/* ====================================================
   explore.js
   Explore page: search autocomplete · category filter ·
   quick-view modal with live weather + images + insights
   ==================================================== */

let exploreSearchTimer = null;

// ── Search autocomplete ───────────────────────────────
function handleExploreSearch(val) {
  clearTimeout(exploreSearchTimer);
  const dropdown = document.getElementById('exploreDropdown');
  if (!val || val.length < 2) { dropdown.classList.remove('show'); return; }

  exploreSearchTimer = setTimeout(async () => {
    try {
      const data = await apiGet(`/api/destination/search?q=${encodeURIComponent(val)}`);
      if (!data.results?.length) { dropdown.classList.remove('show'); return; }

      dropdown.innerHTML = data.results.slice(0, 7).map(r => `
        <div class="autocomplete-item" onclick="goToDestination('${r.name.replace(/'/g,"\\'")}')">
          <i class="fa fa-location-dot"></i>
          <div>
            <strong>${r.name}</strong>
            <span style="font-size:11px;color:var(--text-muted)">
              ${(r.full_name || '').split(',').slice(1, 3).join(',').trim()}
            </span>
          </div>
        </div>`).join('');
      dropdown.classList.add('show');
    } catch(e) { dropdown.classList.remove('show'); }
  }, 350);
}

document.addEventListener('click', e => {
  if (!e.target.closest('.explore-search')) {
    document.getElementById('exploreDropdown')?.classList.remove('show');
  }
});

// ── Category filter ───────────────────────────────────
const REGION_MAP = {
  asia:     ['Bali', 'Tokyo', 'Bangkok', 'Istanbul', 'Dubai'],
  europe:   ['Paris', 'Rome', 'Barcelona', 'London', 'Santorini'],
  americas: ['New York', 'Sydney'],
  africa:   [],
  oceania:  ['Sydney'],
};

function filterExplore(region, btn) {
  document.querySelectorAll('.filter-pill').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');

  document.querySelectorAll('.explore-card').forEach(card => {
    if (region === 'all') {
      card.style.display = '';
      card.style.animation = 'fadeIn .3s ease';
      return;
    }
    const name    = card.dataset.name || '';
    const country = card.dataset.country || '';
    const allowed = REGION_MAP[region] || [];
    const show    = allowed.some(d => name.toLowerCase().includes(d.toLowerCase()) || country.toLowerCase().includes(d.toLowerCase()));
    card.style.display    = show ? '' : 'none';
    card.style.animation  = show ? 'fadeIn .3s ease' : '';
  });
}

// ── Plan destination ──────────────────────────────────
function planDest(name) {
  window.location.href = `/plan?destination=${encodeURIComponent(name)}`;
}

// ── Quick View Modal ──────────────────────────────────
async function quickView(dest) {
  const modal   = document.getElementById('quickViewModal');
  const content = document.getElementById('quickViewContent');
  modal.classList.add('open');

  content.innerHTML = `
    <div class="loading-state" style="min-height:300px">
      <div class="spinner"></div>
      <p>Loading ${dest}…</p>
    </div>`;

  try {
    // Fetch all data in parallel
    const [infoData, weatherData, insightsData] = await Promise.all([
      apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`),
      apiGet(`/api/weather/current?city=${encodeURIComponent(dest)}`),
      apiGet(`/api/destination/insights?destination=${encodeURIComponent(dest)}`)
        .catch(() => ({ insights: null }))   // graceful fallback if Gemini key missing
    ]);

    const images   = infoData.images   || [];
    const geo      = infoData.geo      || {};
    const weather  = weatherData.weather || {};
    const insights = insightsData.insights || {};

    content.innerHTML = `
      <!-- Header images -->
      <div class="qv-gallery">
        ${images.slice(0, 4).map((img, i) => `
          <img src="${img.url}" alt="${img.alt || dest}" loading="${i===0?'eager':'lazy'}"
               class="${i===0?'qv-main':''}"
               onerror="this.src='https://source.unsplash.com/600x350/?${encodeURIComponent(dest)},travel&sig=${i}'">
        `).join('')}
      </div>

      <!-- Info panel -->
      <div class="qv-body">
        <div class="qv-top">
          <div>
            <h2 style="font-size:1.8rem;margin-bottom:4px">${dest}</h2>
            <p style="color:var(--text-muted)">${geo.country || ''} ${geo.state ? '· '+geo.state : ''}</p>
          </div>
          <a href="/destination/${encodeURIComponent(dest)}" class="btn-ghost" style="white-space:nowrap">
            Full Guide →
          </a>
        </div>

        <!-- Weather -->
        ${weather.temp !== undefined ? `
        <div class="qv-weather">
          <img src="${weather.icon_url || ''}" width="32" alt="${weather.description}">
          <span class="qv-temp">${weather.temp}°C</span>
          <span>${weather.description || ''}</span>
          <span style="margin-left:auto;font-size:13px;color:var(--text-muted)">
            💧${weather.humidity}% · 💨${weather.wind_speed}m/s
          </span>
        </div>` : ''}

        <!-- Overview -->
        ${insights.overview ? `
        <p style="font-size:15px;line-height:1.7;color:var(--text-muted)">${insights.overview}</p>` : ''}

        <!-- Highlights -->
        ${insights.highlights?.length ? `
        <div class="qv-section">
          <h4>⭐ Top Highlights</h4>
          <div style="display:flex;flex-wrap:wrap;gap:8px">
            ${insights.highlights.map(h => `<span class="highlight-pill">${h}</span>`).join('')}
          </div>
        </div>` : ''}

        <!-- Best time -->
        ${insights.best_months?.length ? `
        <div class="qv-section">
          <h4>📅 Best Time to Visit</h4>
          <p style="font-size:14px">${insights.best_months.join(', ')}</p>
        </div>` : ''}

        <!-- Must-try foods -->
        ${insights.hidden_gems?.length ? `
        <div class="qv-section">
          <h4>💎 Hidden Gems</h4>
          <ul style="padding-left:18px;font-size:14px;color:var(--text-muted);line-height:2">
            ${insights.hidden_gems.slice(0,4).map(g=>`<li>${g}</li>`).join('')}
          </ul>
        </div>` : ''}

        <!-- CTA buttons -->
        <div class="qv-actions">
          <a href="/plan?destination=${encodeURIComponent(dest)}" class="btn-primary" style="flex:1;justify-content:center">
            <i class="fa fa-wand-magic-sparkles"></i> Plan Trip to ${dest}
          </a>
          <a href="/destination/${encodeURIComponent(dest)}" class="btn-ghost" style="flex:1;text-align:center">
            Full Destination Guide
          </a>
        </div>
      </div>`;
  } catch(e) {
    content.innerHTML = `
      <div class="loading-state" style="min-height:200px">
        <p>⚠️ Error loading data for "${dest}".</p>
        <p style="font-size:13px;color:var(--text-muted);margin-top:8px">${e.message}</p>
        <a href="/destination/${encodeURIComponent(dest)}" class="btn-primary" style="margin-top:16px">
          Open Full Guide
        </a>
      </div>`;
  }
}

function closeQuickView() {
  document.getElementById('quickViewModal')?.classList.remove('open');
}

// ── Card entry animation ──────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const style = document.createElement('style');
  style.textContent = `
    @keyframes fadeIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
    .qv-gallery{display:grid;grid-template-columns:2fr 1fr;grid-template-rows:200px 200px;gap:4px;border-radius:16px 16px 0 0;overflow:hidden}
    .qv-gallery img{width:100%;height:100%;object-fit:cover}
    .qv-main{grid-row:1/3}
    .qv-body{padding:24px}
    .qv-top{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;margin-bottom:16px}
    .qv-weather{display:flex;align-items:center;gap:10px;background:var(--ocean-light);border-radius:10px;padding:10px 14px;margin-bottom:16px;font-size:14px}
    .qv-temp{font-size:1.4rem;font-weight:700;color:var(--ocean)}
    .qv-section{margin-top:16px}
    .qv-section h4{font-size:.95rem;font-weight:700;margin-bottom:8px}
    .qv-actions{display:flex;gap:12px;margin-top:24px;flex-wrap:wrap}
    .highlight-pill{background:var(--ocean-light);color:var(--ocean);padding:6px 14px;border-radius:50px;font-size:13px;font-weight:600;border:1px solid rgba(26,107,138,.2)}
    .overview-summary{background:var(--sand);border-radius:12px;padding:20px 24px;font-size:15px;line-height:1.8;margin-bottom:24px}
    .overview-section{margin-bottom:28px}
    .overview-section h3{font-size:1.15rem;margin-bottom:14px}
    .overview-meta-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px;margin-bottom:28px}
    .overview-meta-card{background:white;border:1px solid var(--border);border-radius:12px;padding:16px}
    .overview-meta-card h4{font-size:.85rem;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--text-muted);margin-bottom:6px}
    .overview-meta-card p{font-size:14px}
    .highlight-grid{display:flex;flex-wrap:wrap;gap:8px}
    .neighborhood-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px}
    .neighborhood-card{background:white;border:1px solid var(--border);border-radius:12px;padding:16px}
    .neighborhood-card strong{font-size:15px;display:block;margin-bottom:4px}
    .neighborhood-card p{font-size:13px;color:var(--text-muted);margin-bottom:8px}
    .nbh-tag{font-size:11px;background:var(--ocean-light);color:var(--ocean);padding:3px 8px;border-radius:50px;font-weight:600}
    .planner-loading{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;padding:80px 40px;text-align:center}
    .planner-loading h3{font-size:1.4rem}
    .pl-spinner{width:50px;height:50px;border-radius:50%;border:4px solid var(--sand-dark);border-top-color:var(--ocean);animation:spin .8s linear infinite}
    .pl-sub{color:var(--text-muted);font-size:14px}
    .itin-hero-inner{display:flex;flex-direction:column;gap:16px}
    .itin-hero-left{display:flex;align-items:flex-start;gap:16px}
    .itin-hero-emoji{font-size:40px;flex-shrink:0}
    .itin-hero-left h2{font-size:1.8rem;color:white;margin-bottom:4px}
    .itin-hero-left p{font-size:14px;color:rgba(255,255,255,.8)}
    .itin-hero-stats{display:flex;gap:24px;flex-wrap:wrap}
    .itin-stat{text-align:center}
    .itin-stat strong{display:block;font-size:1.3rem;color:white}
    .itin-stat span{font-size:12px;color:rgba(255,255,255,.7)}
    .itin-emergency{font-size:13px;color:rgba(255,255,255,.8);background:rgba(255,255,255,.1);padding:8px 14px;border-radius:8px}
    .packing-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}
    .packing-item{display:flex;align-items:center;gap:10px;padding:8px;border-radius:8px;cursor:pointer;transition:background .2s;font-size:14px}
    .packing-item:hover{background:var(--sand)}
    .packing-item.checked{opacity:.5;text-decoration:line-through}
    .packing-item input{accent-color:var(--ocean)}
    .preview-weather{display:flex;align-items:center;gap:12px;background:var(--ocean-light);border-radius:12px;padding:12px 16px;margin-top:16px}
    .preview-weather strong{font-size:1.4rem;color:var(--ocean)}
    .preview-weather span{font-size:14px;color:var(--text-muted)}
    .preview-weather small{display:block;font-size:12px;color:var(--text-light)}
    .weather-extra{display:flex;gap:10px;margin-left:auto}
    .weather-extra span{font-size:13px;color:var(--text-muted)}
    .dest-preview-images{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:16px;border-radius:12px;overflow:hidden}
    .dest-preview-images img{width:100%;height:80px;object-fit:cover}
    .itin-page .itin-empty{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:60vh;gap:16px;text-align:center;padding:40px}
    .itin-empty-icon{font-size:64px}
    .itin-page .itin-empty h2{font-size:1.8rem}
    .itin-toolbar{display:flex;justify-content:space-between;align-items:center;padding:20px 0;margin-bottom:8px;flex-wrap:wrap;gap:12px}
    .itin-toolbar-right{display:flex;gap:10px;flex-wrap:wrap}
    .itinerary-page{margin-top:68px;min-height:calc(100vh - 68px)}
    .itinerary-page-inner{max-width:960px;margin:0 auto;padding:32px 24px}
  `;
  document.head.appendChild(style);

  // Animate cards in
  document.querySelectorAll('.explore-card').forEach((card, i) => {
    card.style.animationDelay = `${i * 50}ms`;
    card.style.animation = 'fadeIn .4s ease both';
  });
});
