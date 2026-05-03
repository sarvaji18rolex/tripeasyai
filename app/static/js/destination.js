/* ====================================================
   destination.js
   Handles the full destination detail page:
   gallery · weather bar · tab switching ·
   overview · attractions · map · hotels · food · tips
   ==================================================== */

let destMap = null;
let destGeo  = null;
let loadedTabs = new Set();

// ── Bootstrap ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const dest = document.getElementById('destPage')?.dataset.destination;
  if (!dest) return;

  loadGallery(dest);
  loadWeather(dest);
  loadOverview(dest);          // pre-load first tab
});

// ── Gallery ───────────────────────────────────────────
async function loadGallery(dest) {
  const gallery = document.getElementById('destGallery');
  if (!gallery) return;

  // Show placeholders while loading
  gallery.innerHTML = Array.from({length: 5}, (_, i) =>
    `<div class="${i===0 ? 'gallery-main' : ''}" style="background:var(--sand-dark);${i===0?'grid-column:1/3;grid-row:1/3':''}"></div>`
  ).join('');

  try {
    const data = await apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`);
    destGeo = data.geo;

    const images = data.images || [];
    if (!images.length) return;

    gallery.innerHTML = images.slice(0, 5).map((img, i) => `
      <div class="${i === 0 ? 'gallery-main' : ''}"
           style="overflow:hidden;${i===0?'grid-column:1/3;grid-row:1/3':''}">
        <img src="${img.url}"
             alt="${img.alt || dest}"
             loading="${i === 0 ? 'eager' : 'lazy'}"
             style="width:100%;height:100%;object-fit:cover;transition:transform .4s ease;cursor:pointer"
             onmouseover="this.style.transform='scale(1.05)'"
             onmouseout="this.style.transform='scale(1)'"
             onerror="this.src='https://source.unsplash.com/800x500/?${encodeURIComponent(dest)},travel&sig=${i}'">
      </div>`).join('');

    // Update page title meta
    if (data.geo?.display_name) {
      document.getElementById('destTitle').textContent = data.geo.display_name.split(',')[0];
    }

    const meta = document.getElementById('destMeta');
    if (meta && data.geo) {
      meta.innerHTML = `
        <span>📍 ${data.geo.country || ''}</span>
        ${data.geo.state ? `<span>🏙️ ${data.geo.state}</span>` : ''}
        <span style="font-size:12px;color:var(--text-muted)">${data.geo.display_name || ''}</span>`;
    }
  } catch(e) {
    gallery.innerHTML = `
      <div class="gallery-main" style="grid-column:1/3;grid-row:1/3;overflow:hidden">
        <img src="https://source.unsplash.com/1200x600/?${encodeURIComponent(dest)},travel"
             style="width:100%;height:100%;object-fit:cover" alt="${dest}">
      </div>`;
  }
}

// ── Weather bar ───────────────────────────────────────
async function loadWeather(dest) {
  const bar = document.getElementById('destWeatherBar');
  if (!bar) return;
  try {
    const data = await apiGet(`/api/weather/current?city=${encodeURIComponent(dest)}`);
    const w = data.weather;
    if (!w) return;
    bar.innerHTML = `
      <img src="${w.icon_url}" alt="${w.description}" width="36" height="36">
      <span class="weather-bar-temp">${w.temp}°C</span>
      <div class="weather-bar-item"><strong>${w.description}</strong></div>
      <div class="weather-bar-item">💧 Humidity: <strong>${w.humidity}%</strong></div>
      <div class="weather-bar-item">💨 Wind: <strong>${w.wind_speed} m/s</strong></div>
      <div class="weather-bar-item">👁️ Visibility: <strong>${w.visibility || '—'} km</strong></div>
      <div class="weather-bar-item" style="margin-left:auto;font-size:12px;opacity:.7">
        Real-time via OpenWeatherMap
      </div>`;
  } catch(e) {
    bar.innerHTML = `<span style="opacity:.7;font-size:14px">Weather unavailable — add OPENWEATHER_API_KEY to .env</span>`;
  }
}

// ── Tab switching ─────────────────────────────────────
function showDestTab(tab) {
  // Update button states
  document.querySelectorAll('.dtab').forEach(b =>
    b.classList.toggle('active', b.textContent.toLowerCase().trim().startsWith(tab.slice(0, 4)))
  );
  // Show/hide content panels
  document.querySelectorAll('.dtab-content').forEach(c =>
    c.classList.toggle('active', c.id === `dtab-${tab}`)
  );

  const dest = document.getElementById('destPage')?.dataset.destination;
  if (!dest || loadedTabs.has(tab)) return;
  loadedTabs.add(tab);

  switch (tab) {
    case 'attractions': loadAttractions(dest); break;
    case 'map':         loadDestMap(dest);      break;
    case 'hotels':      loadHotels(dest);       break;
    case 'food':        loadFood(dest);         break;
    case 'tips':        loadTips(dest);         break;
  }
}

// ── Overview tab ──────────────────────────────────────
async function loadOverview(dest) {
  const el = document.getElementById('overviewContent');
  if (!el) return;
  try {
    const data = await apiGet(`/api/destination/insights?destination=${encodeURIComponent(dest)}`);
    const ins = data.insights;
    if (!ins) throw new Error('No insights');

    el.innerHTML = `
      <!-- Summary -->
      <div class="overview-summary">
        <p>${ins.overview || ''}</p>
      </div>

      <!-- Highlights -->
      ${ins.highlights?.length ? `
      <div class="overview-section">
        <h3>⭐ Top Highlights</h3>
        <div class="highlight-grid">
          ${ins.highlights.map(h => `<div class="highlight-pill">${h}</div>`).join('')}
        </div>
      </div>` : ''}

      <!-- Best / Avoid months -->
      <div class="overview-meta-grid">
        ${ins.best_months?.length ? `
        <div class="overview-meta-card">
          <h4>✅ Best Time to Visit</h4>
          <p>${ins.best_months.join(', ')}</p>
        </div>` : ''}
        ${ins.avoid_months?.length ? `
        <div class="overview-meta-card">
          <h4>⚠️ Avoid Visiting In</h4>
          <p>${ins.avoid_months.join(', ')}</p>
        </div>` : ''}
        ${ins.avg_temperature ? `
        <div class="overview-meta-card">
          <h4>🌡️ Average Temperature</h4>
          <p>Summer: ${ins.avg_temperature.summer || '—'} · Winter: ${ins.avg_temperature.winter || '—'}</p>
        </div>` : ''}
        ${ins.visa_info ? `
        <div class="overview-meta-card">
          <h4>🛂 Visa Info</h4>
          <p>${ins.visa_info}</p>
        </div>` : ''}
      </div>

      <!-- Neighborhoods -->
      ${ins.neighborhoods?.length ? `
      <div class="overview-section">
        <h3>🏘️ Key Neighborhoods</h3>
        <div class="neighborhood-grid">
          ${ins.neighborhoods.map(n => `
            <div class="neighborhood-card">
              <strong>${n.name}</strong>
              <p>${n.vibe || ''}</p>
              <span class="nbh-tag">${n.best_for || ''}</span>
            </div>`).join('')}
        </div>
      </div>` : ''}

      <!-- Hidden gems -->
      ${ins.hidden_gems?.length ? `
      <div class="overview-section">
        <h3>💎 Hidden Gems</h3>
        <div class="tips-grid">
          ${ins.hidden_gems.map(g => `
            <div class="tip-item">
              <span class="tip-icon">💎</span>
              <p>${g}</p>
            </div>`).join('')}
        </div>
      </div>` : ''}

      <!-- Transport tips -->
      ${ins.transport_tips?.length ? `
      <div class="overview-section">
        <h3>🚇 Getting Around</h3>
        <div class="tips-grid">
          ${ins.transport_tips.map(t => `
            <div class="tip-item">
              <span class="tip-icon">🚍</span>
              <p>${t}</p>
            </div>`).join('')}
        </div>
      </div>` : ''}

      <!-- CTA -->
      <div style="text-align:center;padding:40px 0 20px">
        <a href="/plan?destination=${encodeURIComponent(dest)}" class="btn-primary btn-lg">
          <i class="fa fa-wand-magic-sparkles"></i> Plan My Trip to ${dest}
        </a>
      </div>`;
  } catch(e) {
    el.innerHTML = `
      <div class="overview-summary">
        <p>Loading insights requires a valid <strong>GEMINI_API_KEY</strong> in your <code>.env</code> file.</p>
        <p style="margin-top:12px">
          <a href="https://aistudio.google.com/app/apikey" target="_blank" class="btn-sm-primary">Get Free Gemini Key →</a>
        </p>
      </div>`;
  }
}

// ── Attractions tab ───────────────────────────────────
async function loadAttractions(dest) {
  const el = document.getElementById('attractionsContent');
  if (!el) return;
  try {
    // Get AI recommendations + real OSM data in parallel
    const [aiData, geoData] = await Promise.all([
      apiGet(`/api/ai/recommendations?destination=${encodeURIComponent(dest)}&category=tourist+attractions&count=12`),
      apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`)
    ]);

    const recs = aiData.recommendations || [];
    const geo  = geoData.geo || {};

    el.innerHTML = `
      <div style="margin-bottom:24px">
        <h3 style="font-size:1.4rem;margin-bottom:6px">Top Attractions in ${dest}</h3>
        <p style="color:var(--text-muted);font-size:14px">
          AI-curated · ${recs.length} places · ${geo.country || ''}
        </p>
      </div>
      <div class="attractions-grid">
        ${recs.map((r, i) => `
          <div class="attraction-card">
            <div class="attraction-card-img"
                 style="background-image:url('https://source.unsplash.com/400x240/?${encodeURIComponent(r.name+' '+dest)}&sig=${i}')">
            </div>
            <div class="attraction-card-body">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px">
                <h4>${r.name}</h4>
                <span style="font-size:18px">${r.price_range || ''}</span>
              </div>
              <p>${r.description || r.why_visit || ''}</p>
              <div class="attraction-tags">
                ${r.best_time ? `<span class="attraction-tag">⏰ ${r.best_time}</span>` : ''}
                ${r.duration  ? `<span class="attraction-tag">⏱ ${r.duration}</span>` : ''}
                ${(r.tags||[]).slice(0,2).map(t => `<span class="attraction-tag">${t}</span>`).join('')}
              </div>
              ${r.tips ? `<p style="font-size:12px;color:var(--gold);margin-top:8px">💡 ${r.tips}</p>` : ''}
            </div>
          </div>`).join('')}
      </div>`;
  } catch(e) {
    el.innerHTML = `<div class="loading-state"><p>Could not load attractions. Ensure Gemini API key is set.</p></div>`;
  }
}

// ── Map tab ───────────────────────────────────────────
async function loadDestMap(dest) {
  const containerId = 'destMapContainer';
  const container   = document.getElementById(containerId);
  if (!container) return;
  if (destMap) { destMap.remove(); destMap = null; }

  try {
    const geoData = destGeo || (await apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`)).geo;
    if (!geoData?.lat) { container.innerHTML = '<div class="loading-state"><p>Location not found on map.</p></div>'; return; }

    const { lat, lon } = geoData;
    destMap = L.map(containerId).setView([lat, lon], 13);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://openstreetmap.org">OpenStreetMap</a> contributors',
      maxZoom: 19
    }).addTo(destMap);

    // City marker
    const cityIcon = L.divIcon({
      html: `<div style="background:var(--ocean);color:white;border-radius:50%;width:40px;height:40px;display:flex;align-items:center;justify-content:center;font-size:18px;box-shadow:0 3px 10px rgba(0,0,0,.3)">✈️</div>`,
      className:'', iconSize:[40,40], iconAnchor:[20,20]
    });
    L.marker([lat, lon], { icon: cityIcon })
      .addTo(destMap)
      .bindPopup(`<strong>${dest}</strong><br>${geoData.country || ''}`)
      .openPopup();

    // Load attractions + hotels + restaurants in parallel
    const [attData, hotelData, restData] = await Promise.all([
      apiGet(`/api/places/attractions?lat=${lat}&lon=${lon}&limit=20`),
      apiGet(`/api/places/hotels?lat=${lat}&lon=${lon}`),
      apiGet(`/api/places/restaurants?lat=${lat}&lon=${lon}`)
    ]);

    const makeIcon = (emoji, bg) => L.divIcon({
      html: `<div style="background:${bg};color:white;border-radius:50%;width:30px;height:30px;display:flex;align-items:center;justify-content:center;font-size:14px;box-shadow:0 2px 6px rgba(0,0,0,.25)">${emoji}</div>`,
      className:'', iconSize:[30,30], iconAnchor:[15,15]
    });

    // Attractions
    (attData.attractions || []).forEach(p => {
      if (p.lat && p.lon) {
        L.marker([p.lat, p.lon], { icon: makeIcon('🎯','#e87040') })
          .addTo(destMap)
          .bindPopup(`<strong>${p.name}</strong><br><small>${(p.kinds||[]).slice(0,2).join(', ')}</small>`);
      }
    });

    // Hotels
    (hotelData.hotels || []).forEach(h => {
      if (h.lat && h.lon) {
        L.marker([h.lat, h.lon], { icon: makeIcon('🏨','#1a6b8a') })
          .addTo(destMap)
          .bindPopup(`<strong>${h.name}</strong><br><small>${h.type || 'hotel'}</small>`);
      }
    });

    // Restaurants
    (restData.restaurants || []).forEach(r => {
      if (r.lat && r.lon) {
        L.marker([r.lat, r.lon], { icon: makeIcon('🍽️','#2d6a4f') })
          .addTo(destMap)
          .bindPopup(`<strong>${r.name}</strong><br><small>${r.cuisine || 'restaurant'}</small>`);
      }
    });

    // Legend
    const legend = L.control({ position: 'bottomright' });
    legend.onAdd = () => {
      const d = L.DomUtil.create('div');
      d.innerHTML = `
        <div style="background:white;padding:12px;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.15);font-size:13px;line-height:1.8">
          <div>🎯 Attractions</div>
          <div>🏨 Hotels</div>
          <div>🍽️ Restaurants</div>
        </div>`;
      return d;
    };
    legend.addTo(destMap);

  } catch(e) {
    container.innerHTML = `<div class="loading-state"><p>Map error: ${e.message}</p></div>`;
  }
}

// ── Hotels tab ────────────────────────────────────────
async function loadHotels(dest) {
  const el = document.getElementById('hotelsContent');
  if (!el) return;
  try {
    const geoData = destGeo || (await apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`)).geo;
    const lat = geoData?.lat, lon = geoData?.lon;
    if (!lat) throw new Error('No coords');

    const data = await apiGet(`/api/places/hotels?lat=${lat}&lon=${lon}`);
    const hotels = data.hotels || [];

    if (!hotels.length) {
      el.innerHTML = `<div class="loading-state"><p>No hotels found via OpenStreetMap for this area. Try zooming out or search on Booking.com.</p></div>`;
      return;
    }

    el.innerHTML = `
      <div style="margin-bottom:24px">
        <h3 style="font-size:1.4rem;margin-bottom:6px">Where to Stay in ${dest}</h3>
        <p style="color:var(--text-muted);font-size:14px">
          ${hotels.length} accommodations found via OpenStreetMap
        </p>
      </div>
      <div>
        ${hotels.map(h => `
          <div class="place-card">
            <div class="place-card-icon">
              ${h.type === 'hostel' ? '🏕️' : h.type === 'guest_house' ? '🏡' : '🏨'}
            </div>
            <div class="place-card-body">
              <h4>${h.name}</h4>
              <div class="place-meta">
                <span><i class="fa fa-tag"></i> ${h.type || 'Hotel'}</span>
                ${h.stars ? `<span>⭐ ${h.stars} stars</span>` : ''}
                ${h.address ? `<span><i class="fa fa-location-dot"></i> ${h.address}</span>` : ''}
                ${h.phone ? `<span><i class="fa fa-phone"></i> ${h.phone}</span>` : ''}
              </div>
              ${h.website ? `<a href="${h.website}" target="_blank" rel="noopener" style="font-size:13px;color:var(--ocean);font-weight:600;margin-top:6px;display:inline-block">Visit Website →</a>` : ''}
            </div>
          </div>`).join('')}
      </div>
      <div style="margin-top:24px;padding:20px;background:var(--ocean-light);border-radius:12px;font-size:14px">
        💡 <strong>Tip:</strong> For pricing and booking, compare on
        <a href="https://www.booking.com/searchresults.html?ss=${encodeURIComponent(dest)}" target="_blank" style="color:var(--ocean);font-weight:600">Booking.com</a> ·
        <a href="https://www.airbnb.com/s/${encodeURIComponent(dest)}" target="_blank" style="color:var(--ocean);font-weight:600">Airbnb</a> ·
        <a href="https://www.hostelworld.com/search?search_keywords=${encodeURIComponent(dest)}" target="_blank" style="color:var(--ocean);font-weight:600">Hostelworld</a>
      </div>`;
  } catch(e) {
    el.innerHTML = `<div class="loading-state"><p>Could not load hotel data.</p></div>`;
  }
}

// ── Food tab ──────────────────────────────────────────
async function loadFood(dest) {
  const el = document.getElementById('foodContent');
  if (!el) return;
  try {
    const [geoRes, aiRes] = await Promise.all([
      apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`),
      apiGet(`/api/ai/recommendations?destination=${encodeURIComponent(dest)}&category=local+restaurants+and+street+food&count=8`)
    ]);

    const geo  = geoRes.geo || {};
    const lat  = geo.lat, lon = geo.lon;
    const aiRecs = aiRes.recommendations || [];

    // Real restaurants from OSM if coords available
    let realRests = [];
    if (lat && lon) {
      const restData = await apiGet(`/api/places/restaurants?lat=${lat}&lon=${lon}`);
      realRests = restData.restaurants || [];
    }

    el.innerHTML = `
      <div style="margin-bottom:28px">
        <h3 style="font-size:1.4rem;margin-bottom:6px">Food & Restaurants in ${dest}</h3>
        <p style="color:var(--text-muted);font-size:14px">AI picks + OpenStreetMap data</p>
      </div>

      ${aiRecs.length ? `
      <div style="margin-bottom:32px">
        <h4 style="font-size:1.1rem;margin-bottom:16px">🤖 AI-Recommended Spots</h4>
        <div class="attractions-grid">
          ${aiRecs.map((r, i) => `
            <div class="attraction-card">
              <div class="attraction-card-img"
                   style="background-image:url('https://source.unsplash.com/400x240/?${encodeURIComponent(r.name+' food '+dest)}&sig=${i+50}')"></div>
              <div class="attraction-card-body">
                <h4>${r.name}</h4>
                <p>${r.description || ''}</p>
                <div class="attraction-tags">
                  ${r.price_range ? `<span class="attraction-tag">${r.price_range}</span>` : ''}
                  ${r.best_time   ? `<span class="attraction-tag">⏰ ${r.best_time}</span>` : ''}
                  ${(r.tags||[]).slice(0,2).map(t=>`<span class="attraction-tag">${t}</span>`).join('')}
                </div>
                ${r.tips ? `<p style="font-size:12px;color:var(--gold);margin-top:8px">💡 ${r.tips}</p>` : ''}
              </div>
            </div>`).join('')}
        </div>
      </div>` : ''}

      ${realRests.length ? `
      <div>
        <h4 style="font-size:1.1rem;margin-bottom:16px">📍 Nearby Restaurants (OpenStreetMap)</h4>
        ${realRests.slice(0, 15).map(r => `
          <div class="place-card">
            <div class="place-card-icon">🍽️</div>
            <div class="place-card-body">
              <h4>${r.name}</h4>
              <div class="place-meta">
                ${r.cuisine ? `<span>🍜 ${r.cuisine}</span>` : ''}
                ${r.opening_hours ? `<span>🕐 ${r.opening_hours}</span>` : ''}
                ${r.vegetarian === 'yes' ? `<span style="color:var(--forest)">🌿 Vegetarian</span>` : ''}
                ${r.vegan === 'yes' ? `<span style="color:var(--forest)">🌱 Vegan</span>` : ''}
                ${r.outdoor_seating === 'yes' ? '<span>☀️ Outdoor</span>' : ''}
              </div>
              ${r.website ? `<a href="${r.website}" target="_blank" rel="noopener" style="font-size:13px;color:var(--ocean);font-weight:600;margin-top:6px;display:inline-block">Website →</a>` : ''}
            </div>
          </div>`).join('')}
      </div>` : ''}`;
  } catch(e) {
    el.innerHTML = `<div class="loading-state"><p>Could not load food data.</p></div>`;
  }
}

// ── Tips tab ──────────────────────────────────────────
async function loadTips(dest) {
  const el = document.getElementById('tipsContent');
  if (!el) return;
  try {
    const tipTypes = [
      { type: 'safety',    label: '🛡️ Safety Tips',      icon: '🛡️' },
      { type: 'cultural',  label: '🌍 Cultural Etiquette', icon: '🤝' },
      { type: 'money',     label: '💵 Money & Budget',     icon: '💵' },
      { type: 'transport', label: '🚇 Getting Around',     icon: '🚍' },
    ];

    // Fetch all tip types in parallel
    const results = await Promise.all(
      tipTypes.map(t => apiGet(`/api/ai/tips?destination=${encodeURIComponent(dest)}&type=${t.type}`))
    );

    el.innerHTML = tipTypes.map((tipType, i) => {
      const tips = results[i]?.tips || [];
      if (!tips.length) return '';
      return `
        <div class="budget-card" style="margin-bottom:20px">
          <h3 style="margin-bottom:16px">${tipType.label}</h3>
          <div class="tips-grid">
            ${tips.map((tip, j) => `
              <div class="tip-item">
                <span class="tip-icon">${['✅','💡','🔹','📌','⭐','🔑','⚠️','🌟'][j % 8]}</span>
                <p>${tip}</p>
              </div>`).join('')}
          </div>
        </div>`;
    }).join('');

    if (!el.innerHTML.trim()) {
      el.innerHTML = `<div class="loading-state"><p>Tips require a Gemini API key.</p></div>`;
    }
  } catch(e) {
    el.innerHTML = `<div class="loading-state"><p>Could not load tips. Ensure GEMINI_API_KEY is set.</p></div>`;
  }
}
