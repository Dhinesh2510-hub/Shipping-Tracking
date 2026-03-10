import React, { useState, useEffect } from 'react';
import { Bell, CheckCircle, Info, AlertTriangle, Clock, Mail, MessageSquare } from 'lucide-react';
import shipmentService from '../services/shipmentService';

const Notifications = () => {
    const [notifications, setNotifications] = useState([]);
    const [loading, setLoading] = useState(true);

    const fetchNotifications = async () => {
        try {
            const data = await shipmentService.getNotifications();
            setNotifications(Array.isArray(data) ? data : []);
        } catch (error) {
            console.error('Failed to fetch notifications:', error);
            setNotifications([]);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchNotifications();
        const interval = setInterval(fetchNotifications, 15000); // Pulse check every 15s
        return () => clearInterval(interval);
    }, []);

    const markAsRead = async (id) => {
        try {
            await shipmentService.markNotificationAsRead(id);
            fetchNotifications();
        } catch (error) {
            console.error('Failed to mark as read:', error);
        }
    };

    const getIcon = (type) => {
        switch (type.toLowerCase()) {
            case 'success':
            case 'delivered': return <CheckCircle className="text-primary" />;
            case 'warning':
            case 'delayed': return <AlertTriangle className="text-secondary" />;
            case 'email': return <Mail className="text-primary/60" />;
            case 'whatsapp': return <MessageSquare className="text-accent" />;
            default: return <Bell className="text-primary/40" />;
        }
    };

    const formatTime = (dateStr) => {
        const date = new Date(dateStr);
        if (isNaN(date)) return '---';
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + ' • ' + date.toLocaleDateString();
    };

    return (
        <div className="max-w-5xl mx-auto space-y-12 animate-in fade-in slide-in-from-bottom-8 duration-1000">
            <div className="flex items-center justify-between pb-6 border-b border-slate-200">
                <div>
                    <h1 className="text-5xl font-black text-slate-900 mb-2 tracking-tighter">Mission <span className="text-primary italic">Control</span></h1>
                    <p className="text-slate-500 font-bold uppercase tracking-[0.2em] text-xs">Omni-channel Alert Stream • Live</p>
                </div>
                {notifications.length > 0 && (
                    <button
                        onClick={async () => {
                            if (window.confirm('Terminate all active intelligence logs?')) {
                                try {
                                    await shipmentService.clearAllNotifications();
                                    fetchNotifications();
                                } catch (e) {
                                    console.error('Purge failed', e);
                                }
                            }
                        }}
                        className="px-6 py-3 bg-red-50 text-red-500 rounded-2xl font-black uppercase tracking-widest text-[10px] hover:bg-red-500 hover:text-white transition-all shadow-sm border border-red-100"
                    >
                        Purge All Logs
                    </button>
                )}
            </div>

            {loading ? (
                <div className="flex items-center justify-center h-48">
                    <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-primary"></div>
                </div>
            ) : (!Array.isArray(notifications) || notifications.length === 0) ? (
                <div className="glass p-20 rounded-[3rem] text-center border border-slate-100">
                    <div className="bg-primary/10 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
                        <Bell className="text-primary" size={32} />
                    </div>
                    <h3 className="text-xl font-black text-slate-900 mb-2">System Silence</h3>
                    <p className="text-slate-500 font-bold uppercase tracking-widest text-[10px]">No active intelligence logs detected</p>
                </div>
            ) : (
                <div className="space-y-6">
                    {notifications.map((n) => (
                        <div
                            key={n.id}
                            onClick={() => !n.is_read && markAsRead(n.id)}
                            className={`glass p-8 rounded-[2.5rem] flex gap-8 transition-all hover:scale-[1.01] hover:bg-white group relative overflow-hidden cursor-pointer ${!n.is_read ? 'border-primary/20 shadow-primary/5' : 'border-slate-100 opacity-80'}`}
                        >
                            {!n.is_read && <div className="absolute top-0 left-0 w-1.5 h-full bg-primary shadow-lg shadow-primary/50"></div>}
                            <div className="mt-1 p-5 bg-slate-50 rounded-3xl group-hover:bg-primary/5 transition-colors border border-slate-100 shadow-sm relative">
                                {getIcon(n.type)}
                                {!n.is_read && <div className="absolute -top-1 -right-1 w-4 h-4 bg-primary rounded-full border-4 border-white animate-pulse"></div>}
                            </div>
                            <div className="flex-1">
                                <div className="flex items-center justify-between mb-2">
                                    <h3 className="text-xl font-black text-slate-900 tracking-tight group-hover:text-primary transition-colors">{n.title}</h3>
                                    <span className="text-[10px] font-black text-slate-400 flex items-center gap-2 uppercase tracking-[0.2em]">
                                        <Clock size={12} className="text-primary/40" /> {formatTime(n.created_at)}
                                    </span>
                                </div>
                                <p className="text-slate-500 text-sm font-bold leading-relaxed uppercase tracking-wide">{n.message}</p>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default Notifications;
