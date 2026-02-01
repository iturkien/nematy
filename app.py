from flask import Flask, render_template, request, jsonify
from pattern_system import PatternSystem

app = Flask(__name__)

# Use same profiles.json as other modules
sys = PatternSystem(profiles_path='profiles.json', distance_threshold=0.45)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/enroll', methods=['POST'])
def api_enroll():
    data = request.json or {}
    user = data.get('user_id')
    pwd = data.get('password')
    session = data.get('session', {})
    if not user or not pwd:
        return jsonify({'status': 'fail', 'reason': 'missing_user_or_password'}), 400

    # Basic session validation: require non-zero chars or some inter-key delays
    chars = session.get('chars_typed', 0) or 0
    inter = session.get('inter_key_delays', []) or []
    if chars <= 0 or len(inter) == 0:
        return jsonify({'status': 'fail', 'reason': 'insufficient_session_data'}), 400

    if user in sys.profiles:
        return jsonify({'status': 'fail', 'reason': 'user_exists'}), 409

    sys.enroll(user, pwd, session)
    return jsonify({'status': 'ok'})


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json or {}
    user = data.get('user_id')
    pwd = data.get('password')
    session = data.get('session', {})
    if not user or not pwd:
        return jsonify({'status': 'fail', 'reason': 'missing_user_or_password'}), 400
    res = sys.verify(user, pwd, session)
    # If pattern detection suggests challenge, convert to explicit failure message
    if res.get('status') == 'challenge':
        return jsonify({
            'status': 'fail',
            'reason': 'pattern_mismatch',
            'message': 'تم رفض تسجيل الدخول وتحتاج تحقق بالوجه او الصوت',
            'distance': res.get('distance'),
            'distance_norm': res.get('distance_norm')
        }), 401

    return jsonify(res)


@app.route('/api/fallback', methods=['POST'])
def api_fallback():
    # Simulation: frontend will send {method:'face'|'voice', confirm: true/false}
    data = request.json or {}
    confirm = bool(data.get('confirm', False))
    if confirm:
        return jsonify({'status': 'ok'})
    return jsonify({'status': 'fail'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
