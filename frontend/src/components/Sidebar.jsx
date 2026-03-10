import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Package, BarChart3, Bell, Settings, LogOut } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

const Sidebar = () => {
    const { logout } = useAuth();

    const navItems = [
        { icon: <LayoutDashboard size={20} />, label: 'Overview', path: '/dashboard' },
        { icon: <Package size={20} />, label: 'Shipments', path: '/dashboard/shipments' },
        { icon: <BarChart3 size={20} />, label: 'Analytics', path: '/dashboard/analytics' },
        { icon: <Bell size={20} />, label: 'Mission Control', path: '/dashboard/notifications' },
    ];

    return (
        <div className="w-72 h-screen bg-white border-r border-slate-200 flex flex-col p-8 fixed left-0 top-0 z-50 shadow-sm">
            <div className="flex items-center gap-4 mb-14 px-2">
                <div className="p-3 bg-primary rounded-2xl shadow-2xl shadow-primary/20 ring-1 ring-white/10">
                    <Package className="text-white" size={28} />
                </div>
                <div>
                    <span className="text-2xl font-black tracking-tighter text-slate-900 block">Track<span className="text-primary italic">Port</span></span>
                    <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">v2.0 Aurora</span>
                </div>
            </div>

            <nav className="flex-1 space-y-4">
                {navItems.map((item) => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        end
                        className={({ isActive }) =>
                            `flex items-center gap-4 px-5 py-4 rounded-[1.5rem] transition-all duration-500 font-black uppercase tracking-widest text-[10px] ${isActive
                                ? 'bg-primary text-white shadow-lg shadow-primary/20 scale-[1.02]'
                                : 'text-slate-500 hover:bg-slate-50 hover:text-primary hover:translate-x-1'
                            }`
                        }
                    >
                        {item.icon}
                        <span>{item.label}</span>
                    </NavLink>
                ))}
            </nav>

            <div className="pt-8 border-t border-slate-100 space-y-4">
                <NavLink
                    to="/dashboard/settings"
                    className={({ isActive }) =>
                        `w-full flex items-center gap-4 px-5 py-4 text-slate-500 hover:bg-slate-50 hover:text-slate-900 rounded-[1.5rem] font-black uppercase tracking-widest text-[10px] transition-all ${isActive ? 'bg-primary text-white shadow-lg shadow-primary/20 scale-[1.02]' : ''}`
                    }
                >
                    <Settings size={22} />
                    <span>Settings</span>
                </NavLink>
                <button
                    onClick={logout}
                    className="w-full flex items-center gap-4 px-5 py-4 text-red-500/60 hover:bg-red-50 hover:text-red-600 rounded-[1.5rem] font-black uppercase tracking-widest text-[10px] transition-all"
                >
                    <LogOut size={22} />
                    <span>Terminate Session</span>
                </button>
            </div>
        </div>
    );
};

export default Sidebar;
