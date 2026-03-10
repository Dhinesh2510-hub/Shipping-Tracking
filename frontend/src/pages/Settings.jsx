import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import authService from '../services/authService';
import shipmentService from '../services/shipmentService';

const Settings = () => {
    const [user, setUser] = useState(null);
    const [orders, setOrders] = useState([]);
    const navigate = useNavigate();

    useEffect(() => {
        // fetch profile
        authService.getCurrentUser().then((u) => setUser(u));
        // fetch shipments as "orders" summary
        shipmentService.getShipments()
            .then((data) => setOrders(data))
            .catch((_) => setOrders([]));
    }, []);

    const handleLogout = () => {
        authService.logout();
        navigate('/', { replace: true });
    };

    return (
        <div className="p-8">
            <h1 className="text-3xl font-black mb-6">Settings & Profile</h1>

            {/* Profile section */}
            <section className="mb-8">
                <h2 className="text-2xl font-semibold mb-2">Your Profile</h2>
                {user ? (
                    <div className="space-y-1 text-slate-700">
                        <p><strong>Email:</strong> {user.email}</p>
                        <p><strong>Name:</strong> {user.full_name || '(not set)'}</p>
                        <p><strong>Role:</strong> {user.role}</p>
                    </div>
                ) : (
                    <p className="text-slate-500">Loading profile…</p>
                )}
            </section>

            {/* Orders section */}
            <section className="mb-8">
                <h2 className="text-2xl font-semibold mb-2">Your Orders</h2>
                {orders.length > 0 ? (
                    <ul className="list-disc list-inside text-slate-700">
                        {orders.map((o) => (
                            <li key={o.id}>
                                #{o.id} &ndash; {o.tracking_number} ({o.status})
                            </li>
                        ))}
                    </ul>
                ) : (
                    <p className="text-slate-500">No orders found.</p>
                )}
            </section>

            {/* Logout */}
            <button
                onClick={handleLogout}
                className="mt-4 px-6 py-3 bg-red-600 text-white rounded-2xl font-bold uppercase tracking-wide hover:bg-red-700 transition"
            >
                Logout / End Session
            </button>
        </div>
    );
};

export default Settings;
