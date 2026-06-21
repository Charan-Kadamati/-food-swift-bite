// Shared JS Utilities

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function showPage(pageId) {
    document.querySelectorAll('.page-view').forEach(el => el.classList.add('hidden'));
    const target = document.getElementById(pageId);
    if(target) {
        target.classList.remove('hidden');
    }
}

async function apiFetch(endpoint, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    if (body) {
        options.body = JSON.stringify(body);
    }
    options.credentials = 'include';
    
    try {
        const res = await fetch(`${window.location.protocol}//${window.location.host}${endpoint}`, options);
        if (res.status === 401 && window.location.pathname !== '/' && window.location.pathname !== '/index.html') {
            window.location.href = '/';
            return null;
        }
        return await res.json();
    } catch (e) {
        console.error("API Error", e);
        showToast("Network error occurred", "error");
        return null;
    }
}

async function logout() {
    await apiFetch('/api/logout', 'POST');
    window.location.href = '/';
}

function renderStars(rating) {
    let stars = '';
    for(let i=1; i<=5; i++) {
        stars += i <= Math.round(rating) ? '★' : '☆';
    }
    return `<span style="color:#FFA41C">${stars} ${rating}</span>`;
}

// Simple modal handling
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'flex';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Attach generic close to buttons with close-modal class
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.close-modal').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal-overlay').style.display = 'none';
        });
    });
});
