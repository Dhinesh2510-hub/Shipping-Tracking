import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from '../components/Sidebar';
import Overview from './Overview';
import Shipments from './Shipments';
import Analytics from './Analytics';
import Notifications from './Notifications';
import ShipmentDetail from './ShipmentDetail';
import DataVault from './DataVault';

const Dashboard = () => {
    return (
        <div className="flex min-h-screen bg-background bg-mesh-gradient text-slate-900">
            <Sidebar />
            <main className="flex-1 ml-72 p-12 overflow-y-auto">
                <Routes>
                    <Route index element={<Overview />} />
                    <Route path="shipments">
                        <Route index element={<Shipments />} />
                        <Route path=":trackingNumber" element={<ShipmentDetail />} />
                    </Route>
                    <Route path="analytics" element={<Analytics />} />
                    <Route path="notifications" element={<Notifications />} />
                    <Route path="vault" element={<DataVault />} />
                    <Route path="*" element={<Navigate to="/dashboard" />} />
                </Routes>
            </main>
        </div>
    );
};

export default Dashboard;
