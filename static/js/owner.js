// Owner logic

let pollInterval = null;

document.addEventListener('DOMContentLoaded', async () => {
    const user = await apiFetch('/api/me');
    if (!user || user.data.role !== 'owner') {
        window.location.href = '/';
        return;
    }
    
    loadDashboard();
});

async function loadDashboard() {
    showPage('page-dashboard');
    if(pollInterval) clearInterval(pollInterval);
    
    // Fetch info and stats
    const [restRes, statsRes] = await Promise.all([
        apiFetch('/api/owner/restaurant'),
        apiFetch('/api/owner/stats')
    ]);
    
    if(restRes && restRes.success) {
        document.getElementById('rest-name-display').innerText = restRes.data.name;
        renderToggleBtn(restRes.data.is_open);
    }
    
    if(statsRes && statsRes.success) {
        document.getElementById('stat-orders').innerText = statsRes.data.total_orders;
        document.getElementById('stat-revenue').innerText = '₹' + statsRes.data.revenue;
        document.getElementById('stat-rating').innerText = renderStars(statsRes.data.rating);
    }
    
    pollOrders();
    pollInterval = setInterval(pollOrders, 10000);
}

function renderToggleBtn(isOpen) {
    const btn = document.getElementById('toggle-store-btn');
    if(isOpen) {
        btn.innerHTML = '🏪 Store Open (Click to Close)';
        btn.style.background = 'var(--owner-green)';
    } else {
        btn.innerHTML = '💤 Store Closed (Click to Open)';
        btn.style.background = '#EF4444';
    }
}

async function toggleStore() {
    const res = await apiFetch('/api/owner/restaurant/toggle', 'POST');
    if(res && res.success) {
        renderToggleBtn(res.data.is_open);
        showToast(`Store is now ${res.data.is_open ? 'Open' : 'Closed'}`, "success");
    }
}

async function pollOrders() {
    const res = await apiFetch('/api/owner/orders');
    const container = document.getElementById('orders-list');
    
    if(res && res.success) {
        if(res.data.length === 0) {
            container.innerHTML = '<p class="text-center text-muted">No orders yet.</p>';
            return;
        }
        
        container.innerHTML = res.data.map(o => {
            let actions = '';
            if(o.status === 'Placed') {
                actions = `
                    <button class="btn-small action-ready" onclick="acceptOrder('${o.id}')">Accept & Prep</button>
                    <button class="btn-small action-reject" onclick="rejectOrder('${o.id}')">Reject</button>
                `;
            } else if (o.status === 'Preparing') {
                actions = `
                    <button class="btn-small action-accept" onclick="readyOrder('${o.id}')">Mark Ready for Agent</button>
                `;
            }
            
            let itemsHtml = o.items.map(i => `<div>${i.qty}x ${i.name}</div>`).join('');
            
            return `
                <div class="card" style="padding:20px; border-left:4px solid ${o.status === 'Placed' ? 'var(--primary)' : 'var(--owner-green)'}; margin-bottom:15px">
                    <div class="flex-between">
                        <h3>Order #${o.id}</h3>
                        <span class="badge" style="background:#F3F4F6; color:black">${o.status}</span>
                    </div>
                    <div class="mt-2" style="font-size:0.95rem">
                        ${itemsHtml}
                    </div>
                    <div class="flex-between mt-4">
                        <span class="price">Total: ₹${o.total.toFixed(2)}</span>
                        <div>${actions}</div>
                    </div>
                </div>
            `;
        }).join('');
    }
}

async function acceptOrder(id) {
    await apiFetch(`/api/owner/orders/${id}/accept`, 'POST');
    showToast("Order accepted for preparation.");
    pollOrders();
}

async function rejectOrder(id) {
    if(!confirm("Are you sure you want to reject this order?")) return;
    await apiFetch(`/api/owner/orders/${id}/reject`, 'POST');
    showToast("Order rejected.", "error");
    pollOrders();
}

async function readyOrder(id) {
    await apiFetch(`/api/owner/orders/${id}/ready`, 'POST');
    showToast("Order marked as ready. Waiting for agent.");
    pollOrders();
}

async function loadMenu() {
    if(pollInterval) clearInterval(pollInterval);
    showPage('page-menu');
    
    const res = await apiFetch('/api/owner/menu');
    const tbody = document.getElementById('menu-tbody');
    
    if(res && res.success) {
        tbody.innerHTML = res.data.map(m => `
            <tr>
                <td style="padding:10px; border-bottom:1px solid #eee">${m.emoji} ${m.name}</td>
                <td style="padding:10px; border-bottom:1px solid #eee">${m.category}</td>
                <td style="padding:10px; border-bottom:1px solid #eee">₹${m.price}</td>
                <td style="padding:10px; border-bottom:1px solid #eee">${m.is_available ? '✅ Yes' : '❌ No'}</td>
                <td style="padding:10px; border-bottom:1px solid #eee; text-align:right">
                    <button class="btn-small" onclick="toggleItemAvail('${m.id}', ${m.is_available}, ${m.price}, '${m.name.replace(/'/g, "\\'")}')">Toggle</button>
                    <button class="btn-small action-reject" onclick="deleteMenuItem('${m.id}')">Del</button>
                </td>
            </tr>
        `).join('');
    }
}

async function toggleItemAvail(id, currentAvail, price, name) {
    const res = await apiFetch(`/api/owner/menu/${id}`, 'PUT', {
        is_available: currentAvail ? 0 : 1,
        price, name, description: ''
    });
    if(res && res.success) loadMenu();
}

async function deleteMenuItem(id) {
    if(!confirm("Delete this item permanently?")) return;
    const res = await apiFetch(`/api/owner/menu/${id}`, 'DELETE');
    if(res && res.success) loadMenu();
}

async function addMenuItemForm() {
    const name = prompt("Item Name:");
    if(!name) return;
    const priceRange = prompt("Price (₹):");
    const price = parseFloat(priceRange) || 0;
    const category = prompt("Category (Mains, Starters, etc):") || 'Mains';
    const isVeg = confirm("Is it Vegetarian? (OK for Yes, Cancel for No)") ? 1 : 0;
    
    const res = await apiFetch('/api/owner/menu', 'POST', {
        name, price, category, is_veg: isVeg, emoji: '🍲', description: 'Newly added item'
    });
    
    if(res && res.success) {
        showToast("Item added successfully");
        loadMenu();
    }
}
