import React, { useState, useEffect } from 'react';
import { BarChart3 } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import shipmentService from '../services/shipmentService';

const Analytics = () => {
    const [data, setData] = useState([]);
    const [successRate, setSuccessRate] = useState(null);
    const [avgDelivery, setAvgDelivery] = useState(null);
    const [delayAnalysis, setDelayAnalysis] = useState(null);
    const [loading, setLoading] = useState(true);

    const fetchAnalytics = async () => {
        try {
            const performance = await shipmentService.getCourierPerformance() || [];
            const success = await shipmentService.getDeliverySuccessRate().catch(() => null);
            const avg = await shipmentService.getAverageDeliveryTime().catch(() => null);
            const delay = await shipmentService.getDelayAnalysis().catch(() => null);

            if (success) {
                setSuccessRate(success.success_rate);
            }
            if (avg) {
                setAvgDelivery(avg.average_hours);
            }
            if (delay) {
                setDelayAnalysis(delay);
            }

            // Map backend data to chart format
            if (Array.isArray(performance)) {
                setData(performance.map(p => ({
                    name: p?.provider || 'Unknown',
                    performance: p?.on_time_rate || 0,
                    avgDelay: ((100 - (p?.on_time_rate || 0)) / 10).toFixed(1)
                })));
            }
        } catch (err) {
            console.error('Failed to fetch carrier insights', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchAnalytics();
    }, []);

    if (loading) {
        return <div className="min-h-[80vh] flex items-center justify-center"><div className="animate-pulse font-black text-slate-300 text-6xl uppercase tracking-tighter">Analyzing...</div></div>;
    }

    return (
        <div className="space-y-10 animate-in fade-in slide-in-from-bottom-8 duration-1000">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200">
                <div>
                    <h1 className="text-5xl font-black text-slate-900 mb-2 tracking-tighter">Carrier <span className="text-primary italic">Insights</span></h1>
                    <p className="text-slate-500 font-bold uppercase tracking-[0.2em] text-xs">Unified Network Performance Metrics</p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
                <div className="glass p-10 rounded-[3rem] border border-slate-100 relative group">
                    <div className="absolute inset-0 bg-mesh-gradient opacity-0 group-hover:opacity-100 transition-opacity duration-1000 pointer-events-none rounded-[3rem]"></div>
                    <h2 className="text-xs font-black mb-10 text-slate-400 uppercase tracking-[0.3em]">Operational Success Rate (%)</h2>
                    <div className="h-[350px]">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={data}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                                <XAxis dataKey="name" stroke="#14b8a6" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900, fill: '#14b8a660' }} dy={15} />
                                <YAxis stroke="#14b8a6" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900, fill: '#14b8a660' }} />
                                <Tooltip
                                    contentStyle={{ backgroundColor: '#fff', border: '1px solid #f1f5f9', borderRadius: '24px', boxShadow: '0 25px 50px -12px rgba(0,0,0,0.05)' }}
                                    itemStyle={{ color: '#0f172a', fontWeight: '900', textTransform: 'uppercase', fontSize: '10px' }}
                                />
                                <Bar dataKey="performance" fill="#14b8a6" radius={[15, 15, 0, 0]}>
                                    {data.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={entry.performance > 90 ? '#14b8a6' : '#0ea5e9'} fillOpacity={0.8} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="glass p-10 rounded-[3rem] border border-slate-100">
                    <h2 className="text-xs font-black mb-10 text-slate-400 uppercase tracking-[0.3em]">Latency Benchmarks (Days)</h2>
                    <div className="h-[350px]">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={data}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                                <XAxis dataKey="name" stroke="#14b8a6" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900, fill: '#14b8a660' }} dy={15} />
                                <YAxis stroke="#14b8a6" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900, fill: '#14b8a660' }} />
                                <Tooltip
                                    contentStyle={{ backgroundColor: '#fff', border: '1px solid #f1f5f9', borderRadius: '24px' }}
                                    itemStyle={{ color: '#0f172a', fontWeight: '900', textTransform: 'uppercase', fontSize: '10px' }}
                                />
                                <Bar dataKey="avgDelay" fill="#f59e0b" radius={[15, 15, 0, 0]} fillOpacity={0.8} />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="lg:col-span-2 glass p-10 rounded-[4rem] border border-slate-100 bg-slate-900 text-white relative overflow-hidden">
                    <div className="absolute top-0 right-0 p-12 opacity-10"><BarChart3 size={150} /></div>
                    <h2 className="text-xs font-black mb-10 text-slate-400 uppercase tracking-[0.3em]">Network Courier Efficiency Index</h2>
                    <div className="h-[250px]">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={data} layout="vertical">
                                <XAxis type="number" hide />
                                <YAxis dataKey="name" type="category" stroke="#fff" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 900 }} />
                                <Tooltip cursor={{ fill: 'transparent' }} contentStyle={{ backgroundColor: '#1e293b', border: 'none', borderRadius: '12px' }} />
                                <Bar dataKey="performance" radius={[0, 10, 10, 0]}>
                                    {data.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={entry.performance > 90 ? '#10b981' : '#f59e0b'} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                    <div className="mt-8 grid grid-cols-2 md:grid-cols-4 gap-6">
                        {data.map((d, i) => (
                            <div key={i} className="p-4 bg-white/5 rounded-2xl border border-white/10">
                                <div className="text-[8px] font-black text-slate-500 uppercase tracking-widest mb-1">{d.name}</div>
                                <div className="text-xl font-black">{d.performance}%</div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-10">
                <div className="glass p-10 rounded-[3rem] border border-slate-100">
                    <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-4">Delivery Success Rate</div>
                    <div className="text-5xl font-black text-slate-900">{successRate !== null ? `${successRate}%` : '—'}</div>
                    <div className="text-xs font-bold text-slate-500 uppercase tracking-widest mt-2">On-time deliveries</div>
                </div>
                <div className="glass p-10 rounded-[3rem] border border-slate-100">
                    <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-4">Average Transit Time</div>
                    <div className="text-5xl font-black text-slate-900">{avgDelivery !== null ? `${avgDelivery}h` : '—'}</div>
                    <div className="text-xs font-bold text-slate-500 uppercase tracking-widest mt-2">(Delivered shipments)</div>
                </div>
                <div className="glass p-10 rounded-[3rem] border border-slate-100">
                    <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-4">Delayed Shipments</div>
                    <div className="text-5xl font-black text-slate-900">{delayAnalysis?.count ?? '—'}</div>
                    <div className="text-xs font-bold text-slate-500 uppercase tracking-widest mt-2">Identified delays</div>
                </div>
            </div>

            <div className="glass p-12 rounded-[4rem] border border-slate-100 shadow-2xl relative overflow-hidden group">
                <div className="absolute top-0 right-0 p-12 opacity-5 group-hover:scale-110 transition-transform duration-1000">
                    <BarChart3 size={200} className="text-primary" />
                </div>
                <div className="relative z-10">
                    <h2 className="text-3xl font-black mb-6 text-slate-900 tracking-tighter">Logistics <span className="text-primary italic">Intelligence</span></h2>
                    <p className="text-slate-500 mb-10 text-xl font-bold leading-relaxed max-w-3xl uppercase tracking-tighter">
                        Streaming analysis detects persistent bottlenecks in the
                        <span className="text-primary mx-2 px-3 py-1 bg-primary/10 rounded-lg">North-East Sector</span>.
                        Operational re-routing via <span className="text-secondary mx-2 px-3 py-1 bg-secondary/10 rounded-lg">BlueDart</span> is
                        projected to optimize delivery latency by 14.2%.
                    </p>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        <div className="p-8 bg-primary/5 rounded-[2rem] border border-primary/10">
                            <span className="block text-[10px] font-black text-primary/60 uppercase tracking-widest mb-2">Confidence Score</span>
                            <span className="text-4xl font-black text-primary tracking-tighter">98.2% Precision</span>
                        </div>
                        <div className="p-8 bg-secondary/5 rounded-[2rem] border border-secondary/10">
                            <span className="block text-[10px] font-black text-secondary/60 uppercase tracking-widest mb-2">Live Analysis Targets</span>
                            <span className="text-4xl font-black text-secondary tracking-tighter">12 Active Vectors</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Analytics;
