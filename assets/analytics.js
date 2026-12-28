/* AKIBA visitor statistics: opt-in only, no advertising signals. */
(() => {
  'use strict';
  const ID = 'G-0HMCMZQGHW';
  const KEY = 'akiba_analytics_preference_v1';
  const english = document.documentElement.lang === 'en';
  const t = english ? {
    settings: 'Analytics settings', title: 'Optional analytics', msg: 'We use Google Analytics to understand page visits and improve this website. Analytics cookies are used only if you allow them. You can change your choice at any time.',
    accept: 'Allow analytics', deny: 'Do not allow', privacy: 'Google privacy information',
  } : {
    settings: 'アクセス解析設定', title: 'アクセス解析について', msg: 'サイト改善のため、Google Analyticsでページ閲覧状況を集計します。許可した場合のみ解析用Cookieを使用します。設定はいつでも変更できます。',
    accept: '計測を許可', deny: '許可しない', privacy: 'Googleのデータ利用について',
  };
  let preference = null;
  try { preference = localStorage.getItem(KEY); } catch {}
  let loaded = false;
  function start() {
    if (loaded) return;
    loaded = true;
    window['ga-disable-' + ID] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){ window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {
      analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'
    });
    window.gtag('js', new Date());
    window.gtag('config', ID, {
      allow_google_signals: false, allow_ad_personalization_signals: false,
      cookie_prefix: 'akiba', cookie_path: '/akiba/', cookie_domain: 'none'
    });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(script);
  }
  function stop() {
    window['ga-disable-' + ID] = true;
    if (loaded && window.gtag) window.gtag('consent', 'update', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    document.cookie.split(';').forEach(part => {
      const name = part.split('=')[0].trim();
      if (name.startsWith('akiba_')) document.cookie = name + '=; Max-Age=0; path=/akiba/; SameSite=Lax';
    });
  }
  if (preference === 'allow') start(); else stop();
  const style = document.createElement('style');
  style.textContent = '.akiba-analytics-panel{position:fixed;bottom:12px;left:12px;right:12px;z-index:10000;max-width:510px;margin-inline:auto;padding:14px 16px;background:#202630;color:#f5f2ed;border:1px solid #69788b;border-radius:12px;box-shadow:0 4px 22px #0008;font:14px/1.5 system-ui,sans-serif;text-align:left}.akiba-analytics-panel[hidden]{display:none!important}.akiba-analytics-panel p{margin:6px 0 10px;color:inherit}.akiba-analytics-panel strong{font-size:16px}.akiba-analytics-panel a{color:#b7e1ff;text-decoration:underline}.akiba-analytics-buttons{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}.akiba-analytics-buttons button,.akiba-analytics-settings{font:inherit;min-height:40px;padding:8px 12px;border:1px solid #7c8a99;background:#303b48;color:#fff;border-radius:8px;cursor:pointer}.akiba-analytics-buttons button{flex:1 1 auto}.akiba-analytics-settings{display:inline-block;margin:12px auto;text-align:center}.akiba-analytics-settings-wrap{text-align:center;margin:10px 0 16px}';
  document.head.appendChild(style);
  const panel = document.createElement('section');
  panel.id = 'akiba-analytics-panel'; panel.className = 'akiba-analytics-panel';
  panel.setAttribute('aria-labelledby','akiba-analytics-title');
  panel.hidden = preference === 'allow' || preference === 'deny';
  const heading = document.createElement('strong'); heading.id = 'akiba-analytics-title'; heading.textContent=t.title;
  const message = document.createElement('p'); message.textContent=t.msg;
  const link = document.createElement('a'); link.href='https://policies.google.com/technologies/partner-sites'; link.target='_blank'; link.rel='noopener noreferrer'; link.textContent=t.privacy;
  const buttons = document.createElement('div'); buttons.className='akiba-analytics-buttons';
  const allow = document.createElement('button'); allow.type='button'; allow.textContent=t.accept;
  const deny = document.createElement('button'); deny.type='button'; deny.textContent=t.deny;
  const settings = document.createElement('button'); settings.type='button'; settings.className='akiba-analytics-settings'; settings.textContent=t.settings; settings.setAttribute('aria-controls', panel.id);
  function select(choice) {
    preference = choice;
    try { localStorage.setItem(KEY, choice); } catch {}
    panel.hidden = true; settings.setAttribute('aria-expanded','false');
    if (choice === 'allow') { if (loaded) { window['ga-disable-' + ID] = false; window.gtag('consent','update',{ analytics_storage:'granted' }); } else start(); }
    else stop();
    settings.focus({preventScroll:true});
  }
  allow.addEventListener('click',()=>select('allow'));
  deny.addEventListener('click',()=>select('deny'));
  settings.addEventListener('click',()=>{panel.hidden=!panel.hidden;settings.setAttribute('aria-expanded',String(!panel.hidden));if(!panel.hidden)allow.focus({preventScroll:true});});
  settings.setAttribute('aria-expanded',String(!panel.hidden));
  buttons.append(allow,deny); panel.append(heading,message,link,buttons); document.body.appendChild(panel);
  const wrap = document.createElement('div'); wrap.className='akiba-analytics-settings-wrap'; wrap.appendChild(settings);
  const footer = document.querySelector('footer'); if (footer) footer.appendChild(wrap); else document.body.appendChild(wrap);
})();
