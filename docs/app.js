'use strict';
const en={
navDemo:'Explore',navInstall:'Install',eyebrow:'A REAL LABS TOOL FOR VIDEO CREATORS',hero:'Don’t guess your next cut.',lead:'Turn references and content metrics into one decision for the next shoot. Then measure what changed.',try:'Explore the experiment',release:'Release 3.0.3 RC1',fig:'Shotloop identity · studio mockup',labelDemo:'OFFLINE DEMO · SYNTHETIC DATA FROM THE RELEASE',demoTitle:'One edit. Two openings.',demoIntro:'Change only the first two seconds. Keep the music, the remaining edit, and the timing of the reveal the same.',b1:'Open with a question',b2:'Open with the result',measure:'COMPARE AT 24 HOURS',sends:'Sends per 1,000 reached',watch:'Average watch time',shotTitle:'Suggested shot list',proof:'Show the difference',proofLine:'Put both icons side by side at actual size, on the same background.',rule:'Give one useful rule',ruleLine:'Test the main shape at 24 pixels before adding detail.',method:'The acceptable watch-time drop is 0.2 seconds. These are sample measurements, not real account results. The shot list illustrates how to act on the decision.',installEyebrow:'PRE-RELEASE 3.0.3 RC1',installTitle:'Start with the offline example.',installCopy:'Unzip the download, then copy the entire design-social-content folder into your compatible host’s skill directory. Keep LICENSE and NOTICE.md. No account connection is needed for the offline example.',get:'Download skill ZIP',guide:'Guide and examples',brandbook:'Brand book',report:'View the synthetic visual report',checksum:'SHA-256 checksum',license:'License and rights scope',rights:'MIT covers only original software code and documentation. Logos, icons, visual identity, artwork, fonts, third-party material, and standalone example data are excluded.',credit:'Made by Amir Mirbagheri · Real Labs'};
const fa=Object.fromEntries(Array.from(document.querySelectorAll('[data-i]'),e=>[e.dataset.i,e.textContent]));
const variants={
 b1:{sends:12,time:6.1,pass:false,fa:['با سؤال شروع کن','«چرا این آیکن تو اندازهٔ ۲۴ پیکسل گم می‌شه؟»','هنوز منتشرش نکن: افت تماشا از حد مجاز بیشتره.'],en:['Open with a question','“Why does this icon disappear at 24 pixels?”','Hold: watch time fell past the allowed limit.']},
 b2:{sends:14,time:6.5,pass:true,fa:['نتیجه رو همون اول نشون بده','نسخهٔ خوانا رو اول نشان بده: «همون آیکن، این بار توی ۲۴ پیکسل هم خواناست.»','افت مجاز رد نشده؛ این شروع رو دوباره آزمایش کن.'],en:['Show the result first','Show the readable version: “Same icon. Now it reads at 24 pixels.”','Within the limit: retest this opening before adopting it.']}
};
const el=id=>document.getElementById(id);
let language='fa',mode='b1';
try{const p=new URLSearchParams(location.search).get('lang');if(p==='en'||p==='fa')language=p;else if(localStorage.getItem('shotloop-language')==='en')language='en';}catch{}
function render(){
 const f=language==='fa',dict=f?fa:en,v=variants[mode],words=v[language],n=new Intl.NumberFormat(f?'fa-IR':'en-US',{maximumFractionDigits:1});
 document.documentElement.lang=language;document.documentElement.dir=f?'rtl':'ltr';
 for(const item of document.querySelectorAll('[data-i]'))item.textContent=dict[item.dataset.i];
 const lang=el('lang');lang.textContent=f?'EN':'فارسی';lang.setAttribute('aria-label',f?'Switch to English':'تغییر زبان به فارسی');lang.lang=f?'en':'fa';
 el('wordmark').src=f?'assets/word-fa.svg':'assets/word-en.svg';el('wordmark').alt=f?'شات‌لوپ':'Shotloop';
 el('studio').alt=f?'موکاپ رسمی هویت شات‌لوپ':'Official Shotloop brand mockup';
 el('guide').href='https://github.com/reallabsprojects/shotloop/blob/v3.0.3-rc.1/'+(f?'README.fa.md':'README.md');
 el('choices').setAttribute('aria-label',f?'شروع ویدیو':'Video opening');
 el('sendVal').textContent=n.format(v.sends);el('sendBase').textContent=(f?'پایه: ':'Baseline: ')+n.format(10);
 const time=k=>n.format(k)+(f?' ثانیه':' s');el('watchVal').textContent=time(v.time);el('watchBase').textContent=(f?'پایه: ':'Baseline: ')+time(6.4);
 el('hookTitle').textContent=words[0];el('hookLine').textContent=words[1];el('verdict').textContent=words[2];el('verdict').classList.toggle('pass',v.pass);
 for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
}
el('lang').addEventListener('click',()=>{language=language==='fa'?'en':'fa';try{localStorage.setItem('shotloop-language',language);const u=new URL(location.href);u.searchParams.set('lang',language);history.replaceState(null,'',u);}catch{}render();});
for(const b of document.querySelectorAll('[data-mode]'))b.addEventListener('click',()=>{mode=b.dataset.mode;render();});
render();
