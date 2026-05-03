/* ====================================================
   bookings-maps-places.js — Enhanced features for:
   - Booking platform redirects (flights, trains, buses, hotels, etc.)
   - Google Maps integration with place markers
   - Place details with images and descriptions
   - Restaurant and attraction suggestions
   ==================================================== */

// ── Booking Functions ────────────────────────────────

async function showBookingOptions(category, origin = null, destination = null) {
  const dest = destination || document.getElementById('planDest')?.value || currentDestination;
  const originCity = origin || 'Your City';
  
  if (!dest) {
    showToast('Please select a destination first', 'error');
    return;
  }

  const modal = createModal(`<div id="bookingModal" class="booking-modal"></div>`);
  const container = document.getElementById('bookingModal');
  
  container.innerHTML = `<div class="spinner"></div><p>Loading ${category} options...</p>`;

  try {
    let data;
    switch(category) {
      case 'flights':
        data = await apiGet(`/api/bookings/flights?origin=${encodeURIComponent(originCity)}&destination=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.flights, '✈️ Flight Booking');
        break;
      case 'trains':
        data = await apiGet(`/api/bookings/trains?origin=${encodeURIComponent(originCity)}&destination=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.trains, '🚂 Train Booking');
        break;
      case 'buses':
        data = await apiGet(`/api/bookings/buses?origin=${encodeURIComponent(originCity)}&destination=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.buses, '🚌 Bus Booking');
        break;
      case 'hotels':
        data = await apiGet(`/api/bookings/hotels?destination=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.hotels, '🏨 Hotel Booking');
        break;
      case 'restaurants':
        data = await apiGet(`/api/bookings/restaurants?place=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.restaurants, '🍽️ Restaurants');
        break;
      case 'attractions':
        data = await apiGet(`/api/bookings/attractions?place=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.attractions, '🎟️ Attractions & Tours');
        break;
      case 'insurance':
        data = await apiGet(`/api/bookings/insurance`);
        renderBookingLinks(container, data.insurance, '🛡️ Travel Insurance');
        break;
      case 'visa':
        data = await apiGet(`/api/bookings/visa?destination=${encodeURIComponent(dest)}`);
        renderBookingLinks(container, data.visa, '📄 Visa Information');
        break;
    }
  } catch(e) {
    container.innerHTML = `<p style="color:var(--error)">Failed to load options: ${e.message}</p>`;
  }
}

function renderBookingLinks(container, links, title) {
  if (!links || Object.keys(links).length === 0) {
    container.innerHTML = `<p>No options found. Try another search.</p>`;
    return;
  }

  const html = `
    <div class="booking-content">
      <h2>${title}</h2>
      <div class="booking-grid">
        ${Object.entries(links).map(([key, link]) => `
          <div class="booking-card" onclick="openBookingLink('${link.url.replace(/'/g, "\\'")}')">
            <div class="booking-card-header">
              <span class="booking-emoji">${link.name.split(' ')[0]}</span>
              <h3>${link.name.replace(/^[✈️🚂🚌🏨🍽️🎟️🛡️📄]+ /, '')}</h3>
            </div>
            <p>${link.description}</p>
            <div class="booking-cta">Click to visit →</div>
          </div>
        `).join('')}
      </div>
    </div>`;
  
  container.innerHTML = html;
}

function openBookingLink(url) {
  if (!url) return;
  window.open(url, '_blank', 'noopener,noreferrer');
}

// ── Place Details Functions ──────────────────────────

async function showPlaceDetails(placeName, lat = null, lon = null, xid = null) {
  const modal = createModal(`<div id="placeDetailsModal" class="place-details-modal"></div>`);
  const container = document.getElementById('placeDetailsModal');
  
  container.innerHTML = `<div class="spinner"></div><p>Loading place details...</p>`;

  try {
    const params = new URLSearchParams({
      place: placeName,
      ...(lat && { lat }),
      ...(lon && { lon }),
      ...(xid && { xid })
    });
    
    const data = await apiGet(`/api/places/details?${params}`);
    
    if (data.success && data.place_details) {
      renderPlaceDetails(container, data.place_details);
    } else {
      container.innerHTML = `<p>Could not load place details.</p>`;
    }
  } catch(e) {
    container.innerHTML = `<p style="color:var(--error)">Error: ${e.message}</p>`;
  }
}

function renderPlaceDetails(container, details) {
  const html = `
    <div class="place-details-content">
      <div class="place-header">
        ${details.image ? `<img src="${details.image}" alt="${details.name}" class="place-image" onerror="this.src='https://source.unsplash.com/600x400/?${encodeURIComponent(details.name)}'">` : ''}
        <div class="place-info-overlay">
          <h2>${details.name}</h2>
          ${details.rating ? `<div class="place-rating">⭐ ${details.rating.toFixed(1)}</div>` : ''}
        </div>
      </div>
      
      <div class="place-details-body">
        ${details.description ? `
          <div class="place-section">
            <h3>📍 Description</h3>
            <p>${details.description}</p>
          </div>
        ` : ''}
        
        ${details.website ? `
          <div class="place-section">
            <h3>🌐 Website</h3>
            <a href="${details.website}" target="_blank" class="booking-link">${details.website}</a>
          </div>
        ` : ''}
        
        ${details.phone ? `
          <div class="place-section">
            <h3>📞 Contact</h3>
            <a href="tel:${details.phone}" class="booking-link">${details.phone}</a>
          </div>
        ` : ''}
        
        ${details.opening_hours ? `
          <div class="place-section">
            <h3>🕐 Hours</h3>
            <p>${details.opening_hours}</p>
          </div>
        ` : ''}
        
        ${details.sources && details.sources.length ? `
          <div class="place-section" style="font-size:12px;color:var(--text-muted)">
            <p>Sources: ${details.sources.join(', ')}</p>
          </div>
        ` : ''}
      </div>
    </div>`;
  
  container.innerHTML = html;
}

// ── Maps with Daily Places ───────────────────────────

async function showDayPlanMap(dayNum, places) {
  const modal = createModal(`<div id="dayMapModal" class="day-map-modal">
    <div id="dayMapContainer" style="width:100%;height:500px"></div>
  </div>`);

  const dest = document.getElementById('planDest')?.value || currentDestination;
  if (!dest) return;

  try {
    const mapData = await apiPost('/api/maps/day-plan', {
      destination: dest,
      places: places
    });

    if (!mapData.success) throw new Error('Map data failed');

    const centerLat = mapData.map_data.center.lat;
    const centerLon = mapData.map_data.center.lon;

    // Initialize map
    if (window.dayPlaceMap) window.dayPlaceMap.remove();
    window.dayPlaceMap = L.map('dayMapContainer').setView([centerLat, centerLon], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap'
    }).addTo(window.dayPlaceMap);

    // Add markers for each place
    mapData.map_data.places.forEach((place, i) => {
      const color = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'][i % 5];
      const icon = L.divIcon({
        html: `<div style="background:${color};color:white;border-radius:50%;width:36px;height:36px;display:flex;align-items:center;justify-content:center;font-weight:700;box-shadow:0 2px 8px rgba(0,0,0,0.3)">${i+1}</div>`,
        className: '',
        iconSize: [36, 36],
        iconAnchor: [18, 18]
      });

      const popup = `
        <div class="map-popup">
          <strong>${place.name}</strong>
          <div style="margin-top:8px">
            <a href="${place.directions_url}" target="_blank" class="map-link">📍 Get Directions</a>
          </div>
        </div>`;

      L.marker([place.lat, place.lon], { icon })
        .addTo(window.dayPlaceMap)
        .bindPopup(popup);
    });

    // Fit bounds to all markers
    if (mapData.map_data.places.length > 0) {
      const bounds = mapData.map_data.places.map(p => [p.lat, p.lon]);
      window.dayPlaceMap.fitBounds(bounds, { padding: [50, 50] });
    }

  } catch(e) {
    console.error('Map error:', e);
    document.getElementById('dayMapContainer').innerHTML = `<p style="padding:20px;color:var(--error)">Map failed to load</p>`;
  }
}

// ── Restaurant Suggestions ───────────────────────────

async function showRestaurantSuggestions() {
  const dest = document.getElementById('planDest')?.value || currentDestination;
  
  if (!dest) {
    showToast('Please select a destination first', 'error');
    return;
  }

  const modal = createModal(`<div id="restaurantModal" class="restaurant-modal"></div>`);
  const container = document.getElementById('restaurantModal');
  
  container.innerHTML = `<div class="spinner"></div><p>Finding restaurants...</p>`;

  try {
    const data = await apiGet(`/api/restaurants/suggestions?destination=${encodeURIComponent(dest)}`);
    
    if (data.success && data.suggestions) {
      const html = `
        <div class="restaurant-content">
          <h2>🍽️ Restaurant Suggestions for ${dest}</h2>
          <div class="restaurant-grid">
            ${data.suggestions.map(sugg => `
              <div class="restaurant-card">
                <div class="restaurant-header">
                  <span class="restaurant-emoji">${sugg.emoji}</span>
                  <h3>${sugg.cuisine}</h3>
                </div>
                <div class="restaurant-links">
                  <a href="${sugg.booking_links.google_maps}" target="_blank" class="rest-btn">🗺️ Google Maps</a>
                  <a href="${sugg.booking_links.tripadvisor}" target="_blank" class="rest-btn">✨ TripAdvisor</a>
                  <a href="${sugg.booking_links.yelp}" target="_blank" class="rest-btn">🍴 Yelp</a>
                </div>
              </div>
            `).join('')}
          </div>
        </div>`;
      
      container.innerHTML = html;
    }
  } catch(e) {
    container.innerHTML = `<p style="color:var(--error)">Error: ${e.message}</p>`;
  }
}

// ── Travel Tips ──────────────────────────────────────

async function showTravelTips() {
  const dest = document.getElementById('planDest')?.value || currentDestination;
  
  if (!dest) {
    showToast('Please select a destination first', 'error');
    return;
  }

  const modal = createModal(`<div id="travelTipsModal" class="travel-tips-modal"></div>`);
  const container = document.getElementById('travelTipsModal');
  
  container.innerHTML = `<div class="spinner"></div><p>Loading travel information...</p>`;

  try {
    const data = await apiGet(`/api/destination/travel-tips?destination=${encodeURIComponent(dest)}`);
    
    if (data.success && data.travel_tips) {
      const tips = data.travel_tips.tips;
      const html = `
        <div class="travel-tips-content">
          <h2>✈️ Travel Guide for ${dest}</h2>
          
          ${tips.best_time_to_visit ? `
            <div class="tip-card">
              <h3>🗓️ Best Time to Visit</h3>
              <p>${tips.best_time_to_visit}</p>
            </div>
          ` : ''}
          
          ${tips.local_customs && tips.local_customs.length ? `
            <div class="tip-card">
              <h3>🤝 Local Customs</h3>
              <ul>
                ${tips.local_customs.map(c => `<li>✓ ${c}</li>`).join('')}
              </ul>
            </div>
          ` : ''}
          
          ${tips.must_try_foods && tips.must_try_foods.length ? `
            <div class="tip-card">
              <h3>🍜 Must Try Foods</h3>
              <div class="food-tags">
                ${tips.must_try_foods.map(f => `<span class="tag">${f}</span>`).join('')}
              </div>
            </div>
          ` : ''}
          
          ${tips.transportation ? `
            <div class="tip-card">
              <h3>🚗 Getting Around</h3>
              <p>${tips.transportation}</p>
            </div>
          ` : ''}
          
          ${tips.currency_info ? `
            <div class="tip-card">
              <h3>💰 Currency</h3>
              <p><strong>${tips.currency_info.name}</strong> (${tips.currency_info.code}) ${tips.currency_info.symbol}</p>
            </div>
          ` : ''}
          
          ${tips.language_tips && tips.language_tips.phrases ? `
            <div class="tip-card">
              <h3>🗣️ Language Phrases</h3>
              <p><strong>${tips.language_tips.language}</strong></p>
              <ul>
                ${tips.language_tips.phrases.map(p => `<li>• ${p}</li>`).join('')}
              </ul>
            </div>
          ` : ''}
        </div>`;
      
      container.innerHTML = html;
    }
  } catch(e) {
    container.innerHTML = `<p style="color:var(--error)">Error: ${e.message}</p>`;
  }
}

// ── Modal Helper ─────────────────────────────────────

function createModal(content) {
  let modal = document.getElementById('featureModal');
  if (!modal) {
    modal = document.createElement('div');
    modal.id = 'featureModal';
    modal.className = 'feature-modal';
    modal.innerHTML = `
      <div class="modal-overlay" onclick="closeFeatureModal()"></div>
      <div class="modal-content"></div>`;
    document.body.appendChild(modal);
  }
  
  modal.querySelector('.modal-content').innerHTML = `
    <button class="modal-close" onclick="closeFeatureModal()">✕</button>
    ${content}`;
  modal.style.display = 'flex';
  return modal.querySelector('.modal-content');
}

function closeFeatureModal() {
  const modal = document.getElementById('featureModal');
  if (modal) modal.style.display = 'none';
  if (window.dayPlaceMap) {
    window.dayPlaceMap.remove();
    window.dayPlaceMap = null;
  }
}

// ── Navigation Helper ────────────────────────────────

async function navigateToPlace(placeName) {
  try {
    const data = await apiGet(`/api/maps/navigation?origin=${encodeURIComponent(currentDestination)}&destination=${encodeURIComponent(placeName)}`);
    
    if (data.success) {
      // Open in new tab - user can choose their preferred maps app
      window.open(data.navigation.google_maps, '_blank', 'noopener,noreferrer');
    }
  } catch(e) {
    console.error('Navigation error:', e);
  }
}
