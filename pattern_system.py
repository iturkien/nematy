import json
import math
import os
from statistics import mean, stdev


class PatternSystem:
    def __init__(self, profiles_path='profiles.json', distance_threshold=0.45):
        """distance_threshold: fraction between 0 and 1 representing normalized distance.
        If the measured pattern distance >= threshold, a fallback verification is required.
        """
        self.profiles_path = profiles_path
        self.distance_threshold = distance_threshold
        self.profiles = {}
        self._load_profiles()

    def _load_profiles(self):
        if os.path.exists(self.profiles_path):
            try:
                with open(self.profiles_path, 'r', encoding='utf-8') as f:
                    self.profiles = json.load(f)
            except Exception:
                self.profiles = {}
        else:
            self.profiles = {}

    def _save_profiles(self):
        with open(self.profiles_path, 'w', encoding='utf-8') as f:
            json.dump(self.profiles, f, ensure_ascii=False, indent=2)

    def _normalize(self, value, vmin, vmax):
        if vmax <= vmin:
            return 0.0
        return max(0.0, min(1.0, (value - vmin) / (vmax - vmin)))

    def extract_features(self, session):
        # session: dict with possible keys: typing_duration (s), chars_typed,
        # inter_key_delays (list of s), touch_pressures (list 0..1), touch_events (count), hold_angles (deg)
        duration = float(session.get('typing_duration', 0) or 0)
        chars = float(session.get('chars_typed', 0) or 0)
        inter = session.get('inter_key_delays', []) or []
        pressures = session.get('touch_pressures', []) or []
        touch_events = float(session.get('touch_events', 0) or 0)
        angles = session.get('hold_angles', []) or []

        typing_speed = (chars / duration) if duration > 0 else 0.0
        mean_inter = mean(inter) if inter else 0.0
        std_inter = stdev(inter) if len(inter) > 1 else 0.0
        mean_pressure = mean(pressures) if pressures else 0.0
        touch_rate = (touch_events / duration) if duration > 0 else 0.0
        mean_angle = mean(angles) if angles else 0.0
        std_angle = stdev(angles) if len(angles) > 1 else 0.0

        # Normalize using reasonable ranges — MUCH tighter ranges for EXTREME sensitivity
        fs = []
        fs.append(self._normalize(typing_speed, 1.0, 6.0))  # VERY tight range (1-6 chars/sec)
        fs.append(self._normalize(mean_inter, 0.08, 0.3))   # VERY tight range for inter-key timing
        fs.append(self._normalize(std_inter, 0.0, 0.3))
        fs.append(self._normalize(mean_pressure, 0.3, 0.7))
        fs.append(self._normalize(touch_rate, 0.1, 1.0))
        fs.append(self._normalize(mean_angle, 5.0, 60.0))
        fs.append(self._normalize(std_angle, 0.0, 30.0))

        return fs

    def enroll(self, user_id, password, session):
        vec = self.extract_features(session)
        self.profiles[user_id] = {
            'password': password,
            'pattern': vec
        }
        self._save_profiles()

    def _euclidean(self, a, b):
        # EXTREME weight on typing speed and inter-key timing differences
        weights = [5.0, 5.0, 3.0, 0.5, 0.5, 0.5, 0.5]  # MASSIVE weights on speed/timing
        weighted_sum = sum(w * (x - y) ** 2 for w, x, y in zip(weights, a, b))
        return math.sqrt(weighted_sum)

    def verify(self, user_id, password, session):
        # Returns dict with status: 'success','fail','challenge'
        profile = self.profiles.get(user_id)
        if not profile:
            return {'status': 'fail', 'reason': 'unknown_user'}

        creds_ok = (password == profile.get('password'))

        vec = self.extract_features(session)
        stored = profile.get('pattern')
        dist = self._euclidean(vec, stored)
        # normalize distance to [0,1] by dividing by maximum possible distance
        max_dist = math.sqrt(len(vec)) if vec else 1.0
        dist_norm = dist / max_dist

        if not creds_ok:
            return {'status': 'fail', 'reason': 'bad_credentials'}

        # If pattern differs beyond threshold (as normalized fraction), require fallback
        if dist_norm >= self.distance_threshold:
            return {
                'status': 'challenge',
                'method': 'face_or_voice',
                'distance': dist,
                'distance_norm': dist_norm,
            }

        return {'status': 'success', 'distance': dist, 'distance_norm': dist_norm}

    def fallback_verify(self, method='face'):
        # Simple simulation: ask user to confirm via typed prompt.
        # In real system this would call face/voice recognition modules.
        prompt = 'إجراء تحقق احتياطي عبر ' + ('الوجه' if method == 'face' else 'الصوت') + \
                 '. اكتب نعم للموافقة: '
        resp = input(prompt).strip().lower()
        return resp in ('نعم', 'yes', 'y')


if __name__ == '__main__':
    print('هذا الملف يحتوي على PatternSystem لاستخدامه من سكربت العرض (demo).')
