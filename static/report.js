// ═══════════════════════════════════════════════════
//  FINZY – REPORT PAGE JAVASCRIPT
//  Date presets, Chart.js rendering, and utilities
// ═══════════════════════════════════════════════════


// ===== DATE PRESET LOGIC =====

function setPreset(type) {
    const today = new Date();
    let fromDate, toDate;

    switch (type) {
        case 'this_month':
            fromDate = new Date(today.getFullYear(), today.getMonth(), 1);
            toDate = today;
            break;
        case 'last_month':
            fromDate = new Date(today.getFullYear(), today.getMonth() - 1, 1);
            toDate = new Date(today.getFullYear(), today.getMonth(), 0);
            break;
        case 'last_7':
            fromDate = new Date(today);
            fromDate.setDate(today.getDate() - 6);
            toDate = today;
            break;
        case 'last_30':
            fromDate = new Date(today);
            fromDate.setDate(today.getDate() - 29);
            toDate = today;
            break;
    }

    document.getElementById('fromDate').value = formatDate(fromDate);
    document.getElementById('toDate').value = formatDate(toDate);

    // Highlight active preset
    document.querySelectorAll('.preset-btn').forEach(b => b.classList.remove('active'));
    event.target.closest('.preset-btn').classList.add('active');

    // Auto-submit
    document.getElementById('reportForm').submit();
}

function formatDate(d) {
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// Auto-fill "This Month" if no dates set on page load
document.addEventListener('DOMContentLoaded', function () {
    const fromInput = document.getElementById('fromDate');
    const toInput = document.getElementById('toDate');
    if (fromInput && toInput && !fromInput.value && !toInput.value) {
        const today = new Date();
        const monthStart = new Date(today.getFullYear(), today.getMonth(), 1);
        fromInput.value = formatDate(monthStart);
        toInput.value = formatDate(today);
    }
});


// ===== CHART RENDERING =====

const COLORS = [
    '#6366f1', '#10b981', '#f59e0b', '#ef4444', '#3b82f6',
    '#8b5cf6', '#14b8a6', '#f97316', '#ec4899', '#06b6d4',
    '#84cc16', '#a855f7', '#d946ef', '#0ea5e9', '#22c55e'
];

function getChartBorderColor() {
    return getComputedStyle(document.body).getPropertyValue('--bg-card').trim() || '#fff';
}


/**
 * Initialize all report charts with data passed from the template.
 * Called from report.html after Jinja injects the data.
 */
function initReportCharts(data) {
    const borderColor = getChartBorderColor();

    // ── 1. Expense Category Pie Chart ──
    if (data.catLabels && data.catLabels.length > 0) {
        new Chart(document.getElementById('categoryPieChart'), {
            type: 'doughnut',
            data: {
                labels: data.catLabels,
                datasets: [{
                    data: data.catPercentages,
                    backgroundColor: COLORS.slice(0, data.catLabels.length),
                    borderWidth: 2,
                    borderColor: borderColor
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 16, font: { size: 12 } } }
                }
            }
        });
    }

    // ── 2. Expense Category Bar Chart ──
    if (data.catLabels && data.catAmounts && data.catAmounts.length > 0) {
        new Chart(document.getElementById('categoryBarChart'), {
            type: 'bar',
            data: {
                labels: data.catLabels,
                datasets: [{
                    label: 'Amount (₹)',
                    data: data.catAmounts,
                    backgroundColor: COLORS.slice(0, data.catLabels.length),
                    borderRadius: 6,
                    maxBarThickness: 40
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, ticks: { callback: v => '₹' + v } },
                    x: { ticks: { maxRotation: 45 } }
                }
            }
        });
    }

    // ── 3. Daily Spending Trend Line Chart ──
    if (data.trendData && data.trendData.length > 0) {
        const trendLabels = data.trendData.map(d => d.date);
        const trendAmounts = data.trendData.map(d => d.amount);

        new Chart(document.getElementById('trendLineChart'), {
            type: 'line',
            data: {
                labels: trendLabels,
                datasets: [{
                    label: 'Daily Expense (₹)',
                    data: trendAmounts,
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.08)',
                    fill: true,
                    tension: 0.3,
                    pointBackgroundColor: '#6366f1',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 4,
                    pointHoverRadius: 6
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, ticks: { callback: v => '₹' + v } },
                    x: { ticks: { maxRotation: 45, maxTicksLimit: 15 } }
                }
            }
        });
    }

    // ── 4. Income vs Expense Comparison ──
    new Chart(document.getElementById('incomeVsExpenseChart'), {
        type: 'bar',
        data: {
            labels: ['Income', 'Expense', 'Savings'],
            datasets: [{
                label: 'Amount (₹)',
                data: [data.totalIncome, data.totalExpense, data.netSavings],
                backgroundColor: [
                    '#10b981',
                    '#ef4444',
                    data.netSavings >= 0 ? '#3b82f6' : '#f59e0b'
                ],
                borderRadius: 8,
                maxBarThickness: 60
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, ticks: { callback: v => '₹' + v } }
            }
        }
    });

    // ── 5. Income Category Pie Chart ──
    if (data.incCatLabels && data.incCatLabels.length > 0) {
        new Chart(document.getElementById('incomePieChart'), {
            type: 'doughnut',
            data: {
                labels: data.incCatLabels,
                datasets: [{
                    data: data.incCatValues,
                    backgroundColor: ['#10b981', '#14b8a6', '#06b6d4', '#3b82f6', '#8b5cf6', '#a855f7', '#d946ef'],
                    borderWidth: 2,
                    borderColor: borderColor
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 16, font: { size: 12 } } }
                }
            }
        });
    }

    // ── 6. Fixed vs Daily Expense Split ──
    if (data.fixedVsDaily && Object.keys(data.fixedVsDaily).length > 0) {
        new Chart(document.getElementById('expenseTypeChart'), {
            type: 'doughnut',
            data: {
                labels: Object.keys(data.fixedVsDaily),
                datasets: [{
                    data: Object.values(data.fixedVsDaily),
                    backgroundColor: ['#6366f1', '#f59e0b'],
                    borderWidth: 2,
                    borderColor: borderColor
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 16, font: { size: 13 } } }
                }
            }
        });
    }
}
