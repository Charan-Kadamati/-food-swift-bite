// Agent logic

let pollInterval = null;

document.addEventListener('DOMContentLoaded', async () => {
    const user = await apiFetch('/api/me');
    if (!user || user.data.role !== 'agent') {
        window.location.href = '/';
        return;
    }
    
    document.getElementById('user-name-display').innerText = user.data.name;
    loadDashboard();
});

async function loadDashboard() {
    showPage('page-dashboard');
    if(pollInterval) clearInterval(pollInterval);
    
    await checkActiveOrder();
    
    // Start polling if no active order
    if (document.getElementById('active-order-area').classList.contains('hidden')) {
        pollAvailable();
        pollInterval = setInterval(pollAvailable, 10000);
    }
}

async function checkActiveOrder() {
    const res = await apiFetch('/api/agent/active-order');
    if(res && res.success && res.data) {
        if(pollInterval) clearInterval(pollInterval);
        const order = res.data;
        document.getElementById('available-orders-area').classList.add('hidden');
        const activeArea = document.getElementById('active-order-area');
        activeArea.classList.remove('hidden');
        
        let buttonsHtml = '';
        if(order.status === 'Preparing') {
            buttonsHtml = `<button class="btn-main" onclick="pickupOrder('${order.id}')" style="background:var(--owner-green)">Confirm Pickup at ${order.restaurant_name}</button>`;
        } else if (order.status === 'OutForDelivery') {
            buttonsHtml = `<button class="btn-main" onclick="deliverOrder('${order.id}')" style="background:var(--agent-blue)">Mark Delivered to Customer</button>`;
        }
        
        activeArea.innerHTML = `
            <div class="card" style="padding:20px; border-left: 5px solid var(--primary)">
                <div class="flex-between">
                    <h3>Active Delivery #${order.id}</h3>
                    <span class="badge" style="background:#FEF08A; color:#854D0E">${order.status}</span>
                </div>
                <div class="mt-4" style="background:var(--bg); padding:15px; border-radius:8px">
                    <p><b>From:</b> ${order.restaurant_name}</p>
                    <p><b>To:</b> ${order.delivery_address}</p>
                    <div style="margin-top:10px">
                        <b>Items:</b>
                        <ul style="margin-left:20px; color:gray; font-size:0.9rem">
                            ${order.items.map(i => `<li>${i.qty}x ${i.name}</li>`).join('')}
                        </ul>
                    </div>
                    <div class="flex-between mt-2">
                        <span class="price">Earning: ₹${order.delivery_fee}</span>
                        <span class="price" style="color:var(--primary)">To Collect: ₹${order.total}</span>
                    </div>
                </div>
                <div class="mt-4">
                    ${buttonsHtml}
                </div>
            </div>
        `;
    } else {
        document.getElementById('active-order-area').classList.add('hidden');
        document.getElementById('available-orders-area').classList.remove('hidden');
    }
}

async function pollAvailable() {
    const res = await apiFetch('/api/agent/available-orders');
    const container = document.getElementById('available-orders-list');
    if(res && res.success) {
        if(res.data.length === 0) {
            container.innerHTML = '<p class="text-center" style="color:gray; margin-top:20px">No available orders nearby...</p>';
            return;
        }
        
        container.innerHTML = res.data.map(o => `
            <div class="card" style="padding:15px; margin-bottom:15px">
                <div class="flex-between">
                    <b>${o.restaurant_name}</b>
                    <span class="price text-primary">₹${o.delivery_fee}</span>
                </div>
                <p style="font-size:0.9rem; margin-top:5px">Drop: ${o.delivery_address}</p>
                <div class="flex-between mt-2">
                    <span style="font-size:0.8rem; color:gray">Status: ${o.status}</span>
                    <button class="btn-small action-accept" onclick="acceptOrder('${o.id}')">Accept Order</button>
                </div>
            </div>
        `).join('');
    }
}

async function acceptOrder(id) {
    const res = await apiFetch(`/api/agent/accept/${id}`, 'POST');
    if(res && res.success) {
        showToast("Order Accepted!", "success");
        loadDashboard();
    } else {
        showToast(res.error || "Failed to accept", "error");
    }
}

async function pickupOrder(id) {
    const res = await apiFetch(`/api/agent/pickup/${id}`, 'POST');
    if(res && res.success) {
        showToast("Food picked up!", "success");
        loadDashboard();
    }
}

async function deliverOrder(id) {
    const res = await apiFetch(`/api/agent/deliver/${id}`, 'POST');
    if(res && res.success) {
        showToast("Order delivered successfully! Earnings updated.", "success");
        loadDashboard();
    }
}

async function loadHistory() {
    if(pollInterval) clearInterval(pollInterval);
    showPage('page-history');
    
    const res = await apiFetch('/api/agent/history');
    const container = document.getElementById('history-list');
    if(res && res.success) {
        container.innerHTML = res.data.map(o => `
            <div class="card" style="padding:15px; margin-bottom:15px">
                <div class="flex-between">
                    <b>Order #${o.id}</b>
                    <span class="price" style="color:var(--owner-green)">+₹${o.delivery_fee}</span>
                </div>
                <p style="font-size:0.9rem; color:gray">${new Date(o.created_at).toLocaleString()}</p>
                <p style="font-size:0.9rem; margin-top:5px">${o.restaurant_name} ➔ ${o.delivery_address}</p>
            </div>
        `).join('');
    }
}

async function toggleOnlineStatus() {
    const res = await apiFetch('/api/agent/toggle-status', 'POST');
    if(res && res.success) {
        const btn = document.getElementById('toggle-status-btn');
        if(res.data.is_online) {
            btn.innerHTML = '🟢 Online';
            showToast("You are now online", "success");
            loadDashboard();
        } else {
            btn.innerHTML = '🔴 Offline';
            showToast("You are offline", "info");
            if(pollInterval) clearInterval(pollInterval);
            document.getElementById('available-orders-list').innerHTML = '';
        }
    }
}
