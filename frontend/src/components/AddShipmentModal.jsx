import React, { useState, useEffect } from 'react';
import { X, Package, Truck, Calendar, Hash, MapPin } from 'lucide-react';
import shipmentService from '../services/shipmentService';

const AddShipmentModal = ({ isOpen, onClose, onSuccess }) => {
    const [providers, setProviders] = useState([]);
    const [loading, setLoading] = useState(false);
    const [formData, setFormData] = useState({
        tracking_number: '',
        provider_code: '',
        product_id: '',
        origin: '',
        destination: '',
        current_location: '',
        customer_email: '',
        customer_phone: '',
        ordered_at: new Date().toISOString().split('T')[0],
        estimated_delivery: ''
    });

    useEffect(() => {
        if (isOpen) {
            const fetchProviders = async () => {
                try {
                    const data = await shipmentService.getProviders();
                    const providersArray = Array.isArray(data) ? data : [];
                    setProviders(providersArray);
                    if (providersArray.length > 0) {
                        setFormData(prev => ({ ...prev, provider_code: providersArray[0].code }));
                    }
                } catch (err) {
                    console.error('Failed to fetch providers', err);
                    setProviders([]);
                }
            };
            fetchProviders();
        }
    }, [isOpen]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            // Convert dates to ISO strings for backend
            const payload = {
                ...formData,
                ordered_at: new Date(formData.ordered_at).toISOString(),
                estimated_delivery: formData.estimated_delivery ? new Date(formData.estimated_delivery).toISOString() : null
            };
            await shipmentService.createShipment(payload);
            onSuccess();
            onClose();
        } catch (err) {
            console.error('Failed to create shipment', err);
            alert('Failed to create shipment. Please check the details.');
        } finally {
            setLoading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
            <div className="absolute inset-0 bg-slate-900/40 backdrop-blur-sm" onClick={onClose}></div>
            <div className="glass w-full max-w-2xl rounded-[2.5rem] overflow-hidden shadow-2xl relative animate-in zoom-in-95 duration-300">
                <div className="p-8 border-b border-slate-100 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                        <div className="p-3 bg-primary/10 rounded-2xl text-primary ring-1 ring-primary/20 shadow-lg shadow-primary/5">
                            <Package size={24} />
                        </div>
                        <div>
                            <h2 className="text-2xl font-black text-slate-900 tracking-tight">Register <span className="text-primary italic">Target</span></h2>
                            <p className="text-slate-400 text-[10px] font-black uppercase tracking-widest">Entry Point • v2.0</p>
                        </div>
                    </div>
                    <button onClick={onClose} className="p-2 text-slate-300 hover:text-slate-900 transition-colors">
                        <X size={24} />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-10 space-y-8">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Tracking Identity</label>
                            <div className="relative group">
                                <Hash className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <input
                                    required
                                    value={formData.tracking_number}
                                    onChange={e => setFormData({ ...formData, tracking_number: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-300"
                                    placeholder="FDX-STREAM-XXXX"
                                />
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Logistics Node</label>
                            <div className="relative group">
                                <Truck className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <select
                                    value={formData.provider_code}
                                    onChange={e => setFormData({ ...formData, provider_code: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] appearance-none"
                                >
                                    {providers.map(p => (
                                        <option key={p.id} value={p.code} className="bg-white">{p.name}</option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Customer Identity (Email)</label>
                            <div className="relative group">
                                <div className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors font-black text-xs">@</div>
                                <input
                                    type="email"
                                    required
                                    value={formData.customer_email}
                                    onChange={e => setFormData({ ...formData, customer_email: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-300"
                                    placeholder="CUSTOMER@EXAMPLE.COM"
                                />
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">WhatsApp / Contact</label>
                            <div className="relative group">
                                <div className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors font-black text-xs">WA</div>
                                <input
                                    type="tel"
                                    required
                                    value={formData.customer_phone}
                                    onChange={e => setFormData({ ...formData, customer_phone: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-300"
                                    placeholder="+1 234 567 890"
                                />
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Asset SKU</label>
                            <div className="relative group">
                                <Package className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <input
                                    required
                                    value={formData.product_id}
                                    onChange={e => setFormData({ ...formData, product_id: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-300"
                                    placeholder="GLOBAL-ASSET-01"
                                />
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Origin Coordinate</label>
                            <div className="relative group">
                                <MapPin className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <input
                                    required
                                    value={formData.origin}
                                    onChange={e => setFormData({ ...formData, origin: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-300"
                                    placeholder="Source Hub"
                                />
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Terminal Coordinate</label>
                            <div className="relative group">
                                <MapPin className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <input
                                    required
                                    value={formData.destination}
                                    onChange={e => setFormData({ ...formData, destination: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-300"
                                    placeholder="Target Port"
                                />
                            </div>
                        </div>

                        <div className="space-y-3 md:col-span-2">
                            <label className="block text-[10px] font-black text-primary uppercase tracking-widest ml-1">📍 Live Location Hub (Starts Tracking Here)</label>
                            <div className="relative group">
                                <MapPin className="absolute left-5 top-1/2 -translate-y-1/2 text-primary group-focus-within:text-secondary transition-colors" size={18} />
                                <input
                                    value={formData.current_location}
                                    onChange={e => setFormData({ ...formData, current_location: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-primary/5 border border-primary/20 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px] placeholder:text-slate-400"
                                    placeholder="Current Waypoint (e.g. Bangalore Hub)"
                                />
                            </div>
                        </div>

                        <div className="space-y-3">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Transaction Date</label>
                            <div className="relative group">
                                <Calendar className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <input
                                    type="date"
                                    required
                                    value={formData.ordered_at}
                                    onChange={e => setFormData({ ...formData, ordered_at: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px]"
                                />
                            </div>
                        </div>

                        <div className="space-y-3 md:col-span-2">
                            <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Projected Delivery (Optional)</label>
                            <div className="relative group">
                                <Calendar className="absolute left-5 top-1/2 -translate-y-1/2 text-primary/40 group-focus-within:text-primary transition-colors" size={18} />
                                <input
                                    type="date"
                                    value={formData.estimated_delivery}
                                    onChange={e => setFormData({ ...formData, estimated_delivery: e.target.value })}
                                    className="w-full pl-14 pr-5 py-5 bg-slate-50 border border-slate-100 rounded-[1.5rem] text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all font-black uppercase tracking-widest text-[10px]"
                                />
                            </div>
                        </div>
                    </div>

                    <div className="pt-10 flex gap-6">
                        <button
                            type="button"
                            onClick={onClose}
                            className="flex-1 px-8 py-5 border border-slate-100 rounded-[1.5rem] font-black text-slate-400 hover:bg-slate-50 hover:text-slate-900 transition-all uppercase tracking-widest text-[10px]"
                        >
                            Abort
                        </button>
                        <button
                            type="submit"
                            disabled={loading}
                            className="flex-[2] px-8 py-5 bg-primary hover:bg-secondary text-white font-black rounded-[1.5rem] transition-all shadow-2xl shadow-primary/30 hover:scale-[1.02] active:scale-[0.98] uppercase tracking-widest text-[10px] disabled:opacity-50"
                        >
                            {loading ? 'Initializing Stream...' : 'Authorize Transaction'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default AddShipmentModal;
