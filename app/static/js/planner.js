/* ====================================================
   planner.js — Trip Planner: form, AI generation,
                itinerary render, map, budget, tips
   ==================================================== */

let selectedBudget = 'mid-range';
let selectedInterests = [];
let currentItinerary = null;
let plannerMap = null;
let destSearchTimer = null;

// ── Init ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const urlParams = new URLSearchParams(window.location.search);
  const dest = urlParams.get('destination');
  const days = urlParams.get('days');
  const budget = urlParams.get('budget');

  if (dest) {
    const el = document.getElementById('planDest');
    if (el) { el.value = dest; onDestinationTyped(dest); }
  }
  if (days) {
    const el = document.getElementById('planDays');
    if (el) el.value = days;
  }
  if (budget && ['budget','mid-range','luxury'].includes(budget)) {
    selectBudget(budget);
  }
});

// ── Destination autocomplete ─────────────────────────
function handleDestInput(val) {
  clearTimeout(destSearchTimer);
  const list = document.getElementById('destList');
  if (!val || val.length < 2) { list.classList.remove('show'); return; }
  destSearchTimer = setTimeout(async () => {
    try {
      const data = await apiGet(`/api/destination/search?q=${encodeURIComponent(val)}`);
      if (!data.results?.length) { list.classList.remove('show'); return; }
      list.innerHTML = data.results.slice(0, 6).map(r => `
        <div class="autocomplete-item" onclick="selectDest('${r.name.replace(/'/g,"\\'")}')">
          <i class="fa fa-location-dot"></i>
          <div>
            <strong>${r.name}</strong>
            <span style="font-size:11px;color:var(--text-muted)">${(r.full_name||'').split(',').slice(1,3).join(',').trim()}</span>
          </div>
        </div>`).join('');
      list.classList.add('show');
    } catch(e) { list.classList.remove('show'); }
  }, 350);
}

function selectDest(name) {
  document.getElementById('planDest').value = name;
  document.getElementById('destList').classList.remove('show');
  onDestinationTyped(name);
}

document.addEventListener('click', e => {
  if (!e.target.closest('.autocomplete-wrap')) {
    document.getElementById('destList')?.classList.remove('show');
  }
});

async function onDestinationTyped(dest) {
  if (!dest || dest.length < 3) return;
  currentDestination = dest; // for chat widget
  const preview = document.getElementById('destPreview');
  const placeholder = document.getElementById('previewPlaceholder');
  if (preview) preview.style.display = 'block';

  // Load preview images + weather in background
  try {
    const [infoData, weatherData] = await Promise.all([
      apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`),
      apiGet(`/api/weather/current?city=${encodeURIComponent(dest)}`)
    ]);

    // Images
    const imgContainer = document.getElementById('destImages');
    if (imgContainer && infoData.images?.length) {
      imgContainer.innerHTML = infoData.images.slice(0,3).map(img => `
        <img src="${img.url}" alt="${img.alt}" loading="lazy"
             onerror="this.src='https://source.unsplash.com/400x200/?travel,${encodeURIComponent(dest)}'">
      `).join('');
    }

    // Weather
    const weatherEl = document.getElementById('destWeather');
    if (weatherEl && weatherData.weather) {
      const w = weatherData.weather;
      weatherEl.innerHTML = `
        <div class="preview-weather">
          <img src="${w.icon_url}" alt="${w.description}" width="40">
          <div>
            <strong>${w.temp}°C</strong>
            <span>${w.description}</span>
            <small>${w.city}, ${w.country||''}</small>
          </div>
          <div class="weather-extra">
            <span>💧 ${w.humidity}%</span>
            <span>💨 ${w.wind_speed} m/s</span>
          </div>
        </div>`;
    }
  } catch(e) { /* silently fail */ }
}

// ── Budget selector ──────────────────────────────────
function selectBudget(budget) {
  selectedBudget = budget;
  document.querySelectorAll('.budget-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.budget === budget);
  });
}

// ── Interest toggles ─────────────────────────────────
function toggleInterest(btn) {
  btn.classList.toggle('active');
  const interest = btn.dataset.interest;
  if (btn.classList.contains('active')) {
    if (!selectedInterests.includes(interest)) selectedInterests.push(interest);
  } else {
    selectedInterests = selectedInterests.filter(i => i !== interest);
  }
}

// ── NLP parse on plan page ───────────────────────────
async function parsePlanNlp() {
  const input = document.getElementById('nlpTextarea')?.value.trim();
  if (!input) { showToast('Please describe your trip', 'error'); return; }

  const btn = document.querySelector('.nlp-parse-btn');
  btn.textContent = '⏳ Analyzing...';
  btn.disabled = true;

  try {
    const data = await apiPost('/api/ai/parse-preferences', { input });
    if (data.success && data.preferences) {
      const p = data.preferences;
      if (p.destination) { document.getElementById('planDest').value = p.destination; onDestinationTyped(p.destination); }
      if (p.days)         document.getElementById('planDays').value = p.days;
      if (p.budget)       selectBudget(p.budget);
      if (p.interests?.length) {
        p.interests.forEach(interest => {
          const btn = document.querySelector(`.interest-btn[data-interest="${interest}"]`);
          if (btn && !btn.classList.contains('active')) { btn.classList.add('active'); selectedInterests.push(interest); }
        });
      }
      showToast(`✨ Parsed! Destination: ${p.destination || '?'}, Days: ${p.days || '?'}`, 'success');
    }
  } catch(e) {
    showToast('Parse failed — check your Gemini API key', 'error');
  } finally {
    btn.textContent = '🧠 Parse with AI';
    btn.disabled = false;
  }
}

// ── Generate itinerary ───────────────────────────────
async function generateItinerary() {
  const dest    = document.getElementById('planDest')?.value.trim();
  const days    = parseInt(document.getElementById('planDays')?.value) || 5;
  const travelers = parseInt(document.getElementById('planTravelers')?.value) || 2;
  const style   = document.getElementById('travelStyle')?.value || 'balanced';

  if (!dest) { showToast('Please enter a destination', 'error'); document.getElementById('planDest').focus(); return; }
  if (days < 1 || days > 30) { showToast('Days must be between 1 and 30', 'error'); return; }

  // UI: loading state
  const btn = document.getElementById('generateBtn');
  document.getElementById('generateBtnText').style.display = 'none';
  document.getElementById('generateBtnLoading').style.display = 'inline-flex';
  btn.disabled = true;

  // Hide placeholder, show loading
  document.getElementById('previewPlaceholder').style.display = 'none';
  document.getElementById('itineraryResult').style.display = 'none';
  showPlannerLoading();

  try {
    const data = await apiPost('/api/ai/itinerary', {
      destination: dest,
      days, travelers, budget: selectedBudget,
      interests: selectedInterests,
      travel_style: style
    });

    if (!data.success) throw new Error(data.error || 'Generation failed');

    currentItinerary = data.itinerary;
    sessionStorage.setItem('wanderai_itinerary', JSON.stringify(currentItinerary));

    hidePlannerLoading();
    renderItineraryResult(currentItinerary);
    showToast(`✨ ${days}-day itinerary for ${dest} is ready!`, 'success');
    currentDestination = dest;

  } catch(e) {
    hidePlannerLoading();
    document.getElementById('previewPlaceholder').style.display = 'flex';
    showToast(`Error: ${e.message}`, 'error');
    console.error(e);
  } finally {
    document.getElementById('generateBtnText').style.display = 'inline-flex';
    document.getElementById('generateBtnLoading').style.display = 'none';
    btn.disabled = false;
  }
}

function showPlannerLoading() {
  let el = document.getElementById('plannerLoading');
  if (!el) {
    el = document.createElement('div');
    el.id = 'plannerLoading';
    el.className = 'planner-loading';
    el.innerHTML = `
      <div class="pl-spinner"></div>
      <h3>Crafting your perfect trip…</h3>
      <p class="pl-sub" id="plLoadingMsg">Consulting Gemini AI</p>`;
    document.getElementById('planPreview').appendChild(el);
  }
  el.style.display = 'flex';
  const msgs = [
    'Consulting Gemini AI…', 'Researching attractions…',
    'Planning day-by-day activities…', 'Finding local food spots…',
    'Calculating your budget…', 'Adding cultural tips…',
    'Almost done — putting it all together…'
  ];
  let i = 0;
  el._interval = setInterval(() => {
    const msgEl = document.getElementById('plLoadingMsg');
    if (msgEl) msgEl.textContent = msgs[i % msgs.length];
    i++;
  }, 1800);
}

function hidePlannerLoading() {
  const el = document.getElementById('plannerLoading');
  if (el) { clearInterval(el._interval); el.style.display = 'none'; }
}

// ── Render itinerary ─────────────────────────────────
function renderItineraryResult(data) {
  renderItineraryHero(data, 'itineraryHeader');
  renderDays(data.days || [], 'daysContainer');
  renderBudget(data.total_budget_estimate, 'budgetContainer');
  renderTips(data, 'tipsContainer');

  document.getElementById('itineraryResult').style.display = 'block';
  document.getElementById('itineraryResult').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Shared render functions (used by itinerary.html too) ──────
function renderItineraryHero(data, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  const dest = document.getElementById('planDest')?.value || data.destination || 'Your Trip';
  const days = (data.days || []).length;
  el.innerHTML = `
    <div class="itin-hero-inner">
      <div class="itin-hero-left">
        <div class="itin-hero-emoji">✈️</div>
        <div>
          <h2>${data.destination || dest}</h2>
          <p>${data.summary || ''}</p>
        </div>
      </div>
      <div class="itin-hero-stats">
        <div class="itin-stat"><strong>${days}</strong><span>Days</span></div>
        ${data.best_time_to_visit ? `<div class="itin-stat"><strong>🗓️</strong><span>${data.best_time_to_visit}</span></div>` : ''}
        ${data.currency ? `<div class="itin-stat"><strong>💱</strong><span>${data.currency}</span></div>` : ''}
        ${data.timezone ? `<div class="itin-stat"><strong>🕐</strong><span>${data.timezone}</span></div>` : ''}
      </div>
      ${data.emergency_numbers ? `
      <div class="itin-emergency">
        🚨 Emergency:
        ${data.emergency_numbers.police ? `Police: ${data.emergency_numbers.police}` : ''}
        ${data.emergency_numbers.ambulance ? `· Ambulance: ${data.emergency_numbers.ambulance}` : ''}
      </div>` : ''}
    </div>`;
}

function renderDays(days, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (!days.length) { el.innerHTML = '<p style="color:var(--text-muted);text-align:center;padding:40px">No day plans generated.</p>'; return; }

  el.innerHTML = days.map((day, idx) => `
    <div class="day-card" id="day-${idx}">
      <div class="day-card-header" onclick="toggleDay(${idx})">
        <div class="day-num">${day.day || idx+1}</div>
        <div>
          <h3>${day.theme || `Day ${day.day || idx+1}`}</h3>
          <p>${day.transport || ''} ${day.daily_budget ? '· Budget: ' + day.daily_budget : ''}</p>
        </div>
        <span class="day-toggle" id="day-toggle-${idx}">▼</span>
      </div>
      <div class="day-card-body ${idx === 0 ? 'open' : ''}" id="day-body-${idx}">
        ${renderTimeSlot('morning', '🌅', day.morning)}
        ${renderTimeSlot('afternoon', '☀️', day.afternoon)}
        ${renderTimeSlot('evening', '🌆', day.evening)}
        ${day.meals ? renderMeals(day.meals) : ''}
        ${day.morning?.tips || day.afternoon?.tips || day.evening?.tips ? `
          <div class="day-tip">
            💡 ${day.morning?.tips || day.afternoon?.tips || day.evening?.tips}
          </div>` : ''}
      </div>
    </div>`).join('');
}

function renderTimeSlot(period, emoji, slot) {
  if (!slot) return '';
  const activities = Array.isArray(slot.activities) ? slot.activities : [];
  const label = period.charAt(0).toUpperCase() + period.slice(1);
  return `
    <div class="time-slot time-slot-${period}">
      <div class="time-slot-header">
        <div class="time-slot-icon">${emoji}</div>
        <h4>${label}</h4>
        <span>${slot.time || ''}</span>
        ${slot.estimated_cost ? `<span class="cost">${slot.estimated_cost}</span>` : ''}
      </div>
      <div class="activity-list">
        ${activities.map(a => `<div class="activity-item"><span>${a}</span></div>`).join('')}
        ${slot.place ? `<div class="activity-item place-link" style="color:var(--ocean);font-weight:600;cursor:pointer" onclick="showPlaceDetails('${slot.place.replace(/'/g, "\\'")}', ${slot.lat || 'null'}, ${slot.lon || 'null'}, '${slot.xid || ''}')"><span>📍 ${slot.place}</span></div>` : ''}
      </div>
    </div>`;
}

function renderMeals(meals) {
  return `
    <div class="meal-row">
      ${meals.breakfast ? `<div class="meal-item"><div class="meal-label">Breakfast</div><p>${meals.breakfast}</p></div>` : ''}
      ${meals.lunch ? `<div class="meal-item"><div class="meal-label">Lunch</div><p>${meals.lunch}</p></div>` : ''}
      ${meals.dinner ? `<div class="meal-item"><div class="meal-label">Dinner</div><p>${meals.dinner}</p></div>` : ''}
    </div>`;
}

function toggleDay(idx) {
  const body = document.getElementById(`day-body-${idx}`);
  const icon = document.getElementById(`day-toggle-${idx}`);
  if (body) body.classList.toggle('open');
  if (icon) icon.textContent = body.classList.contains('open') ? '▲' : '▼';
}

function renderBudget(budget, containerId) {
  const el = document.getElementById(containerId);
  if (!el || !budget) return;
  const rows = [
    { label: '🏨 Accommodation', key: 'accommodation' },
    { label: '🍽️ Food & Drinks',  key: 'food' },
    { label: '🎟️ Activities',     key: 'activities' },
    { label: '🚗 Transport',      key: 'transport' },
  ];
  el.innerHTML = `
    <div class="budget-card">
      <h3>💰 Estimated Budget Breakdown</h3>
      ${rows.map(r => budget[r.key] ? `
        <div class="budget-row">
          <span>${r.label}</span>
          <strong>${budget[r.key]}</strong>
        </div>` : '').join('')}
      ${budget.total ? `
        <div class="budget-row budget-total">
          <span>✈️ Total Estimate</span>
          <strong style="color:var(--ocean);font-size:1.1rem">${budget.total}</strong>
        </div>` : ''}
    </div>
    <div class="budget-card" style="background:var(--gold-light);border-color:var(--gold)">
      <p style="font-size:14px;color:var(--text-muted)">
        ⚠️ Budget estimates are approximate and based on average traveler spending. 
        Actual costs may vary based on season, exchange rates, and personal choices.
      </p>
    </div>`;
}

function renderTips(data, containerId) {
  const el = document.getElementById(containerId);
  if (!el) return;
  const sections = [
    { title: '🌍 Cultural Tips', items: data.cultural_tips || [] },
    { title: '🛡️ Safety Tips',   items: data.safety_tips || [] },
    { title: '🍜 Must-Try Foods', items: data.must_try_foods || [] },
    { title: '🎒 Packing List',   items: data.packing_list || [] },
  ];
  el.innerHTML = sections.filter(s => s.items.length).map(s => `
    <div class="budget-card">
      <h3>${s.title}</h3>
      <div class="tips-grid">
        ${s.items.map((item, i) => `
          <div class="tip-item">
            <span class="tip-icon">${['✅','💡','🔹','📌','⭐'][i % 5]}</span>
            <p>${item}</p>
          </div>`).join('')}
      </div>
    </div>`).join('');
}

function renderPacking(items, containerId) {
  const el = document.getElementById(containerId);
  if (!el || !items.length) return;
  const categories = {
    '👔 Clothing':   items.filter(i => /shirt|pant|dress|jacket|shoe|sock|underwear|cloth|wear/i.test(i)),
    '💊 Health':     items.filter(i => /medicine|pill|sunscreen|mosquito|first aid|health/i.test(i)),
    '📱 Tech':       items.filter(i => /phone|charger|adapter|camera|laptop|power/i.test(i)),
    '📄 Documents':  items.filter(i => /passport|visa|insurance|booking|ticket|document|id/i.test(i)),
    '🧴 Toiletries': items.filter(i => /shampoo|toothbrush|soap|deodorant|toilet/i.test(i)),
    '🎒 Other':      items.filter(i => !/shirt|pant|dress|jacket|shoe|sock|underwear|cloth|wear|medicine|pill|sunscreen|mosquito|first aid|health|phone|charger|adapter|camera|laptop|power|passport|visa|insurance|booking|ticket|document|id|shampoo|toothbrush|soap|deodorant|toilet/i.test(i))
  };
  el.innerHTML = Object.entries(categories)
    .filter(([_, v]) => v.length)
    .map(([cat, catItems]) => `
      <div class="budget-card">
        <h3>${cat}</h3>
        <div class="packing-grid">
          ${catItems.map(item => `
            <label class="packing-item">
              <input type="checkbox" onchange="this.closest('.packing-item').classList.toggle('checked', this.checked)">
              <span>${item}</span>
            </label>`).join('')}
        </div>
      </div>`).join('');
}

// ── Itinerary tabs ───────────────────────────────────
function showItineraryTab(tab) {
  document.querySelectorAll('.itab').forEach(b => b.classList.toggle('active', b.textContent.toLowerCase().includes(tab.slice(0,3))));
  document.querySelectorAll('.itab-content').forEach(c => c.classList.toggle('active', c.id === `itab-${tab}`));

  if (tab === 'map' && currentItinerary) {
    setTimeout(() => initItineraryMap(currentItinerary, 'itineraryMap'), 100);
  }
}

// ── Itinerary map ─────────────────────────────────────
async function initItineraryMap(itinerary, mapId) {
  const dest = itinerary.destination || document.getElementById('planDest')?.value;
  if (!dest) return;
  if (plannerMap) { plannerMap.remove(); plannerMap = null; }

  const container = document.getElementById(mapId);
  if (!container || container._leaflet_id) return;

  try {
    const geo = await apiGet(`/api/destination/info?destination=${encodeURIComponent(dest)}`);
    const lat = geo.geo?.lat || 48.8566;
    const lon = geo.geo?.lon || 2.3522;

    plannerMap = L.map(mapId).setView([lat, lon], 12);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://openstreetmap.org">OpenStreetMap</a>'
    }).addTo(plannerMap);

    // Add main destination marker
    const mainIcon = L.divIcon({
      html: `<div style="background:var(--ocean);color:white;border-radius:50%;width:36px;height:36px;display:flex;align-items:center;justify-content:center;font-size:16px;box-shadow:0 2px 8px rgba(0,0,0,0.3)">✈️</div>`,
      className: '', iconSize: [36, 36], iconAnchor: [18, 18]
    });
    L.marker([lat, lon], { icon: mainIcon })
      .addTo(plannerMap)
      .bindPopup(`<strong>${dest}</strong><br>${itinerary.summary || ''}`)
      .openPopup();

    // Load and pin attractions
    const attractions = await apiGet(`/api/places/attractions?lat=${lat}&lon=${lon}&limit=15`);
    (attractions.attractions || []).forEach((place, i) => {
      const icon = L.divIcon({
        html: `<div style="background:var(--sunset);color:white;border-radius:50%;width:28px;height:28px;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;box-shadow:0 2px 6px rgba(0,0,0,0.25)">${i+1}</div>`,
        className: '', iconSize: [28, 28], iconAnchor: [14, 14]
      });
      if (place.lat && place.lon) {
        L.marker([place.lat, place.lon], { icon })
          .addTo(plannerMap)
          .bindPopup(`<strong>${place.name}</strong><br><small>${(place.kinds||[]).slice(0,2).join(', ')}</small>`);
      }
    });
  } catch(e) {
    console.error('Map error:', e);
  }
}
