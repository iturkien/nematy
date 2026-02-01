function log(msg){
  const el = document.getElementById('log');
  el.textContent = msg + '\n' + el.textContent;
}

function showModal(type, title, message, buttons) {
  const overlay = document.getElementById('modal');
  const modalContent = document.getElementById('modalContent');
  const icon = document.getElementById('modalIcon');
  const titleEl = document.getElementById('modalTitle');
  const msgEl = document.getElementById('modalMessage');
  const buttonsEl = document.getElementById('modalButtons');

  // Set modal type (success/error/warning)
  modalContent.className = 'modal ' + type;

  // Set icon
  const icons = {
    success: '✅',
    error: '❌',
    warning: '⚠️'
  };
  icon.textContent = icons[type] || '✓';

  // Set content
  titleEl.textContent = title;
  msgEl.textContent = message;

  // Clear and set buttons
  buttonsEl.innerHTML = '';
  if (buttons && buttons.length > 0) {
    buttons.forEach(btn => {
      const button = document.createElement('button');
      button.className = 'modal-btn ' + (btn.primary ? 'primary' : 'secondary');
      button.textContent = btn.text;
      button.onclick = () => {
        overlay.classList.remove('show');
        if (btn.onClick) btn.onClick();
      };
      buttonsEl.appendChild(button);
    });
  } else {
    const btn = document.createElement('button');
    btn.className = 'modal-btn primary';
    btn.textContent = 'حسناً';
    btn.onclick = () => overlay.classList.remove('show');
    buttonsEl.appendChild(btn);
  }

  overlay.classList.add('show');
}

function makeCollector(inputs){
  // inputs: array of input elements
  let times = [];
  let start = null;
  inputs.forEach(input => {
    input.addEventListener('keydown', (e)=>{
      const t = performance.now()/1000;
      if(!start) start = t;
      times.push(t);
    });
  });
  return ()=>{
    const now = performance.now()/1000;
    const duration = start ? (now - start) : 0;
    const chars = inputs.reduce((sum, inp) => sum + inp.value.length, 0);
    const inter = [];
    for(let i=1;i<times.length;i++) inter.push(Math.max(0, times[i]-times[i-1]));
    // touch events / pressures / angles not available on desktop; simulate mild values
    return {
      typing_duration: duration,
      chars_typed: chars,
      inter_key_delays: inter,
      touch_pressures: [0.5],
      touch_events: 1,
      hold_angles: [10]
    };
  };
}

window.addEventListener('DOMContentLoaded', ()=>{
  const enText = document.getElementById('en_text');
  const lgUser = document.getElementById('lg_user');
  const lgPass = document.getElementById('lg_pass');
  const collectEnroll = makeCollector([enText]);
  const collectLogin = makeCollector([lgUser, lgPass]);

  document.getElementById('en_btn').addEventListener('click', async ()=>{
    const user = document.getElementById('en_user').value;
    const password = document.getElementById('en_pass').value;
    const session = collectEnroll();
    
    if (!user || !password) {
      showModal('error', 'خطأ', 'يرجى ملء جميع الحقول');
      return;
    }
    
    log('إرسال تسجيل: '+user);
    const res = await fetch('/api/enroll',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body: JSON.stringify({user_id:user,password:password,session:session})
    });
    const j = await res.json();
    log('استجابة التسجيل ('+res.status+'): '+JSON.stringify(j));
    
    if (res.status === 200) {
      showModal('success', 'تم التسجيل بنجاح ✓', 'تم حفظ نمطك الحيوي. يمكنك الآن تسجيل الدخول.');
      document.getElementById('en_user').value = '';
      document.getElementById('en_pass').value = '';
      document.getElementById('en_text').value = '';
    } else {
      showModal('error', 'خطأ في التسجيل', j.reason === 'user_exists' ? 'هذا المستخدم موجود بالفعل' : 'حدث خطأ أثناء التسجيل');
    }
  });

  document.getElementById('lg_btn').addEventListener('click', async ()=>{
    const user = document.getElementById('lg_user').value;
    const password = document.getElementById('lg_pass').value;
    const session = collectLogin();
    
    if (!user || !password) {
      showModal('error', 'خطأ', 'يرجى ملء جميع الحقول');
      return;
    }
    
    log('إرسال تسجيل دخول: '+user);
    const res = await fetch('/api/login',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body: JSON.stringify({user_id:user,password:password,session:session})
    });
    const j = await res.json();
    log('استجابة الدخول ('+res.status+'): '+JSON.stringify(j));
    
    // Success case
    if (j.status === 'success') {
      showModal('success', 'تم تسجيل الدخول بنجاح ✓', 'لقد تم التحقق من نمطك الحيوي.');
      document.getElementById('lg_user').value = '';
      document.getElementById('lg_pass').value = '';
    }
    // Pattern mismatch case
    else if (j.status === 'fail' && j.reason === 'pattern_mismatch') {
      showModal('error', 'تم رفض تسجيل الدخول', 
        'لقد اكتشفنا اختلافاً في نمط سلوكك!\n\nيجب عليك التحقق ببصمة الوجه أو الصوت لإكمال التسجيل.', 
        [
          {text: 'تحقق بالوجه', primary: true, onClick: ()=>performFallbackVerification('face')},
          {text: 'تحقق بالصوت', primary: false, onClick: ()=>performFallbackVerification('voice')}
        ]
      );
    }
    // Other failures
    else if (j.status === 'fail') {
      const errorMsg = j.reason === 'bad_credentials' ? 'كلمة المرور غير صحيحة' : 'المستخدم غير موجود';
      showModal('error', 'خطأ في بيانات الدخول', errorMsg);
    }
  });

  async function performFallbackVerification(method) {
    const confirmed = confirm(`هل تريد محاكاة تحقق بـ ${method === 'face' ? 'الوجه' : 'الصوت'}؟`);
    if (confirmed) {
      const res = await fetch('/api/fallback', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({method: method, confirm: true})
      });
      const j = await res.json();
      log('نتيجة التحقق الاحتياطي: '+JSON.stringify(j));
      
      if (res.status === 200) {
        showModal('success', 'تم التحقق بنجاح ✓', `تم تأكيد هويتك عبر ${method === 'face' ? 'بصمة الوجه' : 'بصمة الصوت'}. مرحباً بك!`);
        document.getElementById('lg_user').value = '';
        document.getElementById('lg_pass').value = '';
      } else {
        showModal('error', 'فشل التحقق', 'لم نتمكن من التحقق من هويتك. حاول مجدداً لاحقاً.');
      }
    }
  }
});
