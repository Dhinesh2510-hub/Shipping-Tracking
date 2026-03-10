import React, { useState, useEffect } from 'react';
import { Package, TrendingUp, Clock, AlertTriangle, ArrowRight, Search, X, MapPin, Truck, Calendar, Mail, Phone, ChevronDown } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import shipmentService from '../services/shipmentService';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import GlobalMap from '../components/GlobalMap';

const STATUS_COLORS = {
    pending: 'bg-amber-100 text-amber-700',
    picked_up: 'bg-sky-100 text-sky-700',
    in_transit: 'bg-blue-100 text-blue-700',
    out_for_delivery: 'bg-violet-100 text-violet-700',
    delivered: 'bg-emerald-100 text-emerald-700',
    delayed: 'bg-red-100 text-red-700',
    exception: 'bg-rose-100 text-rose-700',
};

const STATUS_DOTS = {
    pending: 'bg-amber-400',
    picked_up: 'bg-sky-400',
    in_transit: 'bg-blue-400',
    out_for_delivery: 'bg-violet-400',
    delivered: 'bg-emerald-400',
    delayed: 'bg-red-400',
};

const Overview = () => {
    const navigate = useNavigate();
    const [stats, setStats] = useState({ total: 0, delivered: 0, inTransit: 0, delayed: 0 });
    const [trends, setTrends] = useState([]);
    const [recentShipments, setRecentShipments] = useState([]);
    const [loading, setLoading] = useState(true);

    // Tracking search state
    const [trackingQuery, setTrackingQuery] = useState('');
    const [trackingResult, setTrackingResult] = useState(null);
    const [trackingLoading, setTrackingLoading] = useState(false);
    const [trackingError, setTrackingError] = useState('');

    const fetchData = async () => {
        try {
            const [statsData, trendsData, shipmentsData] = await Promise.all([
                shipmentService.getOverviewStats() || { total: 0, delivered: 0, inTransit: 0, delayed: 0 },
                shipmentService.getShipmentTrends() || [],
                shipmentService.getShipments() || []
            ]);

            if (statsData) setStats(statsData);

            if (Array.isArray(trendsData)) {
                setTrends(trendsData.map(t => ({
                    name: t?.date ? new Date(t.date).toLocaleDateString('en-US', { weekday: 'short' }) : '---',
                    shipments: t?.count || 0
                })));
            }

            setRecentShipments(Array.isArray(shipmentsData) ? shipmentsData.slice(0, 5) : []);
        } catch (err) {
            console.error('Failed to sync dashboard', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 30000);
        return () => clearInterval(interval);
    }, []);

    const handleTrackSearch = async (e) => {
        e.preventDefault();
        const query = trackingQuery.trim();
        if (!query) return;
        setTrackingLoading(true);
        setTrackingError('');
        setTrackingResult(null);
        try {
            const result = await shipmentService.trackByNumber(query);
            setTrackingResult(result);
        } catch (err) {
            if (err.response?.status === 404) {
                setTrackingError('No shipment found with that tracking ID.');
            } else {
                setTrackingError('Failed to search. Please try again.');
            }
        } finally {
            setTrackingLoading(false);
        }
    };

    const clearTracking = () => {
        setTrackingQuery('');
        setTrackingResult(null);
        setTrackingError('');
    };

    const COLORS = ['#14b8a6', '#0ea5e9', '#f59e0b', '#ef4444'];
    const pieData = [
        { name: 'Delivered', value: stats?.delivered || 0 },
        { name: 'In Transit', value: stats?.inTransit || 0 },
        { name: 'Delayed', value: stats?.delayed || 0 },
    ];

    const formatStatus = (status) => status?.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()) || 'Unknown';

    const formatDate = (dateStr) => {
        if (!dateStr) return '—';
        const d = new Date(dateStr);
        return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
    };

    const formatTime = (dateStr) => {
        if (!dateStr) return '—';
        const d = new Date(dateStr);
        return d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    };

    const formatRelative = (dateStr) => {
        if (!dateStr) return '—';
        const d = new Date(dateStr);
        const now = new Date();
        const diffMs = now - d;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHrs = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHrs < 24) return `${diffHrs}h ago`;
        if (diffDays < 7) return `${diffDays}d ago`;
        return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    };

    if (loading) {
        return <div className="min-h-[80vh] flex items-center justify-center"><div className="animate-pulse font-black text-gray-800 text-6xl uppercase tracking-tighter">Initializing...</div></div>;
    }

    return (
        <div className="space-y-10 animate-in fade-in slide-in-from-bottom-8 duration-1000">
            {/* Header */}
            <div className="flex items-center justify-between pb-4 border-b border-slate-200">
                <div>
                    <h1 className="text-5xl font-black text-slate-900 mb-2 tracking-tighter">Logistics <span className="text-primary italic">Intelligence</span></h1>
                    <p className="text-slate-500 font-bold uppercase tracking-[0.2em] text-xs">Unified Stream Monitoring • Real-time</p>
                </div>
                <button
                    onClick={() => navigate('/dashboard/shipments?add=true')}
                    className="bg-primary hover:bg-secondary px-8 py-4 rounded-2xl font-black text-white transition-all shadow-2xl shadow-primary/30 hover:scale-[1.05] active:scale-[0.95] uppercase tracking-widest text-xs"
                >
                    Register Shipment
                </button>
            </div>

            {/* Global Fleet Map Overlay */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="glass p-1 rounded-[3.5rem] lg:col-span-2 h-[400px] overflow-hidden border border-slate-100 shadow-2xl relative">
                    <GlobalMap />
                </div>
                <div className="glass p-10 rounded-[3.5rem] border border-slate-100 flex flex-col justify-center bg-primary/5">
                    <h2 className="text-[10px] font-black text-primary uppercase tracking-[0.3em] mb-4">Active Vectors</h2>
                    <p className="text-3xl font-black text-slate-900 tracking-tighter mb-4">Real-Time Network Visualization</p>
                    <p className="text-slate-500 text-sm font-bold leading-relaxed mb-6 uppercase tracking-tight">
                        Displaying all active logistical nodes. Assets are tracked via low-latency telemetry packets for precise positioning across the global grid.
                    </p>
                    <div className="flex gap-2">
                        <div className="px-4 py-2 bg-white rounded-xl border border-slate-100 text-[10px] font-black text-slate-400">v4.0 UNIFIED</div>
                        <div className="px-4 py-2 bg-emerald-500 rounded-xl text-[10px] font-black text-white shadow-lg shadow-emerald-200">LIVE FEED</div>
                    </div>
                </div>
            </div>

            {/* Tracking Search Widget */}
            <div className="glass p-8 rounded-[2.5rem] border border-slate-100 relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-r from-primary/5 via-transparent to-secondary/5 pointer-events-none rounded-[2.5rem]"></div>
                <div className="relative">
                    <h2 className="text-xs font-black text-slate-400 uppercase tracking-[0.3em] mb-4">Track Your Shipment</h2>
                    <form onSubmit={handleTrackSearch} className="flex gap-4">
                        <div className="relative flex-1 group">
                            <Search className="absolute left-5 top-1/2 -translate-y-1/2 text-slate-400 group-focus-within:text-primary transition-colors" size={20} />
                            <input
                                type="text"
                                placeholder="Enter Tracking ID (e.g. TRK-NYC-7782, BD-BLR-4432)"
                                value={trackingQuery}
                                onChange={(e) => setTrackingQuery(e.target.value)}
                                className="w-full pl-14 pr-12 py-5 bg-white rounded-2xl focus:outline-none focus:ring-2 focus:ring-primary/50 text-slate-900 placeholder:text-slate-300 transition-all font-bold text-sm border border-slate-100"
                            />
                            {trackingQuery && (
                                <button type="button" onClick={clearTracking} className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-300 hover:text-slate-500 transition-colors">
                                    <X size={18} />
                                </button>
                            )}
                        </div>
                        <button
                            type="submit"
                            disabled={trackingLoading || !trackingQuery.trim()}
                            className="bg-primary hover:bg-secondary px-10 py-5 rounded-2xl font-black text-white transition-all shadow-xl shadow-primary/20 hover:scale-[1.02] active:scale-[0.98] uppercase tracking-widest text-xs disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            {trackingLoading ? 'Searching...' : 'Track'}
                        </button>
                    </form>

                    {/* Error */}
                    {trackingError && (
                        <div className="mt-4 p-4 bg-red-50 rounded-2xl border border-red-100 text-red-600 text-sm font-bold">
                            {trackingError}
                        </div>
                    )}

                    {/* Tracking Result */}
                    {trackingResult && (
                        <div className="mt-6 bg-white rounded-3xl border border-slate-100 overflow-hidden shadow-lg animate-in fade-in slide-in-from-bottom-4 duration-500">
                            {/* Result Header */}
                            <div className="p-8 border-b border-slate-100 bg-gradient-to-r from-slate-50 to-white">
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center gap-4">
                                        <div className="p-4 bg-primary/10 rounded-2xl text-primary">
                                            <Truck size={28} />
                                        </div>
                                        <div>
                                            <div className="text-2xl font-black text-slate-900 tracking-tight">{trackingResult.tracking_number}</div>
                                            <div className="text-xs font-bold text-primary uppercase tracking-widest mt-1">{trackingResult.provider_name} • {trackingResult.product_id || 'GENERAL'}</div>
                                        </div>
                                    </div>
                                    <span className={`px-5 py-2.5 rounded-2xl text-[11px] font-black uppercase tracking-widest ${STATUS_COLORS[trackingResult.status] || 'bg-slate-100 text-slate-600'}`}>
                                        {formatStatus(trackingResult.status)}
                                    </span>
                                </div>
                            </div>

                            {/* Details Grid */}
                            <div className="grid grid-cols-1 lg:grid-cols-2 gap-0 divide-y lg:divide-y-0 lg:divide-x divide-slate-100">
                                {/* Left: Shipment Info */}
                                <div className="p-8 space-y-5">
                                    <h3 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.3em] mb-4">Shipment Details</h3>
                                    <div className="grid grid-cols-2 gap-5">
                                        <div className="flex items-start gap-3">
                                            <MapPin size={16} className="text-primary mt-0.5 shrink-0" />
                                            <div>
                                                <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Origin</div>
                                                <div className="text-sm font-bold text-slate-800 mt-0.5">{trackingResult.origin || '—'}</div>
                                            </div>
                                        </div>
                                        <div className="flex items-start gap-3">
                                            <MapPin size={16} className="text-secondary mt-0.5 shrink-0" />
                                            <div>
                                                <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Destination</div>
                                                <div className="text-sm font-bold text-slate-800 mt-0.5">{trackingResult.destination || '—'}</div>
                                            </div>
                                        </div>
                                        <div className="flex items-start gap-3">
                                            <Calendar size={16} className="text-amber-500 mt-0.5 shrink-0" />
                                            <div>
                                                <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Ordered</div>
                                                <div className="text-sm font-bold text-slate-800 mt-0.5">{formatDate(trackingResult.ordered_at)}</div>
                                            </div>
                                        </div>
                                        <div className="flex items-start gap-3">
                                            <Clock size={16} className="text-emerald-500 mt-0.5 shrink-0" />
                                            <div>
                                                <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">ETA</div>
                                                <div className="text-sm font-bold text-slate-800 mt-0.5">{formatDate(trackingResult.estimated_delivery)}</div>
                                            </div>
                                        </div>
                                        <div className="flex items-start gap-3">
                                            <Mail size={16} className="text-blue-500 mt-0.5 shrink-0" />
                                            <div>
                                                <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Customer</div>
                                                <div className="text-sm font-bold text-slate-800 mt-0.5">{trackingResult.customer_email || '—'}</div>
                                            </div>
                                        </div>
                                        <div className="flex items-start gap-3">
                                            <Phone size={16} className="text-teal-500 mt-0.5 shrink-0" />
                                            <div>
                                                <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Phone</div>
                                                <div className="text-sm font-bold text-slate-800 mt-0.5">{trackingResult.customer_phone || '—'}</div>
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                {/* Right: Events Timeline */}
                                <div className="p-8">
                                    <h3 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.3em] mb-4">Tracking Timeline</h3>
                                    {trackingResult.events && trackingResult.events.length > 0 ? (
                                        <div className="space-y-0">
                                            {trackingResult.events.map((evt, i) => (
                                                <div key={i} className="flex gap-4 group">
                                                    <div className="flex flex-col items-center">
                                                        <div className={`w-3.5 h-3.5 rounded-full ${STATUS_DOTS[evt.status] || 'bg-slate-300'} ring-4 ring-white shadow-sm ${i === 0 ? 'scale-125' : ''}`}></div>
                                                        {i < trackingResult.events.length - 1 && <div className="w-0.5 h-full min-h-[40px] bg-slate-200"></div>}
                                                    </div>
                                                    <div className="pb-6">
                                                        <div className="text-sm font-black text-slate-800">{evt.description}</div>
                                                        <div className="flex items-center gap-2 mt-1">
                                                            <span className={`px-2 py-0.5 rounded-lg text-[9px] font-black uppercase tracking-widest ${STATUS_COLORS[evt.status] || 'bg-slate-100 text-slate-500'}`}>
                                                                {formatStatus(evt.status)}
                                                            </span>
                                                            {evt.location && <span className="text-[10px] text-slate-400 font-bold">• {evt.location}</span>}
                                                        </div>
                                                        <div className="text-[10px] text-slate-400 font-bold mt-1">
                                                            {formatDate(evt.timestamp)} at {formatTime(evt.timestamp)}
                                                        </div>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    ) : (
                                        <p className="text-sm text-slate-400 italic">No tracking events recorded yet.</p>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
                {[
                    { label: 'Total Volume', value: stats.total, icon: Package, color: 'text-primary', border: 'border-slate-100' },
                    { label: 'Delivered', value: stats.delivered, icon: TrendingUp, color: 'text-accent', border: 'border-slate-200 bg-primary/5' },
                    { label: 'In Transit', value: stats.inTransit, icon: Clock, color: 'text-secondary', border: 'border-slate-100' },
                    { label: 'Delayed', value: stats.delayed, icon: AlertTriangle, color: 'text-red-500', border: 'border-slate-100' },
                ].map((item, i) => (
                    <div key={i} className={`glass p-8 rounded-[2.5rem] border ${item.border} relative overflow-hidden group hover:bg-white transition-all duration-500`}>
                        <div className={`absolute top-0 right-0 p-6 opacity-5 group-hover:scale-125 transition-transform duration-700 ${item.color}`}>
                            <item.icon size={120} />
                        </div>
                        <div className="flex items-center justify-between mb-2">
                            <span className="text-slate-400 font-black uppercase tracking-widest text-[10px]">{item.label}</span>
                        </div>
                        <div className="text-5xl font-black text-slate-900 tracking-tighter">{item.value}</div>
                        <div className={`h-1.5 w-12 rounded-full mt-4 bg-gradient-to-r from-transparent to-current opacity-30 ${item.color}`}></div>
                    </div>
                ))}
            </div>

            {/* Charts Box */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="glass p-10 rounded-[3rem] lg:col-span-2 h-[500px] border border-slate-100 relative group">
                    <div className="absolute inset-0 bg-mesh-gradient opacity-0 group-hover:opacity-100 transition-opacity duration-1000 pointer-events-none rounded-[3rem]"></div>
                    <h2 className="text-xs font-black mb-10 text-slate-400 uppercase tracking-[0.3em]">Temporal Logistics Stream (7D)</h2>
                    <ResponsiveContainer width="100%" height="80%">
                        <LineChart data={trends}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                            <XAxis dataKey="name" stroke="#14b8a6" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900, fill: '#14b8a660' }} dy={15} />
                            <YAxis stroke="#14b8a6" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900, fill: '#14b8a660' }} />
                            <Tooltip
                                contentStyle={{ backgroundColor: '#fff', border: '1px solid #f1f5f9', borderRadius: '24px', boxShadow: '0 25px 50px -12px rgba(0,0,0,0.05)' }}
                                itemStyle={{ color: '#0f172a', fontWeight: '900', textTransform: 'uppercase', fontSize: '10px' }}
                                cursor={{ stroke: '#14b8a6', strokeWidth: 1, strokeDasharray: '5 5' }}
                            />
                            <Line type="monotone" dataKey="shipments" stroke="#14b8a6" strokeWidth={6} dot={{ r: 0 }} activeDot={{ r: 10, strokeWidth: 0, fill: '#fff' }} />
                        </LineChart>
                    </ResponsiveContainer>
                </div>

                <div className="glass p-10 rounded-[3rem] h-[500px] border border-slate-100">
                    <h2 className="text-xs font-black mb-10 text-slate-400 uppercase tracking-[0.3em]">Operational Mix</h2>
                    <ResponsiveContainer width="100%" height="80%">
                        <PieChart>
                            <Pie data={pieData} cx="50%" cy="55%" innerRadius={90} outerRadius={120} paddingAngle={15} dataKey="value" stroke="none">
                                {pieData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} cornerRadius={20} />
                                ))}
                            </Pie>
                            <Tooltip
                                contentStyle={{ backgroundColor: '#fff', border: '1px solid #f1f5f9', borderRadius: '24px' }}
                                itemStyle={{ color: '#0f172a', fontWeight: '900', textTransform: 'uppercase', fontSize: '10px' }}
                            />
                        </PieChart>
                    </ResponsiveContainer>
                </div>
            </div>

            {/* Recent Shipments */}
            <div className="glass p-10 rounded-[3rem] border border-slate-100">
                <div className="flex items-center justify-between mb-8">
                    <h2 className="text-xs font-black text-slate-400 uppercase tracking-[0.3em]">Recent Shipments</h2>
                    <button
                        onClick={() => navigate('/dashboard/shipments')}
                        className="flex items-center gap-2 text-primary hover:text-secondary text-xs font-black uppercase tracking-widest transition-colors"
                    >
                        View All <ArrowRight size={14} />
                    </button>
                </div>
                {recentShipments.length > 0 ? (
                    <div className="overflow-hidden rounded-2xl">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-slate-100">
                                    <th className="text-left py-4 px-6 text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">Tracking</th>
                                    <th className="text-left py-4 px-6 text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">Route</th>
                                    <th className="text-left py-4 px-6 text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">Provider</th>
                                    <th className="text-left py-4 px-6 text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">Status</th>
                                    <th className="text-left py-4 px-6 text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">ETA</th>
                                </tr>
                            </thead>
                            <tbody>
                                {recentShipments.map((shipment, i) => (
                                    <tr key={shipment.id || i} className="border-b border-slate-50 hover:bg-slate-50/50 transition-colors group cursor-pointer"
                                        onClick={() => navigate(`/dashboard/shipments/${shipment.tracking_number}`)}
                                    >
                                        <td className="py-5 px-6">
                                            <span className="font-black text-sm text-slate-800 tracking-tight group-hover:text-primary transition-colors">
                                                {shipment.tracking_number || '—'}
                                            </span>
                                        </td>
                                        <td className="py-5 px-6">
                                            <span className="font-bold text-sm text-slate-600">
                                                {shipment.origin || '—'} → {shipment.destination || '—'}
                                            </span>
                                        </td>
                                        <td className="py-5 px-6">
                                            <span className="font-bold text-sm text-slate-500">
                                                {shipment.provider_code || '—'}
                                            </span>
                                        </td>
                                        <td className="py-5 px-6">
                                            <span className={`inline-flex px-3 py-1.5 rounded-full text-[10px] font-black uppercase tracking-widest ${STATUS_COLORS[shipment.status] || 'bg-slate-100 text-slate-600'}`}>
                                                {formatStatus(shipment.status)}
                                            </span>
                                        </td>
                                        <td className="py-5 px-6">
                                            <span className="text-xs font-bold text-slate-400">
                                                {formatDate(shipment.estimated_delivery)}
                                            </span>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                ) : (
                    <div className="flex flex-col items-center justify-center py-16 text-center">
                        <Package size={48} className="text-slate-300 mb-4" />
                        <p className="text-slate-400 font-bold text-sm mb-2">No shipments yet</p>
                        <p className="text-slate-300 text-xs">Register a shipment to start tracking</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default Overview;

