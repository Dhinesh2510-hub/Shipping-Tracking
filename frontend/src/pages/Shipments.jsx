import React, { useState, useEffect } from 'react';
import { Search, Filter, MoreVertical, MapPin, Truck } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import shipmentService from '../services/shipmentService';
import AddShipmentModal from '../components/AddShipmentModal';
import useWebSocket from '../hooks/useWebSocket';
import { useAuth } from '../hooks/useAuth';
import LiveUpdateToast from '../components/LiveUpdateToast';
import { motion, AnimatePresence } from 'framer-motion';

const Shipments = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const { user } = useAuth();
    const [shipments, setShipments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [liveUpdate, setLiveUpdate] = useState(null);
    const [total, setTotal] = useState(0);
    const [skip, setSkip] = useState(0);
    const limit = 10;
    const [searchQuery, setSearchQuery] = useState('');
    const [debouncedQuery, setDebouncedQuery] = useState('');

    useEffect(() => {
        const timer = setTimeout(() => {
            setDebouncedQuery(searchQuery);
            setSkip(0); // Reset skip on new search
        }, 500);
        return () => clearTimeout(timer);
    }, [searchQuery]);

    const fetchShipments = async (isBackground = false) => {
        if (!isBackground) setLoading(true);
        try {
            const data = await shipmentService.getShipments(debouncedQuery, skip, limit);
            setShipments(data.items || []);
            setTotal(data.total || 0);
        } catch (err) {
            console.error('Failed to fetch shipments', err);
            setShipments([]);
            setTotal(0);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchShipments();
    }, [debouncedQuery, skip]);

    useEffect(() => {
        const params = new URLSearchParams(location.search);
        if (params.get('add') === 'true') {
            setIsModalOpen(true);
        }
    }, [location.search]);

    useWebSocket(user?.id, (update) => {
        setLiveUpdate(update);
        fetchShipments(true); // Background refresh
    });

    const getStatusColor = (status) => {
        const s = (status || '').toLowerCase();
        if (s.includes('delivered')) return 'text-accent bg-accent/10 ring-1 ring-accent/20';
        if (s.includes('transit') || s.includes('picked')) return 'text-primary bg-primary/10 ring-1 ring-primary/20';
        if (s.includes('order') || s.includes('pending')) return 'text-indigo-300/50 bg-white/5';
        if (s.includes('delay') || s.includes('anomaly')) return 'text-yellow-500 bg-yellow-500/10 ring-1 ring-yellow-500/20';
        return 'text-red-400 bg-red-400/10 ring-1 ring-red-400/20';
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

    const totalPages = Math.ceil(total / limit);
    const currentPage = Math.floor(skip / limit) + 1;

    return (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-4xl font-black text-slate-900 mb-2">Shipments</h1>
                    <p className="text-slate-500 font-medium">Manage and track {total} global shipments</p>
                </div>
                <div className="flex gap-4">
                    <button
                        onClick={() => setIsModalOpen(true)}
                        className="bg-primary hover:bg-secondary px-6 py-4 rounded-2xl font-black text-white transition-all shadow-xl shadow-primary/20 hover:scale-[1.02] active:scale-[0.98] uppercase tracking-widest text-xs"
                    >
                        Add Shipment
                    </button>
                    <div className="relative group">
                        <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-indigo-400/50 group-focus-within:text-primary transition-colors" size={20} />
                        <input
                            type="text"
                            placeholder="Tracking ID or Reference..."
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="pl-12 pr-6 py-4 glass rounded-2xl focus:outline-none focus:ring-2 focus:ring-primary/50 w-80 text-slate-900 placeholder:text-slate-400 transition-all font-medium"
                        />
                    </div>
                </div>
            </div>

            <div className="glass rounded-3xl overflow-hidden shadow-2xl flex flex-col">
                <table className="w-full text-left border-collapse">
                    <thead>
                        <tr className="border-b border-slate-100">
                            <th className="px-8 py-6 font-bold text-xs uppercase tracking-widest text-slate-400">Logistics Info</th>
                            <th className="px-8 py-6 font-bold text-xs uppercase tracking-widest text-slate-400">Route</th>
                            <th className="px-8 py-6 font-bold text-xs uppercase tracking-widest text-slate-400">Status</th>
                            <th className="px-8 py-6 font-bold text-xs uppercase tracking-widest text-slate-400">Last Sync</th>
                            <th className="px-8 py-6 font-bold text-xs uppercase tracking-widest text-slate-400">Ordered / ETA</th>
                            <th className="px-8 py-6"></th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-50">
                        {loading ? (
                            <tr><td colSpan="6" className="px-8 py-20 text-center"><div className="animate-pulse text-slate-300 font-black text-2xl uppercase tracking-tighter">Synchronizing Data...</div></td></tr>
                        ) : (!Array.isArray(shipments) || shipments.length === 0) ? (
                            <tr><td colSpan="6" className="px-8 py-20 text-center text-slate-300 font-medium italic">No shipment records found in this view</td></tr>
                        ) : (
                            <AnimatePresence mode="popLayout">
                                {shipments.map((s, index) => (
                                    <motion.tr
                                        key={s.id}
                                        layout
                                        initial={{ opacity: 0, x: -20 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: index * 0.05 }}
                                        onClick={() => navigate(`/dashboard/shipments/${s.tracking_number}`)}
                                        className="hover:bg-slate-50/50 transition-all group cursor-pointer"
                                    >
                                        <td className="px-8 py-6">
                                            <div className="flex items-center gap-4">
                                                <div className="p-3 bg-primary/10 rounded-xl text-primary ring-1 ring-primary/20 shadow-lg shadow-primary/5 group-hover:scale-110 transition-transform">
                                                    <Truck size={24} />
                                                </div>
                                                <div className="flex-1">
                                                    <div className="font-black text-slate-800 text-lg tracking-tight group-hover:text-primary transition-all duration-300 transform group-hover:translate-x-1 flex items-center gap-2">
                                                        {s.tracking_number}
                                                        <div className="w-1.5 h-1.5 bg-primary rounded-full opacity-0 group-hover:opacity-100 transition-opacity" />
                                                    </div>
                                                    <div className="text-[10px] text-primary font-black uppercase tracking-widest mt-0.5">{s.provider_code} • {s.product_id || 'GENERAL'}</div>
                                                </div>
                                            </div>
                                        </td>
                                        <td className="px-8 py-6">
                                            <div className="text-sm font-bold text-slate-800 flex items-center gap-2">
                                                <MapPin size={16} className="text-primary/70" /> {s.origin || 'N/A'}
                                            </div>
                                            <div className="text-xs text-slate-400 mt-1 font-medium pl-6">→ {s.destination || 'N/A'}</div>
                                        </td>
                                        <td className="px-8 py-6">
                                            <span className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest ${getStatusColor(s.status)}`}>
                                                {s.status}
                                            </span>
                                        </td>
                                        <td className="px-8 py-6">
                                            <div className="text-sm font-black text-slate-400">
                                                {(s?.updated_at && !isNaN(new Date(s.updated_at))) ? new Date(s.updated_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '---'}
                                            </div>
                                            <div className="text-[10px] text-slate-300 font-bold uppercase mt-1">
                                                Last Intel Sync
                                            </div>
                                        </td>
                                        <td className="px-8 py-6">
                                            <div className="text-sm font-black text-slate-800">
                                                {(s?.estimated_delivery && !isNaN(new Date(s.estimated_delivery))) ? new Date(s.estimated_delivery).toLocaleDateString('en-US', { day: 'numeric', month: 'short' }) : '---'}
                                                {s?.estimated_delivery && (
                                                    <span className="text-xs text-slate-400 ml-2">({formatRemaining(s.estimated_delivery)})</span>
                                                )}
                                            </div>
                                            <div className="text-[10px] text-slate-400 font-bold uppercase mt-1">
                                                {(s?.ordered_at && !isNaN(new Date(s.ordered_at))) ? `Ordered ${new Date(s.ordered_at).toLocaleDateString('en-US', { day: 'numeric', month: 'short' })}` : 'Schedule Pending'}
                                            </div>
                                        </td>
                                        <td className="px-8 py-6 text-right">
                                            <div className="flex items-center justify-end gap-3">
                                                <button
                                                    onClick={(e) => {
                                                        e.stopPropagation();
                                                        navigate(`/dashboard/shipments/${s.tracking_number}`);
                                                    }}
                                                    className="px-4 py-2 bg-primary/10 text-primary hover:bg-primary hover:text-white rounded-xl text-[10px] font-black uppercase tracking-widest transition-all shadow-sm"
                                                >
                                                    Track Status
                                                </button>
                                                <button className="p-2 text-slate-400 hover:text-slate-900 glass rounded-xl transition-all">
                                                    <MoreVertical size={18} />
                                                </button>
                                            </div>
                                        </td>
                                    </motion.tr>
                                ))}
                            </AnimatePresence>
                        )}
                    </tbody>
                </table>
                
                {/* Pagination Controls */}
                {totalPages > 1 && (
                    <div className="px-8 py-6 border-t border-slate-100 flex items-center justify-between bg-slate-50/50">
                        <div className="text-xs font-bold text-slate-400 uppercase tracking-widest">
                            Showing {skip + 1} - {Math.min(skip + limit, total)} of {total}
                        </div>
                        <div className="flex gap-2">
                            <button
                                disabled={skip === 0}
                                onClick={() => setSkip(Math.max(0, skip - limit))}
                                className="px-4 py-2 glass rounded-xl text-xs font-black uppercase tracking-widest disabled:opacity-30 transition-all hover:bg-white active:scale-95"
                            >
                                Previous
                            </button>
                            <div className="flex items-center px-4 text-xs font-black text-primary bg-primary/10 rounded-xl ring-1 ring-primary/20">
                                {currentPage} / {totalPages}
                            </div>
                            <button
                                disabled={skip + limit >= total}
                                onClick={() => setSkip(skip + limit)}
                                className="px-4 py-2 glass rounded-xl text-xs font-black uppercase tracking-widest disabled:opacity-30 transition-all hover:bg-white active:scale-95"
                            >
                                Next
                            </button>
                        </div>
                    </div>
                )}
            </div>

            <AddShipmentModal
                isOpen={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                onSuccess={fetchShipments}
            />
            <LiveUpdateToast update={liveUpdate} onClear={() => setLiveUpdate(null)} />
        </div>
    );
};

export default Shipments;
