/**
 * Leaflet.js Map Module — Light Theme
 * 100 Kampus Pulau Jawa + Searchable
 */

let map = null;
let markersLayer = null;
let campusMarkersLayer = null;
let geojsonLayer = null;

function initMap(kosList) {
    if (map) { map.remove(); }

    map = L.map('map', {
        zoomControl: true,
        attributionControl: true,
        scrollWheelZoom: true
    }).setView(MAP_CENTER, MAP_ZOOM);

    // LIGHT tile layer (OpenStreetMap standard — jelas dan mudah dibaca)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        maxZoom: 19
    }).addTo(map);

    campusMarkersLayer = L.layerGroup().addTo(map);
    markersLayer = L.layerGroup().addTo(map);
}

function filterMapByCampus(campusLat, campusLng, campusNama, campusKode, kosList) {
    if (!map) return;
    if (markersLayer) markersLayer.clearLayers();
    if (campusMarkersLayer) campusMarkersLayer.clearLayers();

    // Add prominent campus marker
    const campusIcon = L.divIcon({
        className: 'campus-marker-main',
        html: `
            <div style="position:relative;width:30px;height:30px;">
                <div style="position:absolute;width:30px;height:30px;background:#2563eb;border-radius:50%;border:3px solid #fff;box-shadow:0 0 15px rgba(37,99,235,0.6);animation:campusPulse 2s infinite;"></div>
                <div style="position:absolute;top:-22px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#2563eb;color:#fff;font-size:0.75rem;font-weight:700;padding:3px 10px;border-radius:6px;box-shadow:0 2px 8px rgba(0,0,0,0.3);">
                    🎓 ${campusKode}
                </div>
            </div>`,
        iconSize: [30, 30], iconAnchor: [15, 15]
    });

    L.marker([campusLat, campusLng], { icon: campusIcon })
        .addTo(campusMarkersLayer)
        .bindPopup(`<div class="popup-title">🎓 ${campusNama}</div>
            <div class="popup-info"><span class="label">Kode</span><span class="value" style="color:#2563eb;font-weight:700;">${campusKode}</span></div>`);

    // Add kos markers
    if (kosList && kosList.length > 0) {
        addKosMarkers(kosList);
        const bounds = L.latLngBounds([[campusLat, campusLng]]);
        kosList.forEach(k => bounds.extend([k.latitude, k.longitude]));
        map.flyToBounds(bounds.pad(0.3), { duration: 1.2, maxZoom: 15 });
    } else {
        map.flyTo([campusLat, campusLng], 14, { duration: 1.2 });
    }
}

function resetMapView() {
    if (!map) return;
    if (markersLayer) markersLayer.clearLayers();
    if (campusMarkersLayer) campusMarkersLayer.clearLayers();
    map.flyTo(MAP_CENTER, MAP_ZOOM, { duration: 1 });
}

function loadGeoJSON() {
    // Intentionally disabled. GeoJSON wilayah.geojson mainly contains Surabaya data 
    // and gets confusing when searching nationwide campuses like UGM or UNDIP.
}

function addKosMarkers(kosList) {
    kosList.forEach(kos => {
        const mlClass = kos.ml_class || {};
        const color = mlClass.color || '#2563eb';
        const radius = 9;

        const marker = L.circleMarker([kos.latitude, kos.longitude], {
            radius, fillColor: color, color: '#fff', weight: 2, opacity: 1, fillOpacity: 0.85
        });

        const facList = [];
        if (kos.wifi) facList.push('📶 WiFi');
        if (kos.ac) facList.push('❄️ AC');
        if (kos.parkir) facList.push('🅿️ Parkir');

        marker.bindPopup(`
            <div style="min-width:200px;">
                <div class="popup-title">🏠 ${kos.nama}</div>
                <div class="popup-info"><span class="label">Kampus</span><span class="value" style="color:#2563eb;font-weight:700;">${kos.kampus||'-'}</span></div>
                <div class="popup-info"><span class="label">Kota</span><span class="value">${kos.kota||'-'}</span></div>
                <div class="popup-info"><span class="label">Harga</span><span class="value">Rp ${kos.harga_sewa.toLocaleString('id-ID')}</span></div>
                <div class="popup-info"><span class="label">Jarak</span><span class="value">${kos.jarak_kampus} km</span></div>
                <div class="popup-info"><span class="label">Fasilitas</span><span class="value">${kos.fasilitas_score}/10</span></div>
                <div class="popup-info"><span class="label">Keamanan</span><span class="value">${'★'.repeat(kos.keamanan_score)}${'☆'.repeat(5-kos.keamanan_score)}</span></div>
                <div class="popup-info"><span class="label">Extra</span><span class="value">${facList.join(' ')||'-'}</span></div>
                <div class="popup-badge" style="background:${color}20;color:${color};border:1px solid ${color}50;">${mlClass.label||'N/A'}</div>
            </div>`);

        marker.on('mouseover', function() { this.setStyle({radius:12,weight:3}); this.openPopup(); });
        marker.on('mouseout', function() { this.setStyle({radius,weight:2}); });
        markersLayer.addLayer(marker);
    });
}

// CSS animations
const mapStyle = document.createElement('style');
mapStyle.textContent = `
    @keyframes campusPulse {
        0%,100% { box-shadow: 0 0 12px rgba(220,38,38,0.5); }
        50% { box-shadow: 0 0 24px rgba(220,38,38,0.8); }
    }
    .leaflet-tooltip-custom {
        background: #fff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        color: #1e293b !important;
        font-family: 'Inter', sans-serif !important;
        padding: 6px 10px !important;
        font-size: 0.8rem !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
    }
`;
document.head.appendChild(mapStyle);
