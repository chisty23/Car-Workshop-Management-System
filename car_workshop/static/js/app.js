/**
 * ═══════════════════════════════════════════════════════════════════════════════
 * CAR WORKSHOP MANAGEMENT SYSTEM - PRODUCTION JAVASCRIPT
 * Responsive Drawer | Adaptive Theme Engine | Global Search (Ctrl+K) | Auto-Charts
 * ═══════════════════════════════════════════════════════════════════════════════
 */

document.addEventListener('DOMContentLoaded', function () {
    // ═══ 1. MOBILE SIDEBAR DRAWER & BACKDROP ═══
    const sidebarToggleBtns = document.querySelectorAll('[data-sidebar-toggle]');
    const sidebar = document.querySelector('[data-app-sidebar]');

    // Create backdrop element dynamically if sidebar exists
    let backdrop = document.querySelector('.sidebar-backdrop');
    if (!backdrop && sidebar) {
        backdrop = document.createElement('div');
        backdrop.className = 'sidebar-backdrop';
        document.body.appendChild(backdrop);
    }

    function toggleSidebar() {
        if (!sidebar) return;
        const isShown = sidebar.classList.toggle('show');
        if (backdrop) backdrop.classList.toggle('show', isShown);
        document.body.style.overflow = isShown ? 'hidden' : '';
    }

    function closeSidebar() {
        if (sidebar && sidebar.classList.contains('show')) {
            sidebar.classList.remove('show');
            if (backdrop) backdrop.classList.remove('show');
            document.body.style.overflow = '';
        }
    }

    sidebarToggleBtns.forEach(btn => {
        btn.addEventListener('click', function (e) {
            e.stopPropagation();
            toggleSidebar();
        });
    });

    if (backdrop) {
        backdrop.addEventListener('click', closeSidebar);
    }

    // Close sidebar on mobile when clicking any navigation link
    if (sidebar) {
        sidebar.querySelectorAll('.sidebar-link').forEach(link => {
            link.addEventListener('click', function () {
                if (window.innerWidth < 992) {
                    closeSidebar();
                }
            });
        });
    }

    // Auto-close mobile sidebar if window resized to desktop
    window.addEventListener('resize', function () {
        if (window.innerWidth >= 992 && sidebar && sidebar.classList.contains('show')) {
            closeSidebar();
        }
    });

    // ═══ 2. THEME ENGINE (DARK / LIGHT) & CHART RE-RENDER ═══
    const themeToggleBtns = document.querySelectorAll('.js-theme-toggle');
    const savedTheme = localStorage.getItem('cw_theme') || 'light';

    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);

    themeToggleBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('cw_theme', newTheme);
            updateThemeIcon(newTheme);
            renderAllCharts();
        });
    });

    function updateThemeIcon(theme) {
        themeToggleBtns.forEach(btn => {
            const icon = btn.querySelector('i');
            if (icon) {
                if (theme === 'light') {
                    icon.className = 'bi bi-moon-stars';
                } else {
                    icon.className = 'bi bi-sun';
                }
            }
        });
    }

    // ═══ 3. GLOBAL SEARCH (CTRL + K / CMD + K) ═══
    const searchModalEl = document.getElementById('globalSearchModal');
    const searchInput = document.getElementById('globalSearchInput');
    const searchResults = document.getElementById('globalSearchResults');

    document.addEventListener('keydown', function (e) {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            if (searchModalEl && typeof bootstrap !== 'undefined') {
                const modal = bootstrap.Modal.getOrCreateInstance(searchModalEl);
                modal.show();
            }
        }
    });

    if (searchModalEl && searchInput) {
        searchModalEl.addEventListener('shown.bs.modal', function () {
            searchInput.focus();
        });

        let searchTimeout = null;
        searchInput.addEventListener('input', function () {
            clearTimeout(searchTimeout);
            const query = this.value.trim();

            if (query.length < 2) {
                if (searchResults) {
                    searchResults.innerHTML = '<div class="text-center py-4 text-muted small"><i class="bi bi-keyboard me-2"></i>Type at least 2 characters to search across workshop records...</div>';
                }
                return;
            }

            searchTimeout = setTimeout(() => {
                if (!searchResults) return;
                searchResults.innerHTML = '<div class="text-center py-4 text-muted small"><span class="spinner-border spinner-border-sm me-2"></span>Searching workshop records...</div>';

                fetch(`/jobcards/api/search/?q=${encodeURIComponent(query)}`)
                    .then(res => res.json())
                    .then(data => {
                        if (!data.results || data.results.length === 0) {
                            searchResults.innerHTML = '<div class="text-center py-4 text-muted small"><i class="bi bi-search me-2"></i>No matching records found.</div>';
                            return;
                        }

                        let html = '';
                        data.results.forEach(r => {
                            html += `
                                <a href="${r.url}" class="p-3 bg-dark bg-opacity-50 rounded-3 border border-secondary border-opacity-25 text-decoration-none text-white d-flex justify-content-between align-items-center hover-surface">
                                    <div>
                                        <div class="fw-bold text-accent">${r.title}</div>
                                        <div class="text-xs text-muted">${r.subtitle || ''}</div>
                                    </div>
                                    <span class="badge bg-secondary bg-opacity-25 text-info">${r.category || 'Record'}</span>
                                </a>
                            `;
                        });
                        searchResults.innerHTML = html;
                    })
                    .catch(() => {
                        searchResults.innerHTML = `
                            <div class="p-3 bg-dark bg-opacity-50 rounded-3 border border-secondary border-opacity-25 text-xs text-muted">
                                Search query "${query}" submitted. Press Enter or select from module navigation.
                            </div>
                        `;
                    });
            }, 250);
        });
    }

    // ═══ 4. CHART.JS AUTOMATIC INITIALIZER ═══
    let chartInstances = {};

    function renderAllCharts() {
        if (typeof Chart === 'undefined') return;

        const isLight = document.documentElement.getAttribute('data-theme') === 'light';
        const textColor = isLight ? '#475569' : '#94a3b8';
        const gridColor = isLight ? 'rgba(15, 23, 42, 0.08)' : 'rgba(255, 255, 255, 0.06)';

        const chartElements = document.querySelectorAll('canvas[data-chart]');
        chartElements.forEach(canvas => {
            const chartKey = canvas.getAttribute('data-chart');
            const chartType = canvas.getAttribute('data-chart-type') || 'bar';
            const chartLabel = canvas.getAttribute('data-chart-label') || 'Value';
            const baseColor = canvas.getAttribute('data-chart-color') || '#06b6d4';

            // Get data from window.appChartData or fallback
            let chartData = null;
            if (window.appChartData && window.appChartData[chartKey]) {
                chartData = window.appChartData[chartKey];
            }

            if (!chartData || !chartData.labels || chartData.labels.length === 0) {
                return;
            }

            // Destroy previous instance if exists
            if (chartInstances[chartKey]) {
                chartInstances[chartKey].destroy();
            }

            const ctx = canvas.getContext('2d');
            let backgroundColors = baseColor;
            let borderColors = baseColor;

            if (chartType === 'line') {
                const gradient = ctx.createLinearGradient(0, 0, 0, 300);
                gradient.addColorStop(0, isLight ? 'rgba(8, 145, 178, 0.25)' : 'rgba(6, 182, 212, 0.35)');
                gradient.addColorStop(1, 'rgba(6, 182, 212, 0.0)');
                backgroundColors = gradient;
            } else if (chartType === 'doughnut' || chartType === 'pie') {
                backgroundColors = [
                    '#06b6d4', '#3b82f6', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#64748b'
                ];
                borderColors = isLight ? '#ffffff' : '#0f172a';
            } else if (chartType === 'bar') {
                backgroundColors = isLight ? 'rgba(37, 99, 235, 0.85)' : 'rgba(6, 182, 212, 0.85)';
            }

            chartInstances[chartKey] = new Chart(ctx, {
                type: chartType,
                data: {
                    labels: chartData.labels,
                    datasets: [{
                        label: chartLabel,
                        data: chartData.values,
                        backgroundColor: backgroundColors,
                        borderColor: borderColors,
                        borderWidth: chartType === 'line' ? 2.5 : 1,
                        fill: chartType === 'line',
                        tension: 0.35,
                        borderRadius: chartType === 'bar' ? 6 : 0,
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: chartType === 'doughnut' || chartType === 'pie',
                            position: 'bottom',
                            labels: {
                                color: textColor,
                                font: { family: 'Inter', size: 11 },
                                boxWidth: 12,
                                padding: 12
                            }
                        },
                        tooltip: {
                            backgroundColor: isLight ? '#ffffff' : '#0f172a',
                            titleColor: isLight ? '#0f172a' : '#ffffff',
                            bodyColor: isLight ? '#475569' : '#cbd5e1',
                            borderColor: isLight ? 'rgba(15, 23, 42, 0.15)' : 'rgba(255, 255, 255, 0.12)',
                            borderWidth: 1,
                            padding: 10,
                            boxPadding: 4,
                            cornerRadius: 8,
                        }
                    },
                    scales: (chartType === 'doughnut' || chartType === 'pie') ? {} : {
                        x: {
                            grid: { color: gridColor, drawBorder: false },
                            ticks: { color: textColor, font: { family: 'Inter', size: 11 } }
                        },
                        y: {
                            grid: { color: gridColor, drawBorder: false },
                            ticks: { color: textColor, font: { family: 'Inter', size: 11 } },
                            beginAtZero: true
                        }
                    }
                }
            });
        });
    }

    renderAllCharts();

    // ═══ 5. AUTO DISMISS ALERTS & TOASTS ═══
    document.querySelectorAll('.js-auto-toast').forEach(toast => {
        setTimeout(() => {
            toast.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-8px)';
            setTimeout(() => toast.remove(), 400);
        }, 5000);
    });

    // ═══ 6. BOOTSTRAP TOOLTIPS INITIALIZATION ═══
    if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
});
