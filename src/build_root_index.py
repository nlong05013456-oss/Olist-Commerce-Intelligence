"""
Script to build root index.html — The main GitHub Pages Landing Page & Portfolio Hub
for Olist Commerce Intelligence.
Clearly separates Power BI Desktop (dashboard/) from Web HTML Dashboard (web_dashboard/).
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

html_landing = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Olist Commerce Intelligence — Data Analytics Case Study</title>
    <!-- Google Fonts & Icons -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #090d16;
            --panel-bg: rgba(22, 30, 46, 0.75);
            --panel-border: rgba(255, 255, 255, 0.08);
            --accent-blue: #38bdf8;
            --accent-indigo: #6366f1;
            --accent-green: #34d399;
            --accent-amber: #fbbf24;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Inter', sans-serif;
        }

        body {
            background-color: var(--bg-dark);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 40px 20px;
            background-image: 
                radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.15) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(56, 189, 248, 0.15) 0px, transparent 50%);
        }

        .container {
            max-width: 1000px;
            width: 100%;
            display: flex;
            flex-direction: column;
            gap: 32px;
        }

        /* Hero Header */
        header {
            text-align: center;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 16px;
            padding: 20px 0;
        }

        .badge {
            background: rgba(99, 102, 241, 0.15);
            border: 1px solid rgba(99, 102, 241, 0.4);
            color: var(--accent-indigo);
            padding: 6px 16px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }

        h1 {
            font-size: 42px;
            font-weight: 800;
            letter-spacing: -0.03em;
            background: linear-gradient(135deg, #ffffff 0%, #94a3b8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            line-height: 1.2;
        }

        p.subtitle {
            font-size: 18px;
            color: var(--text-muted);
            max-width: 700px;
            line-height: 1.6;
        }

        /* Metrics Showcase Bar */
        .metrics-bar {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
        }

        .metric-item {
            background: var(--panel-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--panel-border);
            padding: 20px;
            border-radius: 16px;
            text-align: center;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        .metric-value {
            font-size: 28px;
            font-weight: 700;
            color: var(--accent-blue);
        }

        .metric-label {
            font-size: 13px;
            color: var(--text-muted);
        }

        /* Main Portal Links Grid */
        .portal-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
        }

        .portal-card {
            background: var(--panel-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--panel-border);
            padding: 28px;
            border-radius: 20px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 20px;
            transition: all 0.3s ease;
            text-decoration: none;
            color: inherit;
        }

        .portal-card:hover {
            transform: translateY(-4px);
            border-color: rgba(99, 102, 241, 0.4);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4);
        }

        .portal-icon {
            width: 48px;
            height: 48px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            background: rgba(255, 255, 255, 0.05);
        }

        .portal-content h3 {
            font-size: 18px;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .portal-content p {
            font-size: 14px;
            color: var(--text-muted);
            line-height: 1.5;
        }

        .btn-action {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            background: linear-gradient(135deg, var(--accent-indigo), #4f46e5);
            color: #fff;
            padding: 12px 20px;
            border-radius: 12px;
            font-weight: 600;
            font-size: 14px;
            transition: opacity 0.2s ease;
        }

        .portal-card:hover .btn-action {
            opacity: 0.9;
        }

        /* Footer */
        footer {
            text-align: center;
            font-size: 13px;
            color: var(--text-muted);
            margin-top: 20px;
        }

        footer a {
            color: var(--accent-blue);
            text-decoration: none;
        }
    </style>
</head>
<body>

    <div class="container">
        <!-- Header -->
        <header>
            <span class="badge">Data Analytics Case Study</span>
            <h1>Olist Commerce Intelligence</h1>
            <p class="subtitle">An end-to-end data analytics case study evaluating 96,478 delivered orders and R$ 15.42M in gross revenue across Brazilian e-commerce.</p>
        </header>

        <!-- Key Empirical Metrics -->
        <div class="metrics-bar">
            <div class="metric-item">
                <span class="metric-value">R$ 15.42M</span>
                <span class="metric-label">Gross Revenue (Price + Freight)</span>
            </div>
            <div class="metric-item">
                <span class="metric-value">96,478</span>
                <span class="metric-label">Delivered Orders Analyzed</span>
            </div>
            <div class="metric-item">
                <span class="metric-value">R$ 159.83</span>
                <span class="metric-label">Average Order Value (AOV)</span>
            </div>
            <div class="metric-item">
                <span class="metric-value">97.00%</span>
                <span class="metric-label">Single-Purchase Customer Share</span>
            </div>
        </div>

        <!-- Interactive Portals Grid -->
        <div class="portal-grid">
            <!-- 1. Interactive Web Dashboard -->
            <a href="web_dashboard/index.html" class="portal-card">
                <div class="portal-icon">🌐</div>
                <div class="portal-content">
                    <h3>Interactive Web Dashboard</h3>
                    <p>Explore all 4 dashboard pages (Executive, Customer, Product, Operations) directly in your browser with cyan-emerald interactive visual charts.</p>
                </div>
                <div class="btn-action">
                    Launch Web Dashboard ➔
                </div>
            </a>

            <!-- 2. Power BI Desktop Blueprint -->
            <a href="dashboard/dashboard_guide.md" class="portal-card">
                <div class="portal-icon">📊</div>
                <div class="portal-content">
                    <h3>Power BI Desktop Blueprint</h3>
                    <p>View explicit Power BI Model View relationships, anti-fan-out DAX measures library, and reconciliation test results.</p>
                </div>
                <div class="btn-action">
                    View Power BI Blueprint ➔
                </div>
            </a>

            <!-- 3. Data Quality Audit Report -->
            <a href="reports/data_quality_report.html" class="portal-card">
                <div class="portal-icon">📋</div>
                <div class="portal-content">
                    <h3>Data Quality Audit Report</h3>
                    <p>View the automated HTML Data Quality profiling report detailing completeness, duplicate checks, and timestamp anomalies.</p>
                </div>
                <div class="btn-action">
                    View Quality Audit ➔
                </div>
            </a>

            <!-- 4. Technical Defense Methodology -->
            <a href="docs/analytical_methodology.md" class="portal-card">
                <div class="portal-icon">🛡️</div>
                <div class="portal-content">
                    <h3>Analytical Methodology & Defense</h3>
                    <p>Read the 9-point technical rationale explaining review deduplication, rule-based RFM bins, and anomaly flagging.</p>
                </div>
                <div class="btn-action">
                    Read Defense Guide ➔
                </div>
            </a>
        </div>

        <!-- Footer -->
        <footer>
            Olist Commerce Intelligence Portfolio &copy; 2026 | Built by <a href="https://github.com/nlong05013456-oss/Olist-Commerce-Intelligence">nlong05013456-oss</a>
        </footer>
    </div>

</body>
</html>
"""

with open(BASE_DIR / "index.html", "w", encoding="utf-8") as f:
    f.write(html_landing)

print("Updated root index.html landing page with explicit Power BI vs Web Dashboard separation!")
