from flask import Flask, request, jsonify, render_template_string
import requests
from datetime import datetime
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>台股個股查詢</title>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@400;700&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg: #0a0e1a;
      --surface: #111827;
      --border: #1e2d40;
      --accent: #00d4aa;
      --text: #e2e8f0;
      --muted: #64748b;
      --up: #22c55e;
      --down: #ef4444;
    }

    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'Noto Serif TC', serif;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 3rem 1.5rem;
      background-image:
        radial-gradient(ellipse at 20% 20%, rgba(0,212,170,0.06) 0%, transparent 50%),
        radial-gradient(ellipse at 80% 80%, rgba(245,158,11,0.05) 0%, transparent 50%);
    }

    header {
      text-align: center;
      margin-bottom: 2.5rem;
      animation: fadeDown 0.6s ease both;
    }

    header .label {
      font-family: 'DM Mono', monospace;
      font-size: 0.7rem;
      letter-spacing: 0.3em;
      color: var(--accent);
      text-transform: uppercase;
      margin-bottom: 0.75rem;
    }

    header h1 {
      font-size: clamp(1.6rem, 4vw, 2.5rem);
      font-weight: 700;
      color: #fff;
    }

    header h1 span { color: var(--accent); }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 2rem;
      width: 100%;
      max-width: 700px;
      animation: fadeUp 0.6s ease 0.2s both;
    }

    .input-row {
      display: flex;
      gap: 0.75rem;
      margin-bottom: 1.5rem;
    }

    input[type="text"] {
      flex: 1;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.85rem 1.2rem;
      color: var(--text);
      font-family: 'DM Mono', monospace;
      font-size: 1rem;
      letter-spacing: 0.05em;
      outline: none;
      transition: border-color 0.2s;
    }

    input[type="text"]:focus { border-color: var(--accent); }
    input[type="text"]::placeholder { color: var(--muted); }

    button {
      background: var(--accent);
      color: #0a0e1a;
      border: none;
      border-radius: 10px;
      padding: 0.85rem 1.5rem;
      font-family: 'DM Mono', monospace;
      font-size: 0.9rem;
      font-weight: 500;
      cursor: pointer;
      transition: opacity 0.2s, transform 0.1s;
      white-space: nowrap;
    }

    button:hover { opacity: 0.85; }
    button:active { transform: scale(0.97); }

    .stock-info {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 1.25rem;
    }

    .stock-code {
      font-family: 'DM Mono', monospace;
      font-size: 0.75rem;
      color: var(--muted);
      letter-spacing: 0.15em;
      margin-bottom: 0.25rem;
    }

    .stock-latest {
      font-family: 'DM Mono', monospace;
      font-size: 1.8rem;
      font-weight: 500;
      color: #fff;
    }

    .stock-latest .currency {
      font-size: 0.9rem;
      color: var(--muted);
      margin-right: 0.2rem;
    }

    .month-label {
      font-family: 'DM Mono', monospace;
      font-size: 0.7rem;
      color: var(--muted);
      letter-spacing: 0.1em;
      padding: 0.3rem 0.75rem;
      border: 1px solid var(--border);
      border-radius: 999px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-family: 'DM Mono', monospace;
      font-size: 0.82rem;
    }

    thead tr { border-bottom: 1px solid var(--border); }

    th {
      color: var(--muted);
      letter-spacing: 0.1em;
      font-weight: 400;
      padding: 0.6rem 0.75rem;
      text-align: left;
    }

    th:not(:first-child) { text-align: right; }

    td {
      padding: 0.65rem 0.75rem;
      border-bottom: 1px solid rgba(30,45,64,0.5);
      color: var(--text);
    }

    td:not(:first-child) { text-align: right; }
    tbody tr:last-child td { border-bottom: none; }
    tbody tr:hover { background: rgba(0,212,170,0.04); }

    .up { color: var(--up); }
    .down { color: var(--down); }

    .loading {
      display: none;
      text-align: center;
      padding: 2rem 0;
      font-family: 'DM Mono', monospace;
      font-size: 0.8rem;
      color: var(--muted);
      letter-spacing: 0.1em;
    }

    .loading.show { display: block; }

    .dot-anim::after {
      content: '';
      animation: dots 1.2s steps(3, end) infinite;
    }

    .error-msg {
      font-family: 'DM Mono', monospace;
      font-size: 0.85rem;
      color: var(--down);
      padding: 1rem;
      background: rgba(239,68,68,0.08);
      border: 1px solid rgba(239,68,68,0.2);
      border-radius: 10px;
      text-align: center;
    }

    #tableArea { display: none; }
    #tableArea.show { display: block; }

    footer {
      margin-top: 2rem;
      font-family: 'DM Mono', monospace;
      font-size: 0.65rem;
      color: var(--muted);
      letter-spacing: 0.1em;
    }

    @keyframes fadeDown {
      from { opacity: 0; transform: translateY(-16px); }
      to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(16px); }
      to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes dots {
      0%   { content: ''; }
      33%  { content: '.'; }
      66%  { content: '..'; }
      100% { content: '...'; }
    }
  </style>
</head>
<body>

  <header>
    <div class="label">Taiwan Stock Exchange</div>
    <h1>台股<span>個股</span>查詢</h1>
  </header>

  <div class="card">
    <div class="input-row">
      <input type="text" id="stockInput" placeholder="輸入股票代號，例如 2330" maxlength="6" />
      <button onclick="search()">查詢</button>
    </div>

    <div class="loading" id="loading">
      <span class="dot-anim">資料載入中</span>
    </div>

    <div id="errorArea"></div>

    <div id="tableArea">
      <div class="stock-info">
        <div>
          <div class="stock-code" id="stockCode"></div>
          <div class="stock-latest">
            <span class="currency">NT$</span><span id="latestPrice"></span>
          </div>
        </div>
        <div class="month-label" id="monthLabel"></div>
      </div>

      <table>
        <thead>
          <tr>
            <th>日期</th>
            <th>開盤價</th>
            <th>收盤價</th>
            <th>漲跌</th>
          </tr>
        </thead>
        <tbody id="tableBody"></tbody>
      </table>
    </div>
  </div>

  <footer>資料來源：台灣證券交易所 TWSE</footer>

  <script>
    const input = document.getElementById('stockInput');
    input.addEventListener('keydown', e => { if (e.key === 'Enter') search(); });

    async function search() {
      const stockNo = input.value.trim();
      if (!stockNo) { input.focus(); return; }

      document.getElementById('tableArea').classList.remove('show');
      document.getElementById('errorArea').innerHTML = '';
      document.getElementById('loading').classList.add('show');

      try {
        const res = await fetch(`/api/stock?stockNo=${encodeURIComponent(stockNo)}`);
        const data = await res.json();
        document.getElementById('loading').classList.remove('show');

        if (data.error) {
          document.getElementById('errorArea').innerHTML =
            `<div class="error-msg">⚠ ${data.error}</div>`;
          return;
        }

        document.getElementById('stockCode').textContent = `# ${data.stock}`;
        document.getElementById('latestPrice').textContent = data.rows[data.rows.length - 1].close;
        document.getElementById('monthLabel').textContent = data.month + ' 月資料';

        const tbody = document.getElementById('tableBody');
        tbody.innerHTML = '';
        const rows = [...data.rows].reverse();
        rows.forEach(row => {
          const closeNum = parseFloat(row.close.replace(/,/g, ''));
          const openNum  = parseFloat(row.open.replace(/,/g, ''));
          const diff = closeNum - openNum;
          const cls  = diff > 0 ? 'up' : diff < 0 ? 'down' : '';
          const sign = diff > 0 ? '+' : '';
          tbody.innerHTML += `
            <tr>
              <td>${row.date}</td>
              <td>${row.open}</td>
              <td class="${cls}">${row.close}</td>
              <td class="${cls}">${sign}${diff.toFixed(2)}</td>
            </tr>`;
        });

        document.getElementById('tableArea').classList.add('show');

      } catch (err) {
        document.getElementById('loading').classList.remove('show');
        document.getElementById('errorArea').innerHTML =
          `<div class="error-msg">⚠ 網路錯誤，請稍後再試</div>`;
      }
    }
  </script>

</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/stock")
def get_stock():
    stock_no = request.args.get("stockNo", "2330").strip()
    date = datetime.now().strftime("%Y%m01")

    url = (
        f"https://www.twse.com.tw/exchangeReport/STOCK_DAY"
        f"?response=json&date={date}&stockNo={stock_no}"
    )

    try:
        res = requests.get(url, timeout=10, verify=False)
        data = res.json()
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    if data.get("stat") == "OK" and data.get("data"):
        rows = []
        for item in data["data"]:
            rows.append({
                "date":  item[0],   # 日期
                "open":  item[3],   # 開盤價
                "close": item[6],   # 收盤價
            })
        return jsonify({
            "stock": stock_no,
            "month": date[:4] + "/" + date[4:6],
            "rows":  rows
        })
    else:
        return jsonify({"error": "查無資料，請確認股票代號"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
