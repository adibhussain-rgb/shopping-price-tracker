function rupees(value) {
    return value === null || value === undefined ? "Not available" : "₹" + value;
}

async function loadProductDetail() {
    const productResponse = await fetch(`/api/products/${PRODUCT_ID}/`);
    const product = await productResponse.json();
    document.getElementById("product-name").textContent = product.name;

    const historyResponse = await fetch(`/api/products/${PRODUCT_ID}/history/`);
    const data = await historyResponse.json();

    document.getElementById("current-price").textContent = rupees(data.current_price);
    document.getElementById("lowest-price").textContent = rupees(data.lowest_price);
    document.getElementById("highest-price").textContent = rupees(data.highest_price);

    const change = data.price_change;
    document.getElementById("price-change").textContent =
        change === null ? "Not enough data yet" : (change > 0 ? "+" : "") + "₹" + change;

    drawChart(data.history);

    const comparisonResponse = await fetch(`/api/products/${PRODUCT_ID}/comparison/`);
    const comparisonData = await comparisonResponse.json();
    renderComparison(comparisonData.comparison);
}

function drawChart(history) {
    history = history.filter(record => record.price !== null);
    const labels = history.map(record => new Date(record.collected_at).toLocaleString());
    const prices = history.map(record => record.price);

    const ctx = document.getElementById("price-chart").getContext("2d");
    new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Price (₹)",
                data: prices,
                borderColor: "blue",
                fill: false,
            }],
        },
    });
}

function renderComparison(comparison) {
    const tbody = document.getElementById("comparison-body");
    tbody.innerHTML = "";

    if (comparison.length === 0) {
        tbody.innerHTML = "<tr><td colspan='3'>No prices collected yet</td></tr>";
        return;
    }

    const lowest = Math.min(...comparison.map(c => c.price));

    comparison.forEach(entry => {
        const isBest = entry.price === lowest;
        const difference = Math.round((entry.price - lowest) * 100) / 100;
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${entry.store}</td>
            <td>₹${entry.price} ${isBest ? "← Best Price" : ""}</td>
            <td>${isBest ? "-" : "+₹" + difference + " more"}</td>
        `;
        tbody.appendChild(row);
    });
}

loadProductDetail();