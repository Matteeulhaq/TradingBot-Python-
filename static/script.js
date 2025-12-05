// Update server status
async function updateServerStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        const statusDot = document.getElementById('statusDot');
        const statusText = document.getElementById('statusText');
        
        if (data.status === 'healthy') {
            statusDot.className = 'status-dot healthy';
            statusText.textContent = 'Server Online';
        } else {
            statusDot.className = 'status-dot offline';
            statusText.textContent = 'Server Offline';
        }
    } catch (error) {
        const statusDot = document.getElementById('statusDot');
        const statusText = document.getElementById('statusText');
        statusDot.className = 'status-dot offline';
        statusText.textContent = 'Server Offline';
        console.error('Error fetching status:', error);
    }
}

// Update trade count
async function updateTradeCount() {
    try {
        const response = await fetch('/api/trades');
        const data = await response.json();
        const totalTrades = document.getElementById('totalTrades');
        
        if (totalTrades) {
            totalTrades.textContent = data.trades ? data.trades.length : 0;
        }
    } catch (error) {
        console.error('Error fetching trade count:', error);
    }
}

// Handle webhook form submission
async function handleWebhookSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const messageDiv = document.getElementById('message');
    const submitButton = form.querySelector('button[type="submit"]');
    
    // Get form values
    const signal = document.getElementById('signal').value;
    const symbol = document.getElementById('symbol').value;
    const strategyId = document.getElementById('strategy_id').value;
    const price = document.getElementById('price').value;
    
    // Disable submit button
    submitButton.disabled = true;
    submitButton.textContent = 'Sending...';
    
    // Hide previous messages
    messageDiv.classList.remove('show', 'success', 'error');
    
    // Prepare payload
    const payload = {
        signal: signal,
        symbol: symbol,
        exchange: 'BINANCE',
        strategy_id: strategyId
    };
    
    if (price) {
        payload.price = parseFloat(price);
    }
    
    try {
        const response = await fetch('/webhook', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (response.ok && data.status === 'success') {
            messageDiv.textContent = `✅ ${data.message} - Order ID: ${data.order_id}`;
            messageDiv.className = 'message show success';
            
            // Reset form
            form.reset();
            
            // Update trade count
            updateTradeCount();
        } else {
            messageDiv.textContent = `❌ Error: ${data.message || 'Unknown error'}`;
            messageDiv.className = 'message show error';
        }
    } catch (error) {
        messageDiv.textContent = `❌ Network error: ${error.message}`;
        messageDiv.className = 'message show error';
    } finally {
        // Re-enable submit button
        submitButton.disabled = false;
        submitButton.textContent = 'Send Webhook';
    }
}

// Refresh trades (for trades page)
async function refreshTrades() {
    const loading = document.getElementById('loading');
    const tradesContainer = document.getElementById('tradesContainer');
    const tradesTableBody = document.getElementById('tradesTableBody');
    
    if (loading) {
        loading.classList.remove('hidden');
    }
    
    try {
        const response = await fetch('/api/trades');
        const data = await response.json();
        
        if (loading) {
            loading.classList.add('hidden');
        }
        
        if (!data.trades || data.trades.length === 0) {
            if (tradesContainer) {
                tradesContainer.innerHTML = `
                    <div class="empty-state">
                        <p>No trades found. Trades will appear here after webhook executions.</p>
                    </div>
                `;
            }
            return;
        }
        
        // Reverse to show newest first
        const trades = data.trades.reverse();
        
        if (tradesTableBody) {
            tradesTableBody.innerHTML = trades.map(trade => {
                const timestamp = trade.logged_at || trade.get?.('logged_at', 'N/A') || 'N/A';
                const symbol = trade.symbol || 'N/A';
                const signal = (trade.signal || 'N/A').toUpperCase();
                const orderId = trade.orderId || trade.get?.('orderId', 'N/A') || 'N/A';
                const status = trade.status || 'N/A';
                const strategyId = trade.strategy_id || trade.get?.('strategy_id', 'N/A') || 'N/A';
                let price = 'N/A';
                if (trade.fills && trade.fills.length > 0 && trade.fills[0].price) {
                    const priceValue = parseFloat(trade.fills[0].price);
                    price = isNaN(priceValue) ? 'N/A' : priceValue.toFixed(2);
                }
                
                const signalClass = signal.toLowerCase() === 'buy' ? 'signal-buy' : 'signal-sell';
                const statusClass = `status-${status.toLowerCase()}`;
                
                return `
                    <tr>
                        <td>${timestamp}</td>
                        <td>${symbol}</td>
                        <td><span class="signal-badge ${signalClass}">${signal}</span></td>
                        <td class="order-id">${orderId}</td>
                        <td><span class="status-badge ${statusClass}">${status}</span></td>
                        <td>${strategyId}</td>
                        <td>${price}</td>
                    </tr>
                `;
            }).join('');
        }
    } catch (error) {
        console.error('Error fetching trades:', error);
        if (loading) {
            loading.classList.add('hidden');
        }
        if (tradesContainer) {
            tradesContainer.innerHTML = `
                <div class="empty-state">
                    <p>Error loading trades. Please try again.</p>
                </div>
            `;
        }
    }
}

