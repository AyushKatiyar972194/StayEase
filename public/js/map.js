function escapeMapHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

// Initialize map when the window loads
window.addEventListener('load', function() {
    if (!window.mapToken || typeof window.mapToken !== 'string' || !window.mapToken.trim()) {
        showMapError('Map configuration error - token not available');
        return;
    }

    if (!window.listing?.geometry?.coordinates) {
        showMapError('Map configuration error - coordinates not available');
        return;
    }

    if (typeof mapboxgl === 'undefined') {
        showMapError('Map library failed to load');
        return;
    }

    try {
        mapboxgl.accessToken = window.mapToken.trim();
        const map = new mapboxgl.Map({
            container: 'map',
            style: 'mapbox://styles/mapbox/streets-v11',
            center: window.listing.geometry.coordinates,
            zoom: 10
        });

        const safeLocation = escapeMapHtml(window.listing.location || 'Property Location');
        new mapboxgl.Marker({ color: 'red' })
            .setLngLat(window.listing.geometry.coordinates)
            .setPopup(
                new mapboxgl.Popup({ offset: 25 })
                    .setHTML(`<h4>${safeLocation}</h4><p>Exact location will be provided after booking</p>`)
            )
            .addTo(map);

        map.addControl(new mapboxgl.NavigationControl(), 'top-right');
        window.mapInstance = map;
    } catch (error) {
        console.error('Error initializing map:', error);
        showMapError(error.message);
    }
});

// Helper function to show map errors
function showMapError(message) {
    const mapContainer = document.getElementById('map');
    if (mapContainer) {
        mapContainer.innerHTML = `
            <div class="alert alert-warning" style="margin: 20px;">
                <h5>Map temporarily unavailable</h5>
                <p>${escapeMapHtml(message)}</p>
                <p>Location: ${escapeMapHtml(window.listing?.location || 'Not specified')}</p>
            </div>
        `;
    }
}

// Sidebar toggle function
function toggleSidebar(id) {
    try {
        const elem = document.getElementById(id);
        if (!elem) return;

        const collapsed = elem.classList.toggle('collapsed');
        const padding = {};
        padding[id] = collapsed ? 0 : 300;

        if (window.mapInstance) {
            window.mapInstance.easeTo({
                padding: padding,
                duration: 1000
            });
        }
    } catch (error) {
        console.error('Error toggling sidebar:', error);
    }
}
