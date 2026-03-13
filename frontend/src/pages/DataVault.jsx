import React, { useState, useEffect } from 'react';
import { Shield, HardDrive, Download, Calendar, Box, RefreshCw, Lock, Trash2, Search, ExternalLink } from 'lucide-react';
import { shipmentService } from '../services/shipmentService';

const DataVault = () => {
    const [files, setFiles] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [filterSession, setFilterSession] = useState('all');

    useEffect(() => {
        fetchVaultFiles();
    }, []);

    const fetchVaultFiles = async () => {
        setLoading(true);
        try {
            const data = await shipmentService.getVaultFiles();
            setFiles(data);
        } catch (error) {
            console.error('Error fetching vault files:', error);
        } finally {
            setLoading(false);
        }
    };

    const formatSize = (bytes) => {
        if (!bytes) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    };

    const sessions = ['all', ...new Set(files.map(f => f.session))];

    const filteredFiles = files.filter(f => 
        (filterSession === 'all' || f.session === filterSession) &&
        f.name.toLowerCase().includes(searchTerm.toLowerCase())
    );

    return (
        <div className="p-8 space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
            {/* Header Section */}
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
                <div className="space-y-2">
                    <div className="flex items-center gap-3">
                        <div className="p-3 bg-primary/10 rounded-2xl">
                            <Shield className="text-primary" size={32} />
                        </div>
                        <h1 className="text-4xl font-black tracking-tight text-slate-900 uppercase">Data <span className="text-primary italic">Vault</span></h1>
                    </div>
                    <p className="text-slate-500 font-medium">Secure Cloud Storage & System Backups Browser</p>
                </div>
                
                <button 
                    onClick={fetchVaultFiles}
                    disabled={loading}
                    className="flex items-center gap-3 px-6 py-4 bg-slate-900 hover:bg-slate-800 text-white rounded-2xl transition-all font-black uppercase tracking-widest text-xs disabled:opacity-50 group shadow-lg shadow-slate-200"
                >
                    <RefreshCw size={18} className={loading ? 'animate-spin' : 'group-hover:rotate-180 transition-transform duration-500'} />
                    Refresh Vault
                </button>
            </div>

            {/* Stats Overview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="bg-white/60 backdrop-blur-xl p-8 rounded-[2.5rem] border border-white shadow-sm hover:shadow-xl hover:scale-[1.02] transition-all duration-500">
                    <div className="flex justify-between items-start mb-4">
                        <div className="p-3 bg-secondary/10 rounded-2xl text-secondary">
                            <Box size={24} />
                        </div>
                        <span className="px-3 py-1 bg-green-100 text-green-600 rounded-full text-[10px] font-black uppercase tracking-widest">Active</span>
                    </div>
                    <div className="text-3xl font-black text-slate-900 mb-1">{files.length}</div>
                    <div className="text-slate-500 text-sm font-bold uppercase tracking-widest">Secured Files</div>
                </div>

                <div className="bg-white/60 backdrop-blur-xl p-8 rounded-[2.5rem] border border-white shadow-sm hover:shadow-xl hover:scale-[1.02] transition-all duration-500">
                    <div className="flex justify-between items-start mb-4">
                        <div className="p-3 bg-primary/10 rounded-2xl text-primary">
                            <Calendar size={24} />
                        </div>
                    </div>
                    <div className="text-3xl font-black text-slate-900 mb-1">{sessions.length - 1}</div>
                    <div className="text-slate-500 text-sm font-bold uppercase tracking-widest">Backup Sessions</div>
                </div>

                <div className="bg-white/60 backdrop-blur-xl p-8 rounded-[2.5rem] border border-white shadow-sm hover:shadow-xl hover:scale-[1.02] transition-all duration-500">
                    <div className="flex justify-between items-start mb-4">
                        <div className="p-3 bg-slate-900/10 rounded-2xl text-slate-900">
                            <HardDrive size={24} />
                        </div>
                    </div>
                    <div className="text-3xl font-black text-slate-900 mb-1">
                        {formatSize(files.reduce((acc, curr) => acc + curr.size, 0))}
                    </div>
                    <div className="text-slate-500 text-sm font-bold uppercase tracking-widest">Vault Volume</div>
                </div>
            </div>

            {/* Controls */}
            <div className="flex flex-col md:flex-row gap-4 items-center">
                <div className="relative flex-1 group">
                    <Search className="absolute left-6 top-1/2 -translate-y-1/2 text-slate-400 group-focus-within:text-primary transition-colors" size={20} />
                    <input 
                        type="text"
                        placeholder="Search specific file..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="w-full pl-16 pr-6 py-5 bg-white border-2 border-slate-50 rounded-[2rem] text-slate-900 focus:outline-none focus:border-primary/20 focus:ring-4 focus:ring-primary/5 transition-all font-bold"
                    />
                </div>
                
                <select 
                    value={filterSession}
                    onChange={(e) => setFilterSession(e.target.value)}
                    className="px-8 py-5 bg-white border-2 border-slate-50 rounded-[2rem] text-slate-900 focus:outline-none focus:border-primary/20 font-black uppercase tracking-widest text-[10px] min-w-[240px] appearance-none cursor-pointer"
                >
                    {sessions.map(s => (
                        <option key={s} value={s}>{s === 'all' ? 'All Backup Sets' : s.replace('backups/', '')}</option>
                    ))}
                </select>
            </div>

            {/* File Browser Table */}
            <div className="bg-white/40 backdrop-blur-xl rounded-[3rem] border border-white shadow-2xl overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="border-b border-slate-100 bg-slate-50/50">
                                <th className="px-8 py-6 text-[10px] font-black text-slate-400 uppercase tracking-widest">Asset Name</th>
                                <th className="px-8 py-6 text-[10px] font-black text-slate-400 uppercase tracking-widest">Session ID</th>
                                <th className="px-8 py-6 text-[10px] font-black text-slate-400 uppercase tracking-widest">Volume</th>
                                <th className="px-8 py-6 text-[10px] font-black text-slate-400 uppercase tracking-widest">Created At</th>
                                <th className="px-8 py-6 text-[10px] font-black text-slate-400 uppercase tracking-widest">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-50">
                            {loading ? (
                                Array(5).fill(0).map((_, i) => (
                                    <tr key={i} className="animate-pulse">
                                        <td colSpan="5" className="px-8 py-6">
                                            <div className="h-10 bg-slate-100 rounded-2xl w-full"></div>
                                        </td>
                                    </tr>
                                ))
                            ) : filteredFiles.length > 0 ? (
                                filteredFiles.map((file, idx) => (
                                    <tr key={idx} className="group hover:bg-white/80 transition-all duration-300">
                                        <td className="px-8 py-6">
                                            <div className="flex items-center gap-4">
                                                <div className="p-3 bg-white border border-slate-100 rounded-2xl group-hover:bg-primary/5 group-hover:border-primary/20 transition-all">
                                                    <Lock className="text-slate-400 group-hover:text-primary" size={18} />
                                                </div>
                                                <span className="font-black text-slate-900 tracking-tight">{file.name}</span>
                                            </div>
                                        </td>
                                        <td className="px-8 py-6">
                                            <span className="text-[10px] font-black bg-slate-100 px-3 py-1 rounded-lg text-slate-500 uppercase tracking-widest">
                                                {file.session.replace('backups/', '')}
                                            </span>
                                        </td>
                                        <td className="px-8 py-6">
                                            <span className="font-bold text-slate-600">{formatSize(file.size)}</span>
                                        </td>
                                        <td className="px-8 py-6">
                                            <span className="text-sm text-slate-500 font-medium">
                                                {file.created_at ? new Date(file.created_at).toLocaleString() : 'N/A'}
                                            </span>
                                        </td>
                                        <td className="px-8 py-6">
                                            <div className="flex items-center gap-3 opacity-0 group-hover:opacity-100 transition-opacity">
                                                <a 
                                                    href={file.url} 
                                                    target="_blank" 
                                                    rel="noopener noreferrer"
                                                    className="p-3 bg-primary/10 hover:bg-primary text-primary hover:text-white rounded-2xl transition-all shadow-sm"
                                                    title="View/Download"
                                                >
                                                    <Download size={18} />
                                                </a>
                                                <button className="p-3 bg-red-50 hover:bg-red-500 text-red-400 hover:text-white rounded-2xl transition-all shadow-sm" title="Purge Asset">
                                                    <Trash2 size={18} />
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                ))
                            ) : (
                                <tr>
                                    <td colSpan="5" className="px-8 py-20 text-center">
                                        <div className="flex flex-col items-center gap-4 opacity-30">
                                            <Box size={48} />
                                            <p className="font-black uppercase tracking-widest text-xs">The vault is silent. No assets found.</p>
                                        </div>
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Footer Tip */}
            <div className="flex items-center gap-3 p-6 bg-amber-50 rounded-[2rem] border border-amber-100/50">
                <div className="p-2 bg-amber-500 text-white rounded-xl shadow-lg shadow-amber-200">
                    <Lock size={16} />
                </div>
                <p className="text-xs font-bold text-amber-700">
                    Security Tip: Backups are encrypted at rest on Supabase. Public URLs are signed and generated on-the-fly for recovery sessions only.
                </p>
            </div>
        </div>
    );
};

export default DataVault;
