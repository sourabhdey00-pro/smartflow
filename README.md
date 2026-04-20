# SmartFlow
**Smart Traffic Management System using M/M/1 Queuing Theory**

Real-time adaptive signal timing with animated intersection, Chart.js visualisation, emergency vehicle priority, and research-backed performance benchmarks.

---

## Run Locally
```bash
pip install -r requirements.txt
python app.py
```
Open: **http://127.0.0.1:5000**

---

## Deploy to Render.com (Free — get a live public URL)

1. Push this folder to a GitHub repo
2. Go to **render.com** → New → Web Service
3. Connect your GitHub repo
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Click **Deploy** → your live URL appears in ~2 minutes

---

## Demo Values for Presentation

| Field    | Value |
|----------|-------|
| Lane 1   | 40 vehicles |
| Lane 2   | 25 vehicles |
| Lane 3   | 15 vehicles |
| Lambda λ | 0.5 |
| Mu μ     | 0.8 |

**Expected results:** ρ = 0.625 (stable, green), ~34% efficiency gain, Wq ≈ 1.56s

---

## M/M/1 Formulas Used

| Symbol | Formula       | Meaning                    |
|--------|---------------|----------------------------|
| ρ      | λ / μ         | Server utilisation         |
| L      | ρ / (1 − ρ)  | Avg number in system       |
| Lq     | ρ² / (1 − ρ) | Avg number in queue        |
| W      | 1 / (μ − λ)  | Avg time in system (sec)   |
| Wq     | λ / μ(μ − λ) | Avg wait time in queue (s) |
| P₀     | (1 − ρ) × 100| % of time server is idle   |

---

## Signal Timing Logic

- **Cycle:** 120 seconds, Yellow = 5s fixed
- **Smart green:** `max(10, round(ratio_i × (120 − 3 × 5)))`
- **Fixed green:** `(120 − 3 × 5) / 3 = 35s` per lane (equal split)
- **Emergency:** Lane gets 60s green, overrides proportional allocation

---

*SmartFlow · M/M/1 Queuing Theory · Jain University Bangalore · B.Tech CSBS 2025–26*
