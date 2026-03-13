import React, { useState, useEffect } from 'react';
import { supabase } from '../services/supabaseClient';
import { Package, Truck, CheckCircle, Clock, MapPin, AlertCircle } from 'lucide-react';

const ShipmentTimeline = ({ shipmentId }) => {
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (!shipmentId) return;

        // 1. Initial Fetch
        const fetchEvents = async () => {
            try {
                setLoading(true);
                const { data, error } = await supabase
                    .from('shipment_events')
                    .select('*')
                    .eq('shipment_id', shipmentId)
                    .order('timestamp', { ascending: true });

                if (error) throw error;
                setEvents(data || []);
            } catch (err) {
                console.error('Error fetching shipment events:', err.message);
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };

        fetchEvents();

        // 2. Realtime Subscription
        const channel = supabase
            .channel(`shipment_events:${shipmentId}`)
            .on(
                'postgres_changes',
                {
                    event: 'INSERT',
                    schema: 'public',
                    table: 'shipment_events',
                    filter: `shipment_id=eq.${shipmentId}`,
                },
                (payload) => {
                    console.log('New shipment event received:', payload);
                    setEvents((prev) => [...prev, payload.new]);
                }
            )
            .subscribe((status) => {
                if (status === 'SUBSCRIBED') {
                    console.log('✅ Realtime subscription active for shipment:', shipmentId);
                }
            });

        return () => {
            supabase.removeChannel(channel);
        };
    }, [shipmentId]);

    const getStatusIcon = (status) => {
        const s = status.toLowerCase();
        if (s.includes('picked')) return <Package className="text-indigo-500" size={18} />;
        if (s.includes('transit')) return <Truck className="text-blue-500" size={18} />;
        if (s.includes('delivered')) return <CheckCircle className="text-emerald-500" size={18} />;
        if (s.includes('delay')) return <AlertCircle className="text-amber-500" size={18} />;
        return <Clock className="text-slate-400" size={18} />;
    };

    if (loading) return <div className="p-8 text-center text-slate-400 font-bold uppercase text-[10px] tracking-widest animate-pulse">Syncing Timeline...</div>;
    
    if (error) return (
        <div className="p-8 bg-rose-50/50 rounded-3xl border border-rose-100/50 text-center">
            <AlertCircle className="mx-auto text-rose-500 mb-2" size={24} />
            <div className="text-xs font-black text-rose-600 uppercase tracking-widest">Connection Failed</div>
            <div className="text-[10px] text-rose-400 mt-1">{error}</div>
        </div>
    );

    if (events.length === 0) return (
        <div className="p-8 text-center text-slate-400 font-bold uppercase text-[10px] tracking-widest border border-dashed border-slate-200 rounded-3xl">
            Awaiting Telemetry Signals
        </div>
    );

    return (
        <div className="space-y-8 relative">
            <div className="absolute left-[23px] top-2 bottom-2 w-0.5 bg-slate-100"></div>
            {events.map((event, index) => (
                <div key={event.id || index} className="flex gap-6 relative group animate-in slide-in-from-left duration-500">
                    <div className={`w-12 h-12 rounded-2xl flex items-center justify-center z-10 shadow-lg ring-4 ring-white ${index === events.length - 1 ? 'bg-primary text-white scale-110 shadow-primary/30' : 'bg-white text-slate-400 border border-slate-100'}`}>
                        {getStatusIcon(event.status)}
                    </div>
                    <div className="flex-1 border-b border-slate-50 pb-6 last:border-0">
                        <div className="flex justify-between items-start mb-1">
                            <h4 className={`text-sm font-black uppercase tracking-tight ${index === events.length - 1 ? 'text-slate-900' : 'text-slate-400'}`}>
                                {event.status.replace(/_/g, ' ')}
                            </h4>
                            <span className="text-[10px] font-bold text-slate-300">
                                {new Date(event.created_at || event.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                            </span>
                        </div>
                        <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2 flex items-center gap-1">
                            <MapPin size={10} /> {event.location || 'Logistics Hub'}
                        </p>
                        <p className="text-xs text-slate-500 font-medium leading-relaxed">{event.description}</p>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default ShipmentTimeline;
