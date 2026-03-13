import React, { useMemo, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Component to handle auto-panning when truck moves
const AutoCenter = ({ position }) => {
    const map = useMap();
    useEffect(() => {
        if (position && !isNaN(position[0])) {
            map.panTo(position, { animate: true, duration: 1 });
        }
    }, [position, map]);
    return null;
};

const cityCoords = {
    "Chennai, TN": [13.0827, 80.2707],
    "Coimbatore, TN": [11.0168, 76.9558],
    "Madurai, TN": [9.9252, 78.1198],
    "Salem, TN": [11.6643, 78.1460],
    "Trichy, TN": [10.7905, 78.7047],
    "Erode, TN": [11.3410, 77.7172],
    "Tiruppur, TN": [11.1085, 77.3411],
    "Vellore, TN": [12.9165, 79.1325],
    "Thoothukudi, TN": [8.7642, 78.1348],
    "Nagercoil, TN": [8.1831, 77.4119],
    "Thanjavur, TN": [10.7870, 79.1378],
    "Dindigul, TN": [10.3673, 77.9803],
    "Hyderabad, IN": [17.3850, 78.4867],
    "Mumbai, IN": [19.0760, 72.8777],
    "Delhi, IN": [28.6139, 77.2090],
    "Bangalore, IN": [12.9716, 77.5946],
    "New York, NY": [40.7128, -74.0060],
    "Memphis, TN": [35.1495, -90.0490]
};

// Custom Premium SVG Icons for Leaflet
const createCustomIcon = (color, scale = 1, isPulse = false, type = 'pin') => {
    const pulseHtml = isPulse ? `
        <div class="absolute inset-0 flex items-center justify-center">
            <div class="w-12 h-12 bg-teal-400/20 rounded-full animate-ping"></div>
        </div>
    ` : '';

    const iconSvg = type === 'truck' ? `
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M1 14h3m15 0h3M3 8h10.272a2 2 0 0 1 1.664.89l2.857 4.283A2 2 0 0 1 19.457 14.23L19 19H5l-.4-5M5 19a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm14 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4z" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M13 14V8" stroke="${color}" stroke-width="2" stroke-linecap="round"/>
        </svg>
    ` : `
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z" fill="${color}" stroke="white" stroke-width="1.5"/>
            <circle cx="12" cy="9" r="2.5" fill="white"/>
        </svg>
    `;

    return L.divIcon({
        className: 'custom-div-icon',
        html: `
            <div class="relative flex items-center justify-center" style="transform: scale(${scale});">
                ${pulseHtml}
                <div class="bg-white p-1.5 rounded-lg shadow-lg border border-slate-100">
                    ${iconSvg}
                </div>
            </div>
        `,
        iconSize: [40, 40],
        iconAnchor: [20, 20],
        popupAnchor: [0, -20]
    });
};

const ShipmentMap = ({ origin, destination, currentLocation, status, currentLat, currentLng, originLat, originLng, destLat, destLng, optimized_polyline }) => {
    const originPos = useMemo(() => {
        if (originLat && originLng) return [originLat, originLng];
        return (origin && cityCoords[origin]) ? cityCoords[origin] : [13.0827, 80.2707];
    }, [origin, originLat, originLng]);

    const destPos = useMemo(() => {
        if (destLat && destLng) return [destLat, destLng];
        return (destination && cityCoords[destination]) ? cityCoords[destination] : [11.0168, 76.9558];
    }, [destination, destLat, destLng]);

    const livePos = useMemo(() => {
        const lat = parseFloat(currentLat);
        const lng = parseFloat(currentLng);
        if (!isNaN(lat) && !isNaN(lng)) return [lat, lng];
        return (currentLocation && cityCoords[currentLocation]) ? cityCoords[currentLocation] : null;
    }, [currentLocation, currentLat, currentLng]);

    const center = useMemo(() => {
        if (livePos) return livePos;
        return [
            (originPos[0] + destPos[0]) / 2,
            (originPos[1] + destPos[1]) / 2
        ];
    }, [livePos, originPos, destPos]);

    const icons = {
        origin: createCustomIcon('#94a3b8', 1, false, 'pin'), // slate-400
        destination: createCustomIcon('#0f172a', 1, false, 'pin'), // slate-900
        live: createCustomIcon('#14b8a6', 1.2, true, 'truck') // teal-500 + pulse
    };

    const optimizedRoute = useMemo(() => {
        if (!optimized_polyline) return null;
        try {
            return JSON.parse(optimized_polyline);
        } catch (e) {
            console.error("Failed to parse optimized polyline", e);
            return null;
        }
    }, [optimized_polyline]);

    if (!center || isNaN(center[0])) return null;

    return (
        <div className="h-full w-full relative">
            {/* CSS Filter for Silver Tile Style */}
            <style>
                {`
                .silver-tiles {
                    filter: grayscale(100%) invert(5%) brightness(1.1) contrast(1.1);
                }
                .leaflet-container {
                    background: #f8fafc !important;
                }
                /* Smooth Truck Movement */
                .leaflet-marker-icon {
                    transition: transform 1.2s linear !important;
                }
                `}
            </style>

            <MapContainer
                center={center}
                zoom={12}
                scrollWheelZoom={true}
                className="h-full w-full z-0"
                zoomControl={false}
            >
                {livePos && <AutoCenter position={livePos} />}
                <TileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    className="silver-tiles"
                />

                {/* Origin Marker */}
                <Marker position={originPos} icon={icons.origin}>
                    <Popup className="custom-popup">
                        <div className="p-1 font-black text-[9px] text-slate-400 uppercase tracking-widest mb-1 border-b border-slate-100">Origin Hub</div>
                        <div className="p-1 font-bold text-slate-800 text-sm">{origin || 'Strategic Port Alpha'}</div>
                    </Popup>
                </Marker>

                {/* Destination Marker */}
                <Marker position={destPos} icon={icons.destination}>
                    < Popup className="custom-popup">
                        <div className="p-1 font-black text-[9px] text-slate-400 uppercase tracking-widest mb-1 border-b border-slate-100">Destination Hub</div>
                        <div className="p-1 font-bold text-slate-800 text-sm">{destination || 'Strategic Port Omega'}</div>
                    </Popup>
                </Marker>

                {/* Live Position Marker */}
                {livePos && (
                    <Marker position={livePos} icon={icons.live}>
                        <Popup className="custom-popup">
                            <div className="p-1 font-black text-[9px] text-teal-500 uppercase tracking-widest mb-1 border-b border-teal-50">Live Asset Position</div>
                            <div className="p-1 font-bold text-slate-800 text-sm">{currentLocation}</div>
                            <div className="p-1 text-[9px] font-bold text-slate-400 mt-1 uppercase italic tracking-tighter">{status}</div>
                        </Popup>
                    </Marker>
                )}

                {/* Planned Route (Dashed) */}
                <Polyline
                    positions={[originPos, destPos]}
                    pathOptions={{ color: '#94a3b8', weight: 1, dashArray: '5, 10', opacity: 0.3 }}
                />

                {/* Optimized Route (Solid Indigo) */}
                {optimizedRoute && (
                    <Polyline
                        positions={optimizedRoute}
                        pathOptions={{ color: '#6366f1', weight: 2, dashArray: '5, 5', opacity: 0.6 }}
                    />
                )}

                {/* Progress Route (Solid Teal) */}
                {livePos && (
                    <Polyline
                        positions={[originPos, livePos]}
                        pathOptions={{ color: '#14b8a6', weight: 4, opacity: 0.7 }}
                    />
                )}
            </MapContainer>

            {/* Live Tracker Indicator Overlay */}
            <div className="absolute top-6 right-6 z-[1000] bg-white/90 backdrop-blur-md px-4 py-2 rounded-full border border-slate-100 shadow-xl flex items-center gap-2">
                <span className="flex h-2 w-2 relative">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-teal-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-teal-500"></span>
                </span>
                <span className="text-[10px] font-black text-slate-700 uppercase tracking-widest">
                    Live Telemetry <span className="text-teal-600 animate-pulse">Active</span>
                </span>
            </div>

            {/* Scale/Info Badge */}
            <div className="absolute bottom-6 left-6 z-[1000] bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-lg border border-white/10 shadow-2xl">
                <span className="text-[9px] font-black text-white/60 uppercase tracking-[0.2em]">OpenStreetMap Unified Engine v4.0</span>
            </div>
        </div>
    );
};

export default ShipmentMap;

