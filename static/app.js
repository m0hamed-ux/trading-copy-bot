// static/app.js

document.addEventListener('DOMContentLoaded', () => {
    // Initial fetch
    fetchAnalytics();
    fetchLogs();
    fetchTrades();
    fetchStatus();

    // Poll every 5 seconds
    setInterval(() => {
        fetchAnalytics();
        fetchLogs();
        fetchTrades();
        fetchStatus();
    }, 5000);
});

async function fetchStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        const badge = document.getElementById('botStatusBadge');
        if (data.bot_running) {
            badge.className = 'badge bg-success fs-6 p-2';
            badge.innerText = 'Status: Active';
        } else {
            badge.className = 'badge bg-warning text-dark fs-6 p-2';
            badge.innerText = 'Status: Stopped / Init';
        }
    } catch (e) {
        console.error('Error fetching status:', e);
        const badge = document.getElementById('botStatusBadge');
        badge.className = 'badge bg-danger fs-6 p-2';
        badge.innerText = 'Status: Disconnected';
    }
}

async function fetchAnalytics() {
    try {
        const response = await fetch('/api/analytics');
        const data = await response.json();

        document.getElementById('totalTrades').innerText = data.total_trades;
        document.getElementById('winRate').innerText = `${data.win_rate}%`;
        document.getElementById('totalProfit').innerText = `$${data.total_profit}`;

        if (data.total_profit > 0) {
            document.getElementById('totalProfit').classList.add('text-success');
            document.getElementById('totalProfit').classList.remove('text-danger');
        } else if (data.total_profit < 0) {
            document.getElementById('totalProfit').classList.add('text-danger');
            document.getElementById('totalProfit').classList.remove('text-success');
        }

        document.getElementById('openTrades').innerText = data.open_trades;

    } catch (e) {
        console.error('Error fetching analytics:', e);
    }
}

async function fetchLogs() {
    try {
        const response = await fetch('/api/logs');
        const data = await response.json();
        const logConsole = document.getElementById('logConsole');

        logConsole.innerHTML = '';

        // Data comes ordered DESC, so we iterate in reverse to show oldest at top
        for (let i = data.length - 1; i >= 0; i--) {
            const log = data[i];
            const line = document.createElement('div');
            line.innerHTML = `<span class="text-secondary">[${log.timestamp}]</span> <span class="log-${log.level}">[${log.level}]</span> ${log.message}`;
            logConsole.appendChild(line);
        }

        // Auto-scroll to bottom
        logConsole.scrollTop = logConsole.scrollHeight;

    } catch (e) {
        console.error('Error fetching logs:', e);
    }
}

async function fetchTrades() {
    try {
        const response = await fetch('/api/trades');
        const data = await response.json();
        const tbody = document.getElementById('tradesTableBody');

        tbody.innerHTML = '';

        data.forEach(trade => {
            const tr = document.createElement('tr');

            // Format status badge
            let statusBadge = `<span class="badge bg-secondary">${trade.status}</span>`;
            if (trade.status === 'OPEN') statusBadge = `<span class="badge bg-primary">OPEN</span>`;
            if (trade.status === 'CLOSED') statusBadge = `<span class="badge bg-dark border border-secondary">CLOSED</span>`;
            if (trade.status === 'ERROR') statusBadge = `<span class="badge bg-danger">ERROR</span>`;

            // Format profit
            let profitClass = '';
            if (trade.profit > 0) profitClass = 'text-success fw-bold';
            if (trade.profit < 0) profitClass = 'text-danger';

            tr.innerHTML = `
                <td>${trade.timestamp.split(' ')[1]}</td>
                <td class="fw-bold">${trade.symbol}</td>
                <td>${trade.action}</td>
                <td>${trade.entry_price}</td>
                <td>${statusBadge}</td>
                <td class="${profitClass}">${trade.profit !== 0 ? '$' + trade.profit : '-'}</td>
            `;
            tbody.appendChild(tr);
        });

    } catch (e) {
        console.error('Error fetching trades:', e);
    }
}