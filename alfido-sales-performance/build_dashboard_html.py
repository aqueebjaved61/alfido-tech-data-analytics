"""Build a self-contained interactive HTML Sales Dashboard from outputs/task2_summary.json."""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
SUMMARY_PATH = BASE_DIR / "outputs" / "task2_summary.json"
HTML_PATH = BASE_DIR / "Alfido_Sales_Dashboard.html"


def build_dashboard():
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    payload_json = json.dumps(data)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alfido Tech — Superstore Sales Performance Dashboard</title>
  <style>
    :root {{
      --navy: #1B365D;
      --sky: #2563EB;
      --teal: #0D9488;
      --amber: #D97706;
      --coral: #DC2626;
      --bg: #F1F5F9;
      --card: #FFFFFF;
      --border: #E2E8F0;
      --text: #0F172A;
      --muted: #64748B;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.45; }}
    .header {{ background: var(--navy); color: #fff; padding: 20px 28px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px; }}
    .header h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.2px; }}
    .header p {{ font-size: 12.5px; color: #CBD5E1; margin-top: 2px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
    .filter-group {{ display: flex; flex-direction: column; gap: 3px; }}
    .filter-group label {{ font-size: 10.5px; font-weight: 600; color: #93C5FD; text-transform: uppercase; letter-spacing: 0.4px; }}
    select {{ padding: 6px 10px; border-radius: 6px; border: 1px solid #334155; background: #0F2547; color: #fff; font-size: 12.5px; cursor: pointer; }}
    .container {{ max-width: 1320px; margin: 20px auto; padding: 0 20px 36px; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin-bottom: 18px; }}
    .kpi-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 15px 18px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); border-top: 3px solid var(--navy); }}
    .kpi-card.sky {{ border-top-color: var(--sky); }}
    .kpi-card.teal {{ border-top-color: var(--teal); }}
    .kpi-card.amber {{ border-top-color: var(--amber); }}
    .kpi-label {{ font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }}
    .kpi-value {{ font-size: 26px; font-weight: 800; color: var(--text); margin: 4px 0; }}
    .kpi-sub {{ font-size: 12px; color: var(--teal); font-weight: 500; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; margin-bottom: 16px; }}
    .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); }}
    .panel h2 {{ font-size: 14px; font-weight: 700; color: var(--navy); margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }}
    .panel h2 span {{ font-size: 11px; color: var(--muted); font-weight: 500; }}
    .bar-row {{ display: grid; grid-template-columns: 130px 1fr 115px; align-items: center; gap: 10px; margin-bottom: 9px; font-size: 12.5px; }}
    .bar-label {{ font-weight: 600; color: #1E293B; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .bar-track {{ background: #E2E8F0; border-radius: 6px; height: 14px; overflow: hidden; }}
    .bar-fill {{ height: 100%; border-radius: 6px; transition: width 0.25s ease; }}
    .bar-val {{ text-align: right; font-variant-numeric: tabular-nums; color: #334155; font-size: 12px; font-weight: 600; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th {{ text-align: left; background: #F8FAFC; color: var(--navy); font-weight: 700; padding: 8px 10px; border-bottom: 2px solid var(--border); }}
    td {{ padding: 7px 10px; border-bottom: 1px solid #F1F5F9; }}
    tr:hover td {{ background: #F8FAFC; }}
    .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 10.5px; font-weight: 600; background: #EFF6FF; color: var(--sky); }}
    .note {{ background: #FFFBEB; border: 1px solid #FDE68A; color: #92400E; padding: 10px 14px; border-radius: 8px; font-size: 12px; margin-top: 8px; }}
    .svg-wrap {{ width: 100%; overflow-x: auto; }}
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h1>Alfido Tech — Superstore Sales Performance Dashboard</h1>
      <p>Interactive Task 2 Explorer | 2015–2018 Clean Dataset (9,799 Line Items, 4,922 Orders)</p>
    </div>
    <div class="filters">
      <div class="filter-group">
        <label for="fYear">Year</label>
        <select id="fYear"><option value="ALL">All Years (2015–2018)</option></select>
      </div>
      <div class="filter-group">
        <label for="fRegion">Region</label>
        <select id="fRegion"><option value="ALL">All Regions</option></select>
      </div>
      <div class="filter-group">
        <label for="fCategory">Category</label>
        <select id="fCategory"><option value="ALL">All Categories</option></select>
      </div>
      <div class="filter-group">
        <label for="fSegment">Segment</label>
        <select id="fSegment"><option value="ALL">All Segments</option></select>
      </div>
    </div>
  </div>

  <div class="container">
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Filtered Revenue</div>
        <div class="kpi-value" id="kpiRev">—</div>
        <div class="kpi-sub" id="kpiRevSub">—</div>
      </div>
      <div class="kpi-card sky">
        <div class="kpi-label">Line Items &amp; Share</div>
        <div class="kpi-value" id="kpiItems">—</div>
        <div class="kpi-sub" id="kpiItemsSub">—</div>
      </div>
      <div class="kpi-card teal">
        <div class="kpi-label">Mean Line Value</div>
        <div class="kpi-value" id="kpiLine">—</div>
        <div class="kpi-sub">Global Order AOV: $<span id="kpiGlobalAov">—</span></div>
      </div>
      <div class="kpi-card amber">
        <div class="kpi-label">Seasonality &amp; Pareto</div>
        <div class="kpi-value" id="kpiSeason">—</div>
        <div class="kpi-sub" id="kpiPareto">—</div>
      </div>
    </div>

    <div class="grid-2">
      <div class="panel">
        <h2>Regional Revenue Breakdown <span>Filtered live</span></h2>
        <div id="regionBars"></div>
      </div>
      <div class="panel">
        <h2>Category Revenue Breakdown <span>Filtered live</span></h2>
        <div id="categoryBars"></div>
      </div>
    </div>

    <div class="grid-2">
      <div class="panel">
        <h2>Monthly Seasonality (4-Year Pattern) <span>Sep–Dec = 51.8% of Sales</span></h2>
        <div class="svg-wrap" id="seasonSvg"></div>
      </div>
      <div class="panel">
        <h2>Segment Performance <span>Filtered live</span></h2>
        <div id="segmentBars"></div>
        <div class="note">
          <strong>KPI Availability Notice:</strong> <code>superstore_final_dataset.csv</code> does not include
          <em>Profit</em>, <em>COGS</em>, <em>Discount</em>, or <em>Web Conversion</em> columns. Use global AOV ($459.48),
          repeat buyer share (98.36%), and shipping lead time (3.96 days) alongside revenue tracking.
        </div>
      </div>
    </div>

    <div class="grid-2">
      <div class="panel">
        <h2>Top 10 Best-Performing SKUs <span>All-Time Clean Revenue</span></h2>
        <table>
          <thead><tr><th>SKU / Product</th><th>Category</th><th class="num">Orders</th><th class="num">Revenue</th></tr></thead>
          <tbody id="topProductsBody"></tbody>
        </table>
      </div>
      <div class="panel">
        <h2>Top 10 States by Revenue <span>CA + NY + TX = 40.7%</span></h2>
        <table>
          <thead><tr><th>State</th><th>Region</th><th class="num">Orders</th><th class="num">Revenue</th></tr></thead>
          <tbody id="topStatesBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const DATA = {payload_json};
    const CUBE = DATA.region_category_cube;
    const TOTAL_ALL = DATA.dataset.total_revenue;

    const fmtUSD = v => "$" + Number(v).toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
    const fmtK = v => "$" + (v / 1000).toLocaleString("en-US", {{ minimumFractionDigits: 1, maximumFractionDigits: 1 }}) + "K";

    const fYear = document.getElementById("fYear");
    const fRegion = document.getElementById("fRegion");
    const fCategory = document.getElementById("fCategory");
    const fSegment = document.getElementById("fSegment");

    [...new Set(CUBE.map(d => d.Year))].sort().forEach(y => fYear.add(new Option(y, y)));
    [...new Set(CUBE.map(d => d.Region))].sort().forEach(r => fRegion.add(new Option(r, r)));
    [...new Set(CUBE.map(d => d.Category))].sort().forEach(c => fCategory.add(new Option(c, c)));
    [...new Set(CUBE.map(d => d.Segment))].sort().forEach(s => fSegment.add(new Option(s, s)));

    function renderBars(elId, groups, colorMap) {{
      const el = document.getElementById(elId);
      const entries = Object.entries(groups).sort((a, b) => b[1] - a[1]);
      const maxVal = entries.length ? entries[0][1] : 1;
      const sumVal = entries.reduce((acc, x) => acc + x[1], 0) || 1;
      el.innerHTML = entries.map(([name, val], idx) => {{
        const w = Math.max(2, (val / maxVal) * 100);
        const pct = (val / sumVal * 100).toFixed(1);
        const col = colorMap[name] || ["#1B365D", "#2563EB", "#0D9488", "#D97706"][idx % 4];
        return `<div class="bar-row">
          <div class="bar-label">${{name}}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${{w}}%;background:${{col}}"></div></div>
          <div class="bar-val">${{fmtK(val)}} (${{pct}}%)</div>
        </div>`;
      }}).join("") || "<p style='color:#64748B;font-size:12px;'>No matching records.</p>";
    }}

    function renderSeasonSvg() {{
      const rows = DATA.monthly_seasonality;
      const w = 540, h = 210, padL = 42, padR = 12, padT = 18, padB = 28;
      const maxV = Math.max(...rows.map(r => r.revenue));
      const bw = (w - padL - padR) / rows.length;
      const bars = rows.map((r, i) => {{
        const bh = ((r.revenue / maxV) * (h - padT - padB));
        const x = padL + i * bw + 4;
        const y = h - padB - bh;
        const fill = [9, 11, 12].includes(r.month) ? "#DC2626" : (r.month === 10 ? "#D97706" : "#0D9488");
        return `<rect x="${{x.toFixed(1)}}" y="${{y.toFixed(1)}}" width="${{(bw - 8).toFixed(1)}}" height="${{bh.toFixed(1)}}" rx="3" fill="${{fill}}">
          <title>${{r.month_name}}: ${{fmtUSD(r.revenue)}} (${{r.orders}} orders)</title>
        </rect>
        <text x="${{(x + (bw - 8)/2).toFixed(1)}}" y="${{h - 10}}" font-size="10" text-anchor="middle" fill="#475569">${{r.month_name}}</text>`;
      }}).join("");
      document.getElementById("seasonSvg").innerHTML = `<svg viewBox="0 0 ${{w}} ${{h}}" width="100%" height="${{h}}">${{bars}}</svg>`;
    }}

    function update() {{
      const y = fYear.value, reg = fRegion.value, cat = fCategory.value, seg = fSegment.value;
      const filtered = CUBE.filter(d =>
        (y === "ALL" || String(d.Year) === y) &&
        (reg === "ALL" || d.Region === reg) &&
        (cat === "ALL" || d.Category === cat) &&
        (seg === "ALL" || d.Segment === seg)
      );
      const rev = filtered.reduce((a, d) => a + d.Revenue, 0);
      const items = filtered.reduce((a, d) => a + d.Line_Items, 0);

      document.getElementById("kpiRev").textContent = rev >= 1e6 ? "$" + (rev/1e6).toFixed(2) + "M" : fmtK(rev);
      document.getElementById("kpiRevSub").textContent = (rev / TOTAL_ALL * 100).toFixed(1) + "% of 4-year total";
      document.getElementById("kpiItems").textContent = items.toLocaleString();
      document.getElementById("kpiItemsSub").textContent = (items / DATA.dataset.clean_rows * 100).toFixed(1) + "% of line items";
      document.getElementById("kpiLine").textContent = items ? fmtUSD(rev / items) : "$0.00";
      document.getElementById("kpiGlobalAov").textContent = DATA.dataset.aov_mean.toFixed(2);
      document.getElementById("kpiSeason").textContent = DATA.dataset.sep_dec_share_pct + "% Sep–Dec";
      document.getElementById("kpiPareto").textContent = DATA.dataset.pareto_80_pct + "% SKUs = 80% sales";

      const byReg = {{}}, byCat = {{}}, bySeg = {{}};
      filtered.forEach(d => {{
        byReg[d.Region] = (byReg[d.Region] || 0) + d.Revenue;
        byCat[d.Category] = (byCat[d.Category] || 0) + d.Revenue;
        bySeg[d.Segment] = (bySeg[d.Segment] || 0) + d.Revenue;
      }});
      renderBars("regionBars", byReg, {{ West: "#1B365D", East: "#2563EB", Central: "#0D9488", South: "#64748B" }});
      renderBars("categoryBars", byCat, {{ Technology: "#1B365D", Furniture: "#D97706", "Office Supplies": "#0D9488" }});
      renderBars("segmentBars", bySeg, {{ Consumer: "#1B365D", Corporate: "#0D9488", "Home Office": "#D97706" }});
    }}

    document.getElementById("topProductsBody").innerHTML = DATA.top10_products.map(p =>
      `<tr><td><strong>${{p.Product_Name}}</strong><br/><span style="color:#64748B;font-size:11px">${{p.Product_ID}}</span></td>
       <td><span class="badge">${{p.Sub_Category}}</span></td>
       <td class="num">${{p.Orders}}</td><td class="num"><strong>${{fmtUSD(p.Revenue)}}</strong></td></tr>`
    ).join("");

    document.getElementById("topStatesBody").innerHTML = DATA.top10_states.map(s =>
      `<tr><td><strong>${{s.State}}</strong></td><td>${{s.Region}}</td>
       <td class="num">${{s.Orders}}</td><td class="num"><strong>${{fmtUSD(s.Revenue)}}</strong></td></tr>`
    ).join("");

    [fYear, fRegion, fCategory, fSegment].forEach(el => el.addEventListener("change", update));
    renderSeasonSvg();
    update();
  </script>
</body>
</html>"""

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated interactive HTML dashboard: {HTML_PATH} ({HTML_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_dashboard()
