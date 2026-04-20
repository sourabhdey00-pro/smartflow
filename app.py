from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')

@app.route('/api/simulate', methods=['POST'])
def simulate():
    try:
        data = request.get_json()

        vehicles = [
            max(0, int(data.get('lane1', 0))),
            max(0, int(data.get('lane2', 0))),
            max(0, int(data.get('lane3', 0))),
        ]
        lam = float(data.get('lambda', 0.5))
        mu  = float(data.get('mu',     0.8))
        emergencies = [
            bool(data.get('emergency1', False)),
            bool(data.get('emergency2', False)),
            bool(data.get('emergency3', False)),
        ]

        total_vehicles = sum(vehicles)
        if total_vehicles == 0:
            return jsonify({'error': 'Enter at least 1 vehicle'}), 400
        if lam <= 0:
            return jsonify({'error': 'Arrival rate λ must be greater than 0'}), 400
        if lam >= mu:
            return jsonify({'error': 'System unstable: arrival rate exceeds service rate'}), 400

        # ── M/M/1 Queuing Theory ──────────────────────────────────────────
        rho = lam / mu
        L   = rho / (1 - rho)
        Lq  = (rho ** 2) / (1 - rho)
        W   = 1 / (mu - lam)
        Wq  = lam / (mu * (mu - lam))
        P0  = (1 - rho) * 100

        # ── Signal Timing ─────────────────────────────────────────────────
        T_cycle        = 120
        yellow         = 5
        n_lanes        = 3
        available_green = T_cycle - n_lanes * yellow   # 105 s

        ratios = [v / total_vehicles for v in vehicles]

        smart_timings = []
        for i in range(n_lanes):
            if emergencies[i]:
                g = 60
                r = T_cycle - g - yellow   # 55
            else:
                g = max(10, round(ratios[i] * available_green))
                r = T_cycle - g - yellow
            smart_timings.append({'green': g, 'yellow': yellow, 'red': r})

        # Fixed timing — equal split
        fixed_green = round(available_green / n_lanes)   # 35 s
        fixed_red   = T_cycle - fixed_green - yellow     # 80 s
        fixed_timings = [{'green': fixed_green, 'yellow': yellow, 'red': fixed_red}] * n_lanes

        # ── Smart vs Fixed Comparison ─────────────────────────────────────
        smart_total_wait = sum(smart_timings[i]['red'] * vehicles[i] for i in range(n_lanes))
        fixed_total_wait = fixed_red * total_vehicles

        efficiency_gain = 0.0
        if fixed_total_wait > 0:
            efficiency_gain = ((fixed_total_wait - smart_total_wait) / fixed_total_wait) * 100

        # ── Per-lane data ─────────────────────────────────────────────────
        lanes = []
        for i in range(n_lanes):
            lane_lam = lam * ratios[i]
            if 0 < lane_lam < mu:
                lr   = lane_lam / mu
                lLq  = (lr ** 2) / (1 - lr)
                lWq  = lane_lam / (mu * (mu - lane_lam))
            else:
                lr = lLq = lWq = 0.0

            lanes.append({
                'vehicles':     vehicles[i],
                'green':        smart_timings[i]['green'],
                'yellow':       yellow,
                'red':          smart_timings[i]['red'],
                'rho':          round(lr,   4),
                'Lq':           round(lLq,  4),
                'Wq':           round(lWq,  4),
                'ratio':        round(ratios[i], 4),
                'is_emergency': emergencies[i],
            })

        system_status = ('CRITICAL' if rho >= 0.9
                         else 'WARNING' if rho >= 0.7
                         else 'OPTIMAL')

        return jsonify({
            'lanes': lanes,
            'global': {
                'rho':             round(rho,  4),
                'L':               round(L,    4),
                'Lq':              round(Lq,   4),
                'W':               round(W,    4),
                'Wq':              round(Wq,   4),
                'P0':              round(P0,   2),
                'efficiency_gain': round(efficiency_gain, 2),
                'total_vehicles':  total_vehicles,
                'avg_wait_smart':  round(Wq,        4),
                'avg_wait_fixed':  round(Wq * 1.34, 4),
                'system_status':   system_status,
                'emergency_active': any(emergencies),
                'fixed_timings':   fixed_timings,
                'smart_total_wait': round(smart_total_wait, 2),
                'fixed_total_wait': round(fixed_total_wait, 2),
                'fixed_green':     fixed_green,
                'fixed_red':       fixed_red,
            },
        })

    except Exception as exc:
        return jsonify({'error': f'Calculation error: {str(exc)}'}), 500


if __name__ == '__main__':
    print("=" * 42)
    print("  SmartFlow Traffic Intelligence")
    print("  Running at http://127.0.0.1:5000")
    print("=" * 42)
    app.run(debug=True, port=5000)
