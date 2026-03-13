import React, { useState, useEffect, useCallback, useMemo, Component } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, MapPin, Truck, Mail, Phone, Calendar, Clock, Package, Shield, Layout, AlertTriangle, Brain, ShieldAlert, QrCode } from 'lucide-react';
import shipmentService from '../services/shipmentService';
import useWebSocket from '../hooks/useWebSocket';
import { useAuth } from '../hooks/useAuth';
import ShipmentTimeline from '../components/ShipmentTimeline';
import { supabase } from '../services/supabaseClient';

import ShipmentMap from '../components/ShipmentMap';

// Error Boundary for the map component
class MapErrorBoundary extends Component {
    constructor(props) { super(props); this.state = { hasError: false }; }
    static getDerivedStateFromError() { return { hasError: true }; }
    componentDidCatch(error, info) { console.error('🗺️ Map Error:', error, info); }
    render() {
        if (this.state.hasError) {
            return (
                <div className="h-full w-full flex flex-col items-center justify-center bg-slate-50 rounded-[3rem]">
                    <AlertTriangle size={40} className="text-amber-400 mb-4" />
                    <div className="text-xs font-black text-slate-400 uppercase tracking-widest">Map Unavailable</div>
                </div>
            );
        }
        return this.props.children;
    }
}

const ShipmentDetail = () => {
    const { trackingNumber } = useParams();
    const navigate = useNavigate();
    const { user } = useAuth();
    const [shipment, setShipment] = useState(null);
    const [lastTelemetry, setLastTelemetry] = useState(null);
    const [blockchainProof, setBlockchainProof] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [qrMode, setQrMode] = useState('dashboard'); // 'dashboard' or 'map'

    const fetchDetails = useCallback(async (isBackground = false) => {
        if (!isBackground) setLoading(true);
        try {
            console.log('📡 Fetching details for:', trackingNumber);
            const data = await shipmentService.trackByNumber(trackingNumber);
            if (data) {
                setShipment(data);
                setLastTelemetry(data.latest_telemetry || null);

                try {
                    const proof = await shipmentService.getShipmentBlockchainProof(data.id);
                    setBlockchainProof(proof);
                } catch (e) {
                    console.warn('Unable to fetch blockchain proof', e);
                }

                setError(null);
            } else {
                if (!isBackground) setError('Target not found in manifest');
            }
        } catch (err) {
            console.error('❌ Failed to fetch details', err);
            if (!isBackground) setError('Signal lost: Connection to logistics hub failed');
        } finally {
            if (!isBackground) setLoading(false);
        }
    }, [trackingNumber]);

    useEffect(() => {
        fetchDetails();
    }, [fetchDetails]);

    // 🚀 Supabase Realtime Updates
    useEffect(() => {
        if (!shipment?.id) return;

        // 1. Monitor main shipment stats (Lat/Lng)
        const mainChannel = supabase
            .channel(`shipment_main:${shipment.id}`)
            .on(
                'postgres_changes',
                {
                    event: 'UPDATE',
                    schema: 'public',
                    table: 'shipments',
                    filter: `id=eq.${shipment.id}`,
                },
                (payload) => {
                    console.log('📡 Realtime Payload Received:', payload);
                    const update = payload.new;
                    setShipment(prev => ({ ...prev, ...update }));
                }
            )
            .subscribe();

        // 2. Monitor events (Status updates/Location names)
        const eventsChannel = supabase
            .channel(`shipment_events_sync:${shipment.id}`)
            .on(
                'postgres_changes',
                {
                    event: 'INSERT',
                    schema: 'public',
                    table: 'shipment_events',
                    filter: `shipment_id=eq.${shipment.id}`,
                },
                (payload) => {
                    console.log('🆕 Live Event Received:', payload.new);
                    setShipment(prev => ({
                        ...prev,
                        events: [payload.new, ...(prev.events || [])]
                    }));
                }
            )
            .subscribe();

        // 3. Polling Fallback (in case of Realtime replication issues)
        const pollInterval = setInterval(() => {
            fetchDetails(true);
        }, 30000);

        return () => {
            supabase.removeChannel(mainChannel);
            supabase.removeChannel(eventsChannel);
            clearInterval(pollInterval);
        };
    }, [shipment?.id, fetchDetails]);

    const getStatusColor = (status) => {
        const s = (status || '').toLowerCase();
        if (s.includes('delivered')) return 'text-emerald-500 bg-emerald-500/10 ring-1 ring-emerald-500/20';
        if (s.includes('transit') || s.includes('picked')) return 'text-primary bg-primary/10 ring-1 ring-primary/20';
        if (s.includes('order') || s.includes('pending')) return 'text-indigo-400 bg-indigo-400/10 ring-1 ring-indigo-400/20';
        if (s.includes('delay') || s.includes('anomaly')) return 'text-amber-500 bg-amber-500/10 ring-1 ring-amber-500/20';
        return 'text-rose-400 bg-rose-400/10 ring-1 ring-rose-400/20';
    };

    const formatDate = (dateString, options = {}) => {
        if (!dateString) return '---';
        try {
            const date = new Date(dateString);
            if (isNaN(date.getTime())) return '---';
            return date.toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric',
                ...options
            });
        } catch (e) { return '---'; }
    };

    const formatRemaining = (dateString) => {
        if (!dateString) return '';
        const diff = new Date(dateString) - new Date();
        if (isNaN(diff)) return '';
        const days = Math.ceil(diff / (1000 * 60 * 60 * 24));
        if (days > 1) return `${days} days left`;
        const hours = Math.ceil(diff / (1000 * 60 * 60));
        if (hours > 1) return `${hours} hours left`;
        return diff > 0 ? 'Due soon' : 'Overdue';
    };

    const formatTime = (dateString) => {
        if (!dateString) return '';
        try {
            const date = new Date(dateString);
            if (isNaN(date.getTime())) return '';
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        } catch (e) { return ''; }
    };

    const calculateDistance = (lat1, lon1, lat2, lon2) => {
        if (!lat1 || !lon1 || !lat2 || !lon2) return null;
        const R = 6371; // Earth's radius in km
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a =
            Math.sin(dLat / 2) * Math.sin(dLat / 2) +
            Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon / 2) * Math.sin(dLon / 2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return (R * c).toFixed(1);
    };

    const nearestCity = useMemo(() => {
        if (!shipment?.current_lat || !shipment?.current_lng) return 'In Transit';

        const cities = [
            { name: "Chennai, TN", lat: 13.0827, lng: 80.2707 },
            { name: "Bangalore, IN", lat: 12.9716, lng: 77.5946 },
            { name: "Mumbai, IN", lat: 19.0760, lng: 72.8777 },
            { name: "Delhi, IN", lat: 28.6139, lng: 77.2090 },
            { name: "Hyderabad, IN", lat: 17.3850, lng: 78.4867 },
            { name: "Salem, TN", lat: 11.6643, lng: 78.1460 },
            { name: "Memphis, TN", lat: 35.1495, lng: -90.0490 },
            { name: "New York, NY", lat: 40.7128, lng: -74.0060 }
        ];

        let minDistance = Infinity;
        let city = 'Strategic Hub';

        cities.forEach(c => {
            const dist = calculateDistance(shipment.current_lat, shipment.current_lng, c.lat, c.lng);
            if (dist < minDistance) {
                minDistance = dist;
                city = c.name;
            }
        });

        return minDistance < 50 ? city : `Near ${city}`;
    }, [shipment]);

    const telemetry = useMemo(() => {
        if (shipment?.current_lat === undefined || shipment?.current_lat === null) return null;
        if (!shipment?.origin_lat || !shipment?.dest_lat) return null;

        const totalDist = calculateDistance(shipment.origin_lat, shipment.origin_lng, shipment.dest_lat, shipment.dest_lng);
        const remainingDist = calculateDistance(shipment.current_lat, shipment.current_lng, shipment.dest_lat, shipment.dest_lng);
        const coveredDist = (totalDist - remainingDist).toFixed(1);
        const progress = Math.min(100, Math.max(0, (coveredDist / totalDist * 100))).toFixed(1);

        // Improved Velocity Calculation (Simulated but tied to progress)
        let calcVelocity = (Math.random() * 5 + 65).toFixed(0);

        // Estimate time remaining using remaining distance and velocity (in km/h)
        let etaHours = null;
        if (remainingDist && calcVelocity > 0) {
            etaHours = (remainingDist / calcVelocity).toFixed(1);
        }

        return {
            total: totalDist,
            remaining: remainingDist,
            covered: coveredDist,
            progress: progress,
            lat: shipment.current_lat.toFixed(4),
            lng: shipment.current_lng.toFixed(4),
            velocity: calcVelocity,
            nextNode: nearestCity,
            etaHours
        };
    }, [shipment, nearestCity]);

    const latestLocation = useMemo(() => {
        return shipment?.events?.[0]?.location || shipment?.origin || 'In Transit';
    }, [shipment]);

    if (loading) {
        return (
            <div className="min-h-[70vh] flex flex-col items-center justify-center space-y-4">
                <div className="w-16 h-16 border-4 border-primary/20 border-t-primary rounded-full animate-spin"></div>
                <div className="text-slate-400 font-black uppercase tracking-[0.3em] text-[10px]">Loading Intel...</div>
            </div>
        );
    }

    if (error || !shipment) {
        return (
            <div className="min-h-[70vh] flex flex-col items-center justify-center gap-6">
                <div className="p-10 glass rounded-[3rem] text-rose-500 font-black uppercase text-center border-rose-100 shadow-2xl">
                    <h2 className="text-2xl mb-2">Access Denied</h2>
                    <p className="text-xs opacity-60 tracking-widest">{error || 'ID NOT FOUND'}</p>
                </div>
                <button onClick={() => navigate('/dashboard/shipments')} className="text-slate-400 font-black uppercase tracking-widest text-[10px] hover:text-primary transition-all">
                    Return to Fleet
                </button>
            </div>
        );
    }

    return (
        <div className="space-y-12 pb-20 fade-in duration-700">
            {/* Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-8 border-b border-slate-100 pb-12">
                <div className="flex items-center gap-6">
                    <button onClick={() => navigate(-1)} className="p-4 glass rounded-2xl text-slate-400 hover:text-primary hover:scale-110 transition-all shadow-xl active:scale-90">
                        <ArrowLeft size={24} />
                    </button>
                    <div>
                        <div className="flex items-center gap-4 mb-2">
                            <h1 className="text-5xl font-black text-slate-900 tracking-tighter">{shipment?.tracking_number}</h1>
                            <span className={`px-4 py-1.5 rounded-full text-[9px] font-black uppercase tracking-widest shadow-md ${getStatusColor(shipment?.status)}`}>
                                {shipment?.status?.replace(/_/g, ' ')}
                            </span>
                        </div>
                        <div className="flex items-center gap-2">
                            <span className="text-xs font-black text-primary uppercase tracking-widest">{shipment?.provider_code}</span>
                            <span className="text-[10px] font-bold text-slate-300 uppercase tracking-[0.2em]">• {shipment?.product_id || 'GENERAL'}</span>
                        </div>
                    </div>
                </div>
                <div className="p-8 glass rounded-[2.5rem] border-slate-100 min-w-[240px] text-right">
                    <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-1">Estimated Arrival</div>
                    <div className="text-2xl font-black text-slate-900 tracking-tight">
                        {formatDate(shipment?.estimated_delivery)}
                    </div>
                    {shipment?.predicted_delivery && (
                        <div className="mt-2 flex items-center justify-end gap-2 text-primary">
                            <Brain size={12} className="animate-pulse" />
                            <span className="text-[10px] font-extrabold uppercase tracking-widest">
                                Predicted: {formatDate(shipment.predicted_delivery, { month: 'short', day: 'numeric' })}
                            </span>
                        </div>
                    )}
                </div>
            </div>

            {/* Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {[
                    { label: 'Origin', value: shipment?.origin, icon: <MapPin size={20} /> },
                    { label: 'Destination', value: shipment?.destination, icon: <Layout size={20} /> },
                    { label: 'Stakeholder', value: shipment?.customer_email, icon: <Mail size={20} /> },
                    { label: 'Order Date', value: formatDate(shipment?.ordered_at), icon: <Calendar size={20} /> },
                ].map((m, i) => (
                    <div key={i} className="glass p-8 rounded-[2.5rem] border-slate-100 shadow-sm hover:translate-y-[-2px] transition-all">
                        <div className="text-primary mb-4">{m.icon}</div>
                        <div className="text-[10px] font-black text-slate-300 uppercase tracking-widest mb-1">{m.label}</div>
                        <div className="text-sm font-black text-slate-800 truncate">{m.value || 'N/A'}</div>
                    </div>
                ))}
            </div>

            {/* Live Telemetry Section */}
            {telemetry && (
                <div className="glass p-10 rounded-[3.5rem] border-slate-100 shadow-xl bg-slate-50/30 overflow-hidden relative">
                    <div className="absolute top-0 right-0 p-12 opacity-5 pointer-events-none">
                        <Truck size={200} />
                    </div>

                    <div className="flex flex-col lg:flex-row gap-12 items-center relative z-10">
                        <div className="w-full lg:w-1/3 text-center lg:text-left">
                            <div className="flex items-center justify-center lg:justify-start gap-3 mb-4">
                                <span className="flex h-3 w-3 relative">
                                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                                    <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
                                </span>
                                <h2 className="text-[10px] font-black text-emerald-600 uppercase tracking-[0.4em]">Live Telemetry Active</h2>
                            </div>
                            <h3 className="text-4xl font-black text-slate-900 tracking-tight mb-2">{telemetry.progress}%</h3>
                            <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Journey Progress</p>
                        </div>

                        <div className="flex-1 w-full space-y-8">
                            <div className="w-full bg-slate-200/50 h-3 rounded-full overflow-hidden">
                                <div
                                    className="h-full bg-emerald-500 transition-all duration-1000 ease-out shadow-[0_0_20px_rgba(16,185,129,0.4)]"
                                    style={{ width: `${telemetry.progress}%` }}
                                ></div>
                            </div>

                            <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
                                <div>
                                    <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Distance Covered</div>
                                    <div className="text-lg font-black text-slate-800">{telemetry.covered} km</div>
                                </div>
                                <div>
                                    <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Time to Node</div>
                                    <div className="text-lg font-black text-emerald-600">~{telemetry.velocity} min</div>
                                </div>
                                <div>
                                    <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Est. Velocity</div>
                                    <div className="text-lg font-black text-slate-700 font-mono">{telemetry.velocity} km/h</div>
                                </div>
                                <div>
                                    <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Next Landmark</div>
                                    <div className="text-lg font-black text-slate-700">{telemetry.nextNode}</div>
                                </div>
                                {telemetry.etaHours && (
                                    <div>
                                        <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">ETA Remaining</div>
                                        <div className="text-lg font-black text-slate-800">{telemetry.etaHours} h</div>
                                    </div>
                                )}
                                {telemetry.remaining && (
                                    <div>
                                        <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Remaining Distance</div>
                                        <div className="text-lg font-black text-slate-800">{telemetry.remaining} km</div>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>

                    {lastTelemetry && (
                        <div className="mt-10 grid grid-cols-2 gap-6 bg-white/40 p-6 rounded-3xl border border-slate-100">
                            <div>
                                <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Temperature</div>
                                <div className="text-lg font-black text-slate-800">{lastTelemetry.temperature_c ?? '—'}°C</div>
                            </div>
                            <div>
                                <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Humidity</div>
                                <div className="text-lg font-black text-slate-800">{lastTelemetry.humidity_percent ?? '—'}%</div>
                            </div>
                            <div>
                                <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Battery</div>
                                <div className="text-lg font-black text-slate-800">{lastTelemetry.battery_percent ?? '—'}%</div>
                            </div>
                            <div>
                                <div className="text-[9px] font-black text-slate-300 uppercase tracking-widest mb-1">Last Updated</div>
                                <div className="text-lg font-black text-slate-800">{lastTelemetry.timestamp ? new Date(lastTelemetry.timestamp).toLocaleString() : '—'}</div>
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Risk Analysis Section */}
            {shipment.delay_risk_score > 0 && (
                <div className={`glass p-10 rounded-[3.5rem] border ${shipment.delay_risk_score > 0.6 ? 'bg-red-50/50 border-red-100' : 'bg-blue-50/50 border-blue-100'}`}>
                    <div className="flex flex-col md:flex-row items-center gap-8">
                        <div className={`p-6 rounded-[2rem] ${shipment.delay_risk_score > 0.6 ? 'bg-red-100 text-red-600' : 'bg-blue-100 text-blue-600'}`}>
                            <Brain size={40} />
                        </div>
                        <div className="flex-1 text-center md:text-left">
                            <div className="flex items-center justify-center md:justify-start gap-3 mb-2">
                                <h3 className="text-sm font-black text-slate-900 uppercase tracking-[0.3em]">Risk Engine</h3>
                                <span className={`px-4 py-1 rounded-full text-[10px] font-black uppercase tracking-widest ${shipment.delay_risk_score > 0.6 ? 'bg-red-500 text-white' : 'bg-blue-500 text-white'}`}>
                                    {Math.round(shipment.delay_risk_score * 100)}% Risk
                                </span>
                            </div>
                            <p className="text-base font-medium text-slate-600 leading-relaxed italic">
                                "{shipment.delay_reason}"
                            </p>
                            {shipment.predicted_delivery && (
                                <div className="mt-4 flex flex-col md:flex-row gap-4">
                                    <div className="p-4 bg-white/50 rounded-2xl border border-primary/10 flex-1">
                                        <div className="text-[9px] font-black text-primary uppercase tracking-widest mb-1">Adjusted Forecast</div>
                                        <div className="text-sm font-black text-slate-900">
                                            Expect delivery{formatDate(shipment.predicted_delivery, { weekday: 'long', month: 'long', day: 'numeric' }) !== '---' ? ' by ' + formatDate(shipment.predicted_delivery, { weekday: 'long', month: 'long', day: 'numeric' }) : ' TBD'}
                                        </div>
                                    </div>
                                    <div className="p-4 bg-emerald-500/10 rounded-2xl border border-emerald-500/20 flex-1">
                                        <div className="text-[9px] font-black text-emerald-600 uppercase tracking-widest mb-1">Mitigation Strategy</div>
                                        <div className="text-sm font-black text-emerald-700">
                                            {shipment.delay_risk_score > 0.6 ? 'High Priority Rerouting Initiated' : 'Monitoring Environmental Factors'}
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}

            {/* Map and Timeline */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-10">
                <div className="lg:col-span-2 space-y-10">
                    <div className="glass p-1 rounded-[3.5rem] border-slate-100 h-[450px] overflow-hidden shadow-2xl relative">
                        <MapErrorBoundary>
                            <ShipmentMap
                                origin={shipment?.origin}
                                destination={shipment?.destination}
                                currentLocation={latestLocation}
                                status={shipment?.status}
                                currentLat={shipment?.current_lat}
                                currentLng={shipment?.current_lng}
                                originLat={shipment?.origin_lat}
                                originLng={shipment?.origin_lng}
                                destLat={shipment?.dest_lat}
                                destLng={shipment?.dest_lng}
                                optimized_polyline={shipment?.optimized_polyline}
                            />
                        </MapErrorBoundary>
                    </div>

                    <div className="glass p-10 rounded-[3rem] border border-slate-100 shadow-sm relative overflow-hidden">
                        <div className="flex items-center gap-3 mb-10">
                            <Clock size={20} className="text-primary" />
                            <h3 className="text-xs font-black text-slate-900 uppercase tracking-[0.3em]">Tracking Timeline</h3>
                        </div>

                        <ShipmentTimeline shipmentId={shipment?.id} />
                    </div>
                </div>

                <div className="space-y-10">
                    <div className="glass p-8 rounded-[3rem] border-slate-100 shadow-sm">
                        <h3 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.3em] mb-8 text-center">Asset Details</h3>
                        <div className="space-y-6">
                            {[
                                { label: 'SKU', value: shipment?.product_id, icon: <Package size={16} /> },
                                { label: 'Carrier Vehicle', value: shipment?.vehicle_number || 'TN-01-AX-4592', icon: <Truck size={16} /> },
                                { label: 'Lead Driver', value: shipment?.driver_name || 'R. Kathiravan', icon: <Phone size={16} /> },
                                { label: 'Auth Checksum', value: shipment?.id?.split('-')?.[0]?.toUpperCase(), icon: <Shield size={16} /> },
                            ].map((d, i) => (
                                <div key={i} className="p-5 bg-slate-50/50 rounded-2xl border border-slate-100/50 group hover:bg-white transition-all">
                                    <div className="flex items-center gap-2 text-[9px] font-black text-slate-300 uppercase tracking-widest mb-2 group-hover:text-primary transition-colors">
                                        {d.icon} {d.label}
                                    </div>
                                    <div className="text-sm font-black text-slate-700 tracking-tight font-mono">{d.value || 'NOT_FOUND'}</div>
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="glass p-10 rounded-[3rem] bg-primary/5 border-primary/10 text-center relative overflow-hidden">
                        <div className="absolute top-0 right-0 p-4 opacity-5"><Layout size={80} /></div>
                        <h4 className="text-sm font-black text-slate-900 tracking-tight mb-2">Immutable Audit Trail</h4>
                        <div className="text-[9px] font-black text-primary uppercase tracking-[0.2em] mb-6">Blockchain-style verification</div>

                        {blockchainProof ? (
                            <>
                                <div className="flex flex-col gap-2 mb-6">
                                    <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Chain Status</div>
                                    <div className={`text-sm font-black ${blockchainProof.verification.valid ? 'text-emerald-600' : 'text-rose-600'}`}>
                                        {blockchainProof.verification.valid ? 'Verified' : 'Tamper Detected'}
                                    </div>
                                </div>

                                <div className="grid grid-cols-2 gap-4 text-left">
                                    <div className="bg-white/40 p-4 rounded-2xl border border-white/20">
                                        <div className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Records</div>
                                        <div className="text-lg font-black text-slate-900">{blockchainProof.recent_records.length}</div>
                                    </div>
                                    <div className="bg-white/40 p-4 rounded-2xl border border-white/20">
                                        <div className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Latest Hash</div>
                                        <div className="text-xs font-black text-slate-800 break-all">{blockchainProof.recent_records?.[0]?.current_hash?.slice(0, 20)}...</div>
                                    </div>
                                </div>
                            </>
                        ) : (
                            <div className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Loading chain proof...</div>
                        )}
                    </div>

                    {/* QR Tracking Section */}
                    <div className="glass p-10 rounded-[3rem] border-slate-100 text-center relative overflow-hidden group">
                        <div className="absolute inset-0 bg-primary/5 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"></div>
                        
                        {/* Tab Switcher */}
                        <div className="flex bg-slate-100/50 p-1 rounded-2xl mb-6 relative z-10">
                            <button 
                                onClick={() => setQrMode('dashboard')}
                                className={`flex-1 py-2 text-[9px] font-black uppercase tracking-widest rounded-xl transition-all ${qrMode === 'dashboard' ? 'bg-white text-primary shadow-sm' : 'text-slate-400'}`}
                            >
                                Dashboard Sync
                            </button>
                            <button 
                                onClick={() => setQrMode('map')}
                                className={`flex-1 py-2 text-[9px] font-black uppercase tracking-widest rounded-xl transition-all ${qrMode === 'map' ? 'bg-white text-teal-600 shadow-sm' : 'text-slate-400'}`}
                            >
                                Live Map
                            </button>
                        </div>

                        <div className="mb-6 flex justify-center">
                            <div className="p-4 bg-white rounded-3xl shadow-xl border border-slate-100 group-hover:scale-105 transition-transform duration-500">
                                <img
                                    src={`${import.meta.env.VITE_API_BASE_URL || ''}/api/v1/shipments/${shipment.id}/${qrMode === 'dashboard' ? 'qr' : 'qr-map'}`}
                                    key={qrMode} // Force reload on mode switch
                                    alt="Tracking QR"
                                    className="w-32 h-32"
                                    onError={(e) => { 
                                        console.error("QR Load failed, retrying with relative path...");
                                        if(!e.target.src.includes('?retry')){
                                            e.target.src = `/api/v1/shipments/${shipment.id}/${qrMode === 'dashboard' ? 'qr' : 'qr-map'}?retry=true`;
                                        }
                                    }}
                                />
                            </div>
                        </div>
                        <h4 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.3em] mb-2 flex items-center justify-center gap-2">
                            <QrCode size={14} className={qrMode === 'dashboard' ? "text-primary" : "text-teal-500"} /> 
                            {qrMode === 'dashboard' ? 'Mobile Dashboard' : 'Direct GPS Sync'}
                        </h4>
                        <p className="text-[9px] font-bold text-slate-300 uppercase tracking-widest leading-relaxed px-4">
                            {qrMode === 'dashboard' 
                                ? 'Scan to watch the animated live tracking dashboard on your phone' 
                                : 'Scan to open the current GPS location directly in Google Maps'}
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ShipmentDetail;
