/**
 * Main JS - Utility functions for SPK Kos application
 * Handles toasts, spinners, and common UI interactions
 */

// ============ TOAST NOTIFICATIONS ============
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const icons = {
        success: 'bi-check-circle-fill',
        error: 'bi-exclamation-circle-fill',
        info: 'bi-info-circle-fill'
    };

    const colors = {
        success: 'var(--accent-green)',
        error: 'var(--accent-red)',
        info: 'var(--accent-blue)'
    };

    const toast = document.createElement('div');
    toast.className = `toast-glass ${type}`;
    toast.innerHTML = `
        <i class="bi ${icons[type] || icons.info}" style="color: ${colors[type] || colors.info}; font-size: 1.2rem;"></i>
        <span style="flex: 1; font-size: 0.9rem;">${message}</span>
        <button onclick="this.parentElement.remove()" style="background: none; border: none; color: var(--text-muted); cursor: pointer; padding: 0;">
            <i class="bi bi-x-lg"></i>
        </button>
    `;
    container.appendChild(toast);

    // Auto remove after 4s
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// ============ LOADING SPINNER ============
function showSpinner() {
    const overlay = document.getElementById('spinnerOverlay');
    if (overlay) overlay.classList.add('active');
}

function hideSpinner() {
    const overlay = document.getElementById('spinnerOverlay');
    if (overlay) overlay.classList.remove('active');
}

// ============ FORMAT HELPERS ============
function formatRupiah(num) {
    return 'Rp ' + new Intl.NumberFormat('id-ID').format(num);
}

function formatNumber(num, decimals = 2) {
    return parseFloat(num).toFixed(decimals);
}

// ============ SMOOTH SCROLL ============
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

// ============ NAVBAR SCROLL EFFECT ============
let lastScrollY = 0;
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar-custom');
    if (!navbar) return;

    if (window.scrollY > 50) {
        navbar.style.background = 'rgba(10, 14, 26, 0.95)';
        navbar.style.boxShadow = '0 4px 16px rgba(0, 0, 0, 0.3)';
    } else {
        navbar.style.background = 'rgba(10, 14, 26, 0.85)';
        navbar.style.boxShadow = 'none';
    }
    lastScrollY = window.scrollY;
});

// ============ PAGE LOAD ANIMATION ============
document.addEventListener('DOMContentLoaded', () => {
    // Animate fade-in-up elements
    const observers = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animationPlayState = 'running';
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.fade-in-up').forEach(el => {
        el.style.animationPlayState = 'paused';
        observers.observe(el);
    });
});

console.log('%c🏠 SPK Kos GIS - SAW Method', 'color: #3b82f6; font-size: 1.2rem; font-weight: bold;');
console.log('%cPython Flask + Leaflet.js + Scikit-learn', 'color: #94a3b8; font-size: 0.9rem;');
