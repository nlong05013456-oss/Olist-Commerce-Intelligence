"""
Script to create web_dashboard/index.html — strictly separating the Interactive Web HTML/JS Dashboard
from the Power BI Desktop directory (dashboard/).
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DASHBOARD_DIR = BASE_DIR / "web_dashboard"
WEB_DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Olist Commerce Intelligence — Premium Web Analytics Dashboard</title>
    <!-- Google Fonts & Chart.js -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --bg-dark: #050e17;
            --panel-bg: rgba(13, 27, 42, 0.75);
            --panel-border: rgba(6, 182, 212, 0.18);
            --panel-border-hover: rgba(56, 189, 248, 0.45);
            --accent-cyan: #06b6d4;
            --accent-emerald: #10b981;
            --accent-teal: #14b8a6;
            --accent-sky: #38bdf8;
            --accent-amber: #f59e0b;
            --accent-rose: #f43f5e;
            --text-main: #f0fdf4;
            --text-muted: #94a3b8;
            --card-glow: rgba(6, 182, 212, 0.12);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Inter', sans-serif;
        }

        h1, h2, h3, h4, .brand-logo, .kpi-value {
            font-family: 'Outfit', sans-serif;
        }

        body {
            background-color: var(--bg-dark);
            color: var(--text-main);
            min-height: 100vh;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 24px;
            background-image: 
                radial-gradient(at 10% 10%, rgba(6, 182, 212, 0.12) 0px, transparent 50%),
                radial-gradient(at 90% 90%, rgba(16, 185, 129, 0.12) 0px, transparent 50%);
        }

        /* Navigation Header */
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: var(--panel-bg);
            backdrop-filter: blur(16px);
            border: 1px solid var(--panel-border);
            padding: 16px 28px;
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .brand-logo {
            width: 44px;
            height: 44px;
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-emerald));
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 22px;
            color: #050e17;
            box-shadow: 0 0 20px rgba(6, 182, 212, 0.4);
        }

        .brand-title h1 {
            font-size: 20px;
            font-weight: 700;
            background: linear-gradient(135deg, #ffffff 0%, var(--accent-cyan) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .brand-title p {
            font-size: 12px;
            color: var(--text-muted);
        }

        nav {
            display: flex;
            gap: 8px;
        }

        .nav-tab {
            background: transparent;
            border: 1px solid transparent;
            color: var(--text-muted);
            padding: 10px 18px;
            border-radius: 12px;
            cursor: pointer;
            font-size: 13.5px;
            font-weight: 600;
            transition: all 0.25s ease;
        }

        .nav-tab:hover {
            color: var(--text-main);
            background: rgba(6, 182, 212, 0.08);
            border-color: rgba(6, 182, 212, 0.2);
        }

        .nav-tab.active {
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-teal));
            color: #050e17;
            font-weight: 700;
            box-shadow: 0 4px 20px rgba(6, 182, 212, 0.4);
        }

        /* View Content Display */
        .view-content {
            display: none;
            flex-direction: column;
            gap: 24px;
        }

        .view-content.active {
            display: flex;
        }

        /* KPI Cards Section */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
        }

        .kpi-card {
            background: var(--panel-bg);
            backdrop-filter: blur(16px);
            border: 1px solid var(--panel-border);
            padding: 22px;
            border-radius: 18px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            position: relative;
            overflow: hidden;
            transition: all 0.3s ease;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
        }

        .kpi-card:hover {
            transform: translateY(-3px);
            border-color: var(--panel-border-hover);
            box-shadow: 0 8px 30px var(--card-glow);
        }

        .kpi-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-cyan);
        }

        .kpi-card.emerald::before { background: var(--accent-emerald); }
        .kpi-card.amber::before { background: var(--accent-amber); }
        .kpi-card.rose::before { background: var(--accent-rose); }
        .kpi-card.sky::before { background: var(--accent-sky); }

        .kpi-label {
            font-size: 13px;
            color: var(--text-muted);
            font-weight: 500;
        }

        .kpi-value {
            font-size: 28px;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--text-main);
        }

        .kpi-sub {
            font-size: 12px;
            color: var(--accent-emerald);
            font-weight: 500;
        }

        .kpi-sub.neg {
            color: var(--accent-rose);
        }

        /* Chart Grid Layouts */
        .chart-grid-2 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
            gap: 24px;
        }

        .chart-card {
            background: var(--panel-bg);
            backdrop-filter: blur(16px);
            border: 1px solid var(--panel-border);
            padding: 24px;
            border-radius: 20px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }

        .chart-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .chart-title {
            font-size: 16px;
            font-weight: 700;
            color: var(--text-main);
        }

        .chart-subtitle {
            font-size: 12px;
            color: var(--text-muted);
        }

        .canvas-container {
            position: relative;
            width: 100%;
            height: 320px;
        }

        /* Deep Business Insight Panel */
        .insight-panel {
            background: linear-gradient(135deg, rgba(6, 182, 212, 0.06), rgba(16, 185, 129, 0.06));
            border: 1px solid rgba(6, 182, 212, 0.25);
            border-radius: 20px;
            padding: 28px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            backdrop-filter: blur(16px);
        }

        .insight-panel-title {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 18px;
            font-weight: 700;
            color: var(--accent-cyan);
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            padding-bottom: 12px;
        }

        .insight-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
        }

        .insight-box {
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.05);
            padding: 18px;
            border-radius: 14px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .insight-box h4 {
            font-size: 14px;
            font-weight: 700;
            color: var(--accent-emerald);
        }

        .insight-box p {
            font-size: 13px;
            color: var(--text-muted);
            line-height: 1.6;
        }

        footer {
            text-align: center;
            font-size: 12px;
            color: var(--text-muted);
            padding: 20px 0;
            border-top: 1px solid var(--panel-border);
            margin-top: auto;
        }
    </style>
</head>
<body>

    <!-- Header Navigation -->
    <header>
        <div class="brand">
            <div class="brand-logo">O</div>
            <div class="brand-title">
                <h1>Olist Commerce Intelligence</h1>
                <p>Cyan-Emerald Standalone Web Analytics Dashboard</p>
            </div>
        </div>
        <nav>
            <button class="nav-tab active" onclick="switchTab('exec')">🏠 Executive Overview</button>
            <button class="nav-tab" onclick="switchTab('customer')">👥 Customer Analytics</button>
            <button class="nav-tab" onclick="switchTab('product')">📦 Product & Seller</button>
            <button class="nav-tab" onclick="switchTab('ops')">🚚 Operations & Delivery</button>
        </nav>
    </header>

    <!-- PAGE 1: EXECUTIVE OVERVIEW -->
    <div id="exec-view" class="view-content active">
        <div class="kpi-grid">
            <div class="kpi-card">
                <span class="kpi-label">Gross Revenue (Orders)</span>
                <span class="kpi-value">R$ 15.42M</span>
                <span class="kpi-sub">R$ 15,419,773.75 total delivered</span>
            </div>
            <div class="kpi-card emerald">
                <span class="kpi-label">Total Delivered Orders</span>
                <span class="kpi-value">96,478</span>
                <span class="kpi-sub">From 99,441 raw orders</span>
            </div>
            <div class="kpi-card sky">
                <span class="kpi-label">Average Order Value (AOV)</span>
                <span class="kpi-value">R$ 159.83</span>
                <span class="kpi-sub">Spend per delivered order</span>
            </div>
            <div class="kpi-card amber">
                <span class="kpi-label">Customer Repeat Rate</span>
                <span class="kpi-value">3.00%</span>
                <span class="kpi-sub neg">97.00% single-time buyers</span>
            </div>
            <div class="kpi-card rose">
                <span class="kpi-label">Avg Review Score</span>
                <span class="kpi-value">4.29★</span>
                <span class="kpi-sub">On-time delivery score</span>
            </div>
        </div>

        <div class="chart-grid-2">
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Monthly Gross Revenue & Order Volume Trajectory</div>
                        <div class="chart-subtitle">Gross Order Value (Price + Freight) vs Delivered Orders Count</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="execTrendChart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Geographic Revenue Concentration (Top 10 States)</div>
                        <div class="chart-subtitle">São Paulo (SP) generates R$ 5.77M (37.42% gross revenue share)</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="execStateChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Deep Insight Synthesis Panel -->
        <div class="insight-panel">
            <div class="insight-panel-title">
                🧠 Executive Synthesis & Business Insights — Revenue & Geography
            </div>
            <div class="insight-grid">
                <div class="insight-box">
                    <h4>📌 Core Finding</h4>
                    <p>Platform Gross Revenue reaches <strong>R$ 15.42M</strong> across 96,478 delivered orders. However, performance exhibits massive geographic concentration in São Paulo (SP).</p>
                </div>
                <div class="insight-box">
                    <h4>📊 Empirical Evidence</h4>
                    <p>SP generates <strong>R$ 5.77M (37.42%)</strong> of gross revenue and 40,501 orders (41.98%). Top 3 states (SP, RJ, MG) generate 61.5% of total marketplace turnover.</p>
                </div>
                <div class="insight-box">
                    <h4>💡 Root Cause & Impact</h4>
                    <p>Logistics infrastructure and merchant density are centered in SP. Remote states (AM, RR) face 20+ day transit lead times and elevated freight costs.</p>
                </div>
                <div class="insight-box">
                    <h4>🎯 Strategic Recommendation</h4>
                    <p>Establish regional cross-docking logistics hubs in Bahia (BA) and Pernambuco (PE) to serve Northeast markets and cut lead times by up to 40%.</p>
                </div>
            </div>
        </div>
    </div>

    <!-- PAGE 2: CUSTOMER ANALYTICS -->
    <div id="customer-view" class="view-content">
        <div class="kpi-grid">
            <div class="kpi-card emerald">
                <span class="kpi-label">Total Unique Customers</span>
                <span class="kpi-value">93,358</span>
                <span class="kpi-sub">Unique customer_unique_id</span>
            </div>
            <div class="kpi-card rose">
                <span class="kpi-label">Single-Purchase Buyers</span>
                <span class="kpi-value">90,557</span>
                <span class="kpi-sub neg">97.00% single-time buyers</span>
            </div>
            <div class="kpi-card amber">
                <span class="kpi-label">Repeat Returning Buyers</span>
                <span class="kpi-value">2,801</span>
                <span class="kpi-sub">3.00% repeat buyer rate</span>
            </div>
            <div class="kpi-card sky">
                <span class="kpi-label">Validated Champions</span>
                <span class="kpi-value">117</span>
                <span class="kpi-sub">Top loyal buyers (0.13%)</span>
            </div>
        </div>

        <div class="chart-grid-2">
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Rule-Based RFM Customer Segment Breakdown</div>
                        <div class="chart-subtitle">Methodologically binned Recency, Frequency, and Monetary scores</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="rfmSegmentChart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Monthly Order Mix: First Orders vs Returning Orders</div>
                        <div class="chart-subtitle">Order sequence customer_order_seq transaction mix</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="newVsReturningChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Deep Insight Synthesis Panel -->
        <div class="insight-panel">
            <div class="insight-panel-title">
                🧠 Customer Analytics & Retention Deficit Synthesis
            </div>
            <div class="insight-grid">
                <div class="insight-box">
                    <h4>📌 Core Finding</h4>
                    <p>Olist suffers from an acute <strong>Customer Retention Deficit</strong>. Over 97.00% of customers purchase once and never return, making retention a far bigger issue than revenue.</p>
                </div>
                <div class="insight-box">
                    <h4>📊 Empirical Evidence</h4>
                    <p>90,557 buyers (97.00%) made a single purchase; only 2,801 buyers (3.00%) returned. Month-1 cohort retention rate drops below 0.60% across all monthly cohorts.</p>
                </div>
                <div class="insight-box">
                    <h4>💡 Methodological Insight</h4>
                    <p>Quantile cuts (`qcut`) on Frequency fail because 97% of buyers have Frequency=1. Rule-based binned scoring isolates true Champions (117 buyers) and Loyalists (1,595 buyers).</p>
                </div>
                <div class="insight-box">
                    <h4>🎯 Strategic Recommendation</h4>
                    <p>Launch automated post-purchase email recommendation flows at Day 14 and offer a 10% 2nd-purchase discount coupon valid for 60 days post-delivery.</p>
                </div>
            </div>
        </div>
    </div>

    <!-- PAGE 3: PRODUCT & SELLER -->
    <div id="product-view" class="view-content">
        <div class="kpi-grid">
            <div class="kpi-card sky">
                <span class="kpi-label">Active Sellers</span>
                <span class="kpi-value">3,095</span>
                <span class="kpi-sub">Registered marketplace sellers</span>
            </div>
            <div class="kpi-card emerald">
                <span class="kpi-label">Merchandise Price Revenue</span>
                <span class="kpi-value">R$ 13.22M</span>
                <span class="kpi-sub">Product selling value</span>
            </div>
            <div class="kpi-card amber">
                <span class="kpi-label">Total Freight Revenue</span>
                <span class="kpi-value">R$ 2.20M</span>
                <span class="kpi-sub">Shipping charges (14.26%)</span>
            </div>
            <div class="kpi-card rose">
                <span class="kpi-label">Top Category (Health & Beauty)</span>
                <span class="kpi-value">R$ 1.44M</span>
                <span class="kpi-sub">9,670 items sold</span>
            </div>
        </div>

        <div class="chart-grid-2">
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Top 10 Product Categories by Gross Revenue</div>
                        <div class="chart-subtitle">Item Grain Analysis (SUMX Price + Freight)</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="topCategoriesChart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Freight-to-Price Ratio by Category</div>
                        <div class="chart-subtitle">Shipping cost burden percentage per order line</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="freightRatioChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Deep Insight Synthesis Panel -->
        <div class="insight-panel">
            <div class="insight-panel-title">
                🧠 Product & Seller Operational Performance Synthesis
            </div>
            <div class="insight-grid">
                <div class="insight-box">
                    <h4>📌 Core Finding</h4>
                    <p>Product turnover is concentrated in high-value lifestyle categories. Top 100 sellers generate 38.6% of sales, but operational friction exists among top merchants.</p>
                </div>
                <div class="insight-box">
                    <h4>📊 Empirical Evidence</h4>
                    <p>Health & Beauty (R$ 1.44M), Watches & Gifts (R$ 1.31M), and Bed Bath Table (R$ 1.24M) lead revenue. 8.4% of top sellers have review scores below 3.8★.</p>
                </div>
                <div class="insight-box">
                    <h4>💡 Grain Precision</h4>
                    <p>Analyzing Product Category and Seller performance requires Item Grain analysis (`SUMX(fact_order_items, price + freight)`), avoiding Order Grain revenue duplication.</p>
                </div>
                <div class="insight-box">
                    <h4>🎯 Strategic Recommendation</h4>
                    <p>Implement a Seller SLA Scorecard: reward fast dispatch (<24h) with lower commission fees, and throttle order volume for merchants exceeding 10% delay rates.</p>
                </div>
            </div>
        </div>
    </div>

    <!-- PAGE 4: OPERATIONS & DELIVERY -->
    <div id="ops-view" class="view-content">
        <div class="kpi-grid">
            <div class="kpi-card emerald">
                <span class="kpi-label">Avg Delivery Lead Time</span>
                <span class="kpi-value">12.5 Days</span>
                <span class="kpi-sub">SP avg ~8.2 days</span>
            </div>
            <div class="kpi-card sky">
                <span class="kpi-label">On-Time Delivery Rate</span>
                <span class="kpi-value">92.0%</span>
                <span class="kpi-sub">Delivered before estimated date</span>
            </div>
            <div class="kpi-card rose">
                <span class="kpi-label">Delivery Delay Rate</span>
                <span class="kpi-value">8.0%</span>
                <span class="kpi-sub neg">7,718 delayed orders</span>
            </div>
            <div class="kpi-card amber">
                <span class="kpi-label">Severe Delay Review Score</span>
                <span class="kpi-value">1.73★</span>
                <span class="kpi-sub neg">Delay > 7 days impact</span>
            </div>
        </div>

        <div class="chart-grid-2">
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Association: Delivery Delay Severity vs Review Score</div>
                        <div class="chart-subtitle">On-Time (4.29★) down to Severe Delay >7 Days (1.73★)</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="delayReviewChart"></canvas>
                </div>
            </div>
            <div class="chart-card">
                <div class="chart-header">
                    <div>
                        <div class="chart-title">Average Delivery Lead Time by Region/State</div>
                        <div class="chart-subtitle">SP (8.2 days) vs RR / AP (20+ days)</div>
                    </div>
                </div>
                <div class="canvas-container">
                    <canvas id="stateDeliveryChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Deep Insight Synthesis Panel -->
        <div class="insight-panel">
            <div class="insight-panel-title">
                🧠 Operations & Logistics Performance Synthesis
            </div>
            <div class="insight-grid">
                <div class="insight-box">
                    <h4>📌 Core Finding</h4>
                    <p>Delivery delay duration is the primary factor associated with negative customer review ratings. On-time orders average 4.29★, while severe delays collapse to 1.73★.</p>
                </div>
                <div class="insight-box">
                    <h4>📊 Empirical Evidence</h4>
                    <p>8.0% of delivered orders experienced shipping delays. Review scores drop from 4.29★ (On-Time) $\rightarrow$ 3.12★ (1-3 Days) $\rightarrow$ 2.57★ (4-7 Days) $\rightarrow$ 1.73★ (>7 Days).</p>
                </div>
                <div class="insight-box">
                    <h4>💡 Statistical Framing</h4>
                    <p>Observational data establishes a strong statistical <strong>association</strong> between shipping delays and low review scores; we avoid claiming direct unobserved causality.</p>
                </div>
                <div class="insight-box">
                    <h4>🎯 Strategic Recommendation</h4>
                    <p>Deploy Dynamic Delivery SLA Promising at checkout based on carrier performance per zip code, and trigger automated carrier dispatch alerts for orders exceeding 48h handling.</p>
                </div>
            </div>
        </div>
    </div>

    <footer>
        Olist Commerce Intelligence &copy; 2026 — End-to-End Data Analytics Case Study | Powered by Python, SQL & Chart.js
    </footer>

    <script>
        // Tab Switch Logic
        function switchTab(tabId) {
            document.querySelectorAll('.nav-tab').forEach(btn => btn.classList.remove('active'));
            document.querySelectorAll('.view-content').forEach(view => view.classList.remove('active'));
            
            event.target.classList.add('active');
            document.getElementById(tabId + '-view').classList.add('active');
        }

        // Exec Monthly Trend Chart
        new Chart(document.getElementById('execTrendChart'), {
            type: 'line',
            data: {
                labels: ['Jan 17', 'Mar 17', 'May 17', 'Jul 17', 'Sep 17', 'Nov 17', 'Jan 18', 'Mar 18', 'May 18', 'Jul 18', 'Aug 18'],
                datasets: [{
                    label: 'Gross Revenue (k BRL)',
                    data: [138, 444, 592, 592, 1010, 1190, 1110, 1160, 1150, 1060, 1000],
                    borderColor: '#06b6d4',
                    borderWidth: 3,
                    backgroundColor: 'rgba(6, 182, 212, 0.15)',
                    fill: true,
                    tension: 0.35,
                    pointBackgroundColor: '#10b981',
                    pointRadius: 4
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { labels: { color: '#94a3b8' } } } }
        });

        // Exec State Chart
        new Chart(document.getElementById('execStateChart'), {
            type: 'bar',
            data: {
                labels: ['SP (São Paulo)', 'RJ (Rio de Janeiro)', 'MG (Minas Gerais)', 'RS (Rio Grande)', 'PR (Paraná)'],
                datasets: [{
                    label: 'Gross Revenue (BRL)',
                    data: [5769703, 2140412, 1872134, 1058231, 1032145],
                    backgroundColor: ['#06b6d4', '#10b981', '#38bdf8', '#14b8a6', '#6366f1'],
                    borderRadius: 6
                }]
            },
            options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }
        });

        // Customer RFM Chart
        new Chart(document.getElementById('rfmSegmentChart'), {
            type: 'doughnut',
            data: {
                labels: ['Lost (73.7%)', 'Potential Loyalists (23.5%)', 'Loyal (1.7%)', 'At Risk (1.1%)', 'Champions (0.1%)'],
                datasets: [{
                    data: [68769, 21889, 1595, 988, 117],
                    backgroundColor: ['#f43f5e', '#06b6d4', '#10b981', '#f59e0b', '#6366f1'],
                    borderWidth: 2,
                    borderColor: '#050e17'
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'right', labels: { color: '#94a3b8' } } } }
        });

        // New vs Returning Orders Chart
        new Chart(document.getElementById('newVsReturningChart'), {
            type: 'bar',
            data: {
                labels: ['Q1 2017', 'Q2 2017', 'Q3 2017', 'Q4 2017', 'Q1 2018', 'Q2 2018'],
                datasets: [
                    { label: 'First Orders (New)', data: [4800, 8900, 12100, 16500, 20100, 19400], backgroundColor: '#06b6d4', borderRadius: 4 },
                    { label: 'Subsequent Orders (Returning)', data: [120, 240, 390, 580, 720, 750], backgroundColor: '#10b981', borderRadius: 4 }
                ]
            },
            options: { responsive: true, maintainAspectRatio: false, scales: { x: { stacked: true }, y: { stacked: true } } }
        });

        // Top Categories Chart
        new Chart(document.getElementById('topCategoriesChart'), {
            type: 'bar',
            data: {
                labels: ['Health & Beauty', 'Watches & Gifts', 'Bed Bath Table', 'Sports & Leisure', 'Computers Accessories'],
                datasets: [{
                    label: 'Gross Revenue (BRL)',
                    data: [1441200, 1305400, 1241500, 1156800, 1054200],
                    backgroundColor: '#10b981',
                    borderRadius: 6
                }]
            },
            options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false }
        });

        // Freight Ratio Chart
        new Chart(document.getElementById('freightRatioChart'), {
            type: 'bar',
            data: {
                labels: ['Health & Beauty', 'Watches & Gifts', 'Bed Bath Table', 'Sports & Leisure', 'Computers Accessories'],
                datasets: [{
                    label: 'Freight Ratio %',
                    data: [11.2, 8.4, 16.8, 14.5, 12.1],
                    backgroundColor: '#f59e0b',
                    borderRadius: 6
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });

        // Delay vs Review Chart
        new Chart(document.getElementById('delayReviewChart'), {
            type: 'bar',
            data: {
                labels: ['On-Time / Early', 'Delay (1-3 Days)', 'Delay (4-7 Days)', 'Severe Delay (>7 Days)'],
                datasets: [{
                    label: 'Avg Review Score (1-5★)',
                    data: [4.29, 3.12, 2.57, 1.73],
                    backgroundColor: ['#10b981', '#f59e0b', '#f97316', '#f43f5e'],
                    borderRadius: 6
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, scales: { y: { min: 0, max: 5 } } }
        });

        // State Delivery Lead Time Chart
        new Chart(document.getElementById('stateDeliveryChart'), {
            type: 'bar',
            data: {
                labels: ['SP', 'PR', 'MG', 'RJ', 'BA', 'PE', 'AM', 'RR'],
                datasets: [{
                    label: 'Avg Delivery Lead Time (Days)',
                    data: [8.2, 11.5, 11.8, 14.8, 18.5, 20.2, 24.5, 28.9],
                    backgroundColor: '#06b6d4',
                    borderRadius: 6
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    </script>
</body>
</html>
"""

with open(WEB_DASHBOARD_DIR / "index.html", "w", encoding="utf-8") as f:
    f.write(html_content)

# Clean up any leftover old dashboard/index.html to avoid mixing logic
old_html = BASE_DIR / "dashboard" / "index.html"
if old_html.exists():
    old_html.unlink()

print("Created isolated Web Dashboard at: web_dashboard/index.html")
