from pattern_system import PatternSystem


def sample_typical_session():
    return {
        'typing_duration': 5.0,
        'chars_typed': 40,
        'inter_key_delays': [0.12, 0.11, 0.13, 0.10, 0.12],
        'touch_pressures': [0.45, 0.5, 0.47, 0.44],
        'touch_events': 18,
        'hold_angles': [10, 12, 11]
    }


def sample_anomalous_session():
    # make this more extreme so it exceeds 60% normalized difference
    return {
        'typing_duration': 30.0,
        'chars_typed': 8,
        'inter_key_delays': [1.0, 1.2, 0.9, 1.1, 1.0],
        'touch_pressures': [0.95, 0.98],
        'touch_events': 2,
        'hold_angles': [80, 85]
    }


def main():
    sys = PatternSystem(profiles_path='profiles.json', distance_threshold=0.6)

    user = 'alice'
    pwd = 'secret'

    if user not in sys.profiles:
        print('سجلنا مستخدم نموذجي:', user)
        sys.enroll(user, pwd, sample_typical_session())

    print('\nمحاولة تسجيل دخول 1: بيانات صحيحة ونمط مطابق')
    r1 = sys.verify(user, pwd, sample_typical_session())
    print('النتيجة:', r1)
    if 'distance_norm' in r1:
        print(f"نسبة الاختلاف: {r1['distance_norm']*100:.1f}%")

    print('\nمحاولة تسجيل دخول 2: بيانات صحيحة لكن النمط مختلف (يُطلب تحقق احتياطي)')
    r2 = sys.verify(user, pwd, sample_anomalous_session())
    print('النتيجة:', r2)
    if 'distance_norm' in r2:
        print(f"نسبة الاختلاف: {r2['distance_norm']*100:.1f}%")
    if r2.get('status') == 'challenge':
        # demo fallback is interactive; print instruction instead of blocking here
        print('مطلوب تحقق احتياطي عبر الوجه أو الصوت (في النسخة التفاعلية سيطلب تأكيد).')

    print('\nمحاولة تسجيل دخول 3: بيانات خاطئة')
    r3 = sys.verify(user, 'wrongpass', sample_typical_session())
    print('النتيجة:', r3)


if __name__ == '__main__':
    main()
