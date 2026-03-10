import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, X } from 'lucide-react';

const LiveUpdateToast = ({ update, onClear }) => {
    if (!update) return null;

    return (
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0, y: 50, scale: 0.9 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                className="fixed bottom-8 right-8 z-[200] w-96 glass p-6 rounded-[2rem] border border-primary/20 shadow-2xl shadow-primary/10"
            >
                <div className="flex items-start gap-4">
                    <div className="p-3 bg-primary/10 rounded-xl text-primary">
                        <Bell size={20} className="animate-bounce" />
                    </div>
                    <div className="flex-1">
                        <div className="flex items-center justify-between mb-1">
                            <h4 className="font-black text-slate-900 uppercase tracking-tighter">Live Intelligence</h4>
                            <button onClick={onClear} className="text-slate-400 hover:text-slate-900 transition-colors">
                                <X size={16} />
                            </button>
                        </div>
                        <p className="text-xs font-bold text-slate-500 uppercase tracking-tight leading-relaxed">
                            Shipment <span className="text-primary">{update.tracking_number}</span> status changed to <span className="text-slate-900">{update.status}</span>.
                        </p>
                    </div>
                </div>
            </motion.div>
        </AnimatePresence>
    );
};

export default LiveUpdateToast;
