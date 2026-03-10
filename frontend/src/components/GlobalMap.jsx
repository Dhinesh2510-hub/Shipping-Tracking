import React, { useMemo, useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet';
import L from 'leaflet';
import { useNavigate } from 'react-router-dom';
import 'leaflet/dist/leaflet.css';
import shipmentService from '../services/shipmentService';
import useWebSocket from '../hooks/useWebSocket';
import { useAuth } from '../hooks/useAuth';

// Fallback coordinates for global overview
const cityCoords = {
    "Chennai, TN": [13.0827, 80.2707],
    "Mumbai, IN": [19.0760, 72.8777],
    "Delhi, IN": [28.6139, 77.2090],
    "Bangalore, IN": [12.9716, 77.5946],
    "New York, NY": [40.7128, -74.0060],
    "Memphis, TN": [35.1495, -90.0490]
};

const createCustomIcon = (color, isPulse = false, type = 'marker') => {
    const pulseHtml = isPulse ? `
        <div class="absolute inset-0 flex items-center justify-center">
            <div class="w-6 h-6 bg-teal-400/40 rounded-full animate-ping"></div>
        </div>
    ` : '';

    const iconPath = type === 'destination' 
        ? `<path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z" fill="${color}" stroke="white" stroke-width="1.5"/>
           <circle cx="12" cy="9" r="2" fill="white"/>`
        : `<path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z" fill="${color}" stroke="white" stroke-width="1.5"/>
           <circle cx="12" cy="9" r="2" fill="white"/>`;

    return L.divIcon({
        className: 'custom-div-icon',
        html: `
            <div class="relative flex items-center justify-center">
                ${pulseHtml}
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    ${iconPath}
                </svg>
            </div>
        `,
        iconSize: [24, 24],
        iconAnchor: [12, 24],
        popupAnchor: [0, -24]
    });
};

const GlobalMap = () => {
    const { user } = useAuth();
    const navigate = useNavigate();
    const [shipments, setShipments] = useState([]);
    const [loading, setLoading] = useState(true);

    // Helper functions for formatting
    const formatDeliveryTime = (estimatedDelivery) => {
        if (!estimatedDelivery) return 'N/A';
        try {
            const date = new Date(estimatedDelivery);
            const now = new Date();
            const diffHours = Math.ceil((date - now) / (1000 * 60 * 60));
            
            if (diffHours < 0) return 'Overdue';
            if (diffHours === 0) return 'Today';
            if (diffHours <= 24) return `${diffHours}h left`;
            const diffDays = Math.ceil(diffHours / 24);
            return `${diffDays}d left`;
        } catch (e) {
            return 'N/A';
        }
    };

    const getDeliveryStatus = (estimatedDelivery, status) => {
        if (status === 'delivered') return { label: 'Delivered', color: '#10b981' };
        
        const date = new Date(estimatedDelivery);
        const now = new Date();
        const diffHours = (date - now) / (1000 * 60 * 60);
        
        if (diffHours < -24) return { label: 'Critical Delay', color: '#ef4444' };
        if (diffHours < 0) return { label: 'Delayed', color: '#f97316' };
        return { label: 'On Time', color: '#3b82f6' };
    };

    const fetchShipments = async () => {
        try {
            const data = await shipmentService.getShipments();
            setShipments(Array.isArray(data) ? data : []);
        } catch (err) {
            console.error('Failed to fetch fleet data', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchShipments();
    }, []);

    // WebSocket updates for the global map
    useWebSocket(user?.id, (update) => {
        if (update && update.type === 'shipment_update') {
            setShipments(prev => prev.map(s => {
                if (s.tracking_number === update.tracking_number || s.id === update.shipment_id) {
                    return {
                        ...s,
                        current_lat: update.current_location?.lat || s.current_lat,
                        current_lng: update.current_location?.lng || s.current_lng,
                        status: update.status || s.status
                    };
                }
                return s;
            }));
        }
    });

    const shipmentRoutes = useMemo(() => {
        return shipments
            .filter(s => s.status === 'in_transit' || s.status === 'out_for_delivery' || s.status === 'picked_up')
            .map(s => {
                const origin = [s.origin_lat || parseFloat(s.origin?.split(',')[0]) || 13.0827, s.origin_lng || parseFloat(s.origin?.split(',')[1]) || 80.2707];
                const destination = [s.destination_lat || parseFloat(s.destination?.split(',')[0]) || 11.0168, s.destination_lng || parseFloat(s.destination?.split(',')[1]) || 76.9558];
                const current = s.current_lat && s.current_lng ? [s.current_lat, s.current_lng] : origin;
                
                return {
                    ...s,
                    origin: origin,
                    destination: destination,
                    current: current,
                    deliveryStatus: getDeliveryStatus(s.estimated_delivery, s.status),
                    deliveryTimeLeft: formatDeliveryTime(s.estimated_delivery)
                };
            });
    }, [shipments]);

    const activeMarkers = useMemo(() => {
        return shipmentRoutes;
    }, [shipmentRoutes]);

    if (loading) return null;

    return (
        <div className="h-full w-full relative">
            <style>
                {`
                .silver-tiles {
                    filter: grayscale(100%) invert(5%) brightness(1.1) contrast(1.1);
                }
                `}
            </style>
            <MapContainer
                center={[20, 40]} // Center globally
                zoom={3}
                scrollWheelZoom={true}
                className="h-full w-full z-0"
            >
                <TileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    className="silver-tiles"
                />

                {/* Render all routes and markers */}
                {shipmentRoutes.map((s, i) => (
                    <React.Fragment key={s.id || i}>
                        {/* Planned route (dashed line) */}
                        <Polyline
                            positions={[s.origin, s.destination]}
                            pathOptions={{ color: '#cbd5e1', weight: 1, dashArray: '5, 10', opacity: 0.3 }}
                        />

                        {/* Traveled route (solid colored line) */}
                        {s.current[0] !== s.origin[0] || s.current[1] !== s.origin[1] && (
                            <Polyline
                                positions={[s.origin, s.current]}
                                pathOptions={{ color: s.deliveryStatus.color, weight: 3, opacity: 0.8 }}
                            />
                        )}

                        {/* Origin marker */}
                        <Marker
                            position={s.origin}
                            icon={createCustomIcon('#94a3b8', false, 'origin')}
                        >
                            <Popup className="custom-popup">
                                <div className="p-2 text-xs">
                                    <div className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1 border-b border-slate-100 pb-1">Origin</div>
                                    <div className="font-bold text-slate-800">{s.origin_text || s.origin || 'Start Point'}</div>
                                </div>
                            </Popup>
                        </Marker>

                        {/* Destination marker */}
                        <Marker
                            position={s.destination}
                            icon={createCustomIcon('#0f172a', false, 'destination')}
                        >
                            <Popup className="custom-popup">
                                <div className="p-2 text-xs">
                                    <div className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1 border-b border-slate-100 pb-1">Destination</div>
                                    <div className="font-bold text-slate-800">{s.destination_text || s.destination || 'End Point'}</div>
                                </div>
                            </Popup>
                        </Marker>

                        {/* Current position marker */}
                        <Marker
                            position={s.current}
                            icon={createCustomIcon('#14b8a6', true)}
                            eventHandlers={{
                                click: () => navigate(`/dashboard/shipments/${s.tracking_number}`)
                            }}
                        >
                            <Popup className="custom-popup">
                                <div className="p-2 text-xs">
                                    <div className="text-[10px] font-black text-primary uppercase tracking-widest mb-1">{s.tracking_number}</div>
                                    <div className="text-xs font-bold text-slate-800 mb-2">{s.origin} → {s.destination}</div>
                                    <div className="border-t border-slate-100 pt-2 mt-1">
                                        <div className="flex items-center justify-between gap-2 mb-1">
                                            <span className="text-[9px] text-slate-400 uppercase font-bold">Status:</span>
                                            <span className="text-[9px] font-bold text-slate-800">{s.status?.replace(/_/g, ' ')}</span>
                                        </div>
                                        <div className="flex items-center justify-between gap-2 mb-1">
                                            <span className="text-[9px] text-slate-400 uppercase font-bold">Delivery:</span>
                                            <span className="text-[9px] font-bold" style={{ color: s.deliveryStatus.color }}>
                                                {s.deliveryTimeLeft}
                                            </span>
                                        </div>
                                        <div className="flex items-center justify-between gap-2">
                                            <span className="text-[9px] text-slate-400 uppercase font-bold">Est. Time:</span>
                                            <span className="text-[9px] font-bold text-slate-600">
                                                {s.estimated_delivery ? new Date(s.estimated_delivery).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : 'N/A'}
                                            </span>
                                        </div>
                                    </div>
                                </div>
                            </Popup>
                        </Marker>
                    </React.Fragment>
                ))}
            </MapContainer>

            {/* Global Fleet Indicator */}
            <div className="absolute top-6 right-6 z-[1000] bg-white/90 backdrop-blur-md px-4 py-3 rounded-full border border-slate-100 shadow-xl flex flex-col items-start gap-2">
                <div className="flex items-center gap-2">
                    <span className="flex h-2 w-2 relative">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-teal-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-teal-500"></span>
                    </span>
                    <span className="text-[10px] font-black text-slate-700 uppercase tracking-widest">
                        Network: <span className="text-teal-600">{activeMarkers.length} Active Assets</span>
                    </span>
                </div>
                <div className="flex gap-3 text-[8px] font-bold uppercase tracking-widest">
                    <div className="flex items-center gap-1">
                        <div className="w-2 h-2 rounded-full" style={{ backgroundColor: '#3b82f6' }}></div>
                        <span className="text-slate-600">On Time</span>
                    </div>
                    <div className="flex items-center gap-1">
                        <div className="w-2 h-2 rounded-full" style={{ backgroundColor: '#f97316' }}></div>
                        <span className="text-slate-600">Delayed</span>
                    </div>
                    <div className="flex items-center gap-1">
                        <div className="w-2 h-2 rounded-full" style={{ backgroundColor: '#10b981' }}></div>
                        <span className="text-slate-600">Delivered</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default GlobalMap;
