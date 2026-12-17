// /hit?t=<token> —— 從 App 分享出去的約球邀請，不用裝 App 就看得到那一場。
//
// App（含已上架的舊版）和球聚活動卡送出去的網址都是 /hit?t=…，而 /hit 同時是約球的
// 功能說明頁。2026-09-22 重產說明頁時把原本的邀請頁蓋掉，之後點開都變成說明。所以邀請
// 頁獨立成這一支：vercel.json 把「帶 t 的 /hit」轉到 /invite，說明頁怎麼重產都蓋不到。
//
// 在伺服器端組 HTML：LINE 的預覽只讀回應本身，不跑 JavaScript。

import { APP_STORE_ID, HIT_FORMATS, SITE, SURFACES, SUPABASE_URL, ANON, escapeHtml as h, rest }
  from "./_lib/courts.mjs";

// 來源名稱跟球場頁分開，App Store Connect 與 Play Console 才看得出是約球帶來的。
const APP_STORE = `https://apps.apple.com/app/apple-store/id${APP_STORE_ID}?pt=128739192&ct=hit-invite&mt=8`;
const PLAY_STORE = "https://play.google.com/store/apps/details?id=com.tns.passport&utm_source=hit-invite";

// App 從哪一版起接得住 tnsdiaryapp://hit?t=：3110 之後的下一版。那一版兩個商店都上架後改成
// true——舊版 Android 點了完全沒反應，比沒有按鈕更糟。
const APP_JOIN = false;

// 時間用球場當地的時區。只列全國同一個時區的；其他國家由瀏覽器換成看的人的時區。
const ZONES = { TW: "Asia/Taipei", HK: "Asia/Hong_Kong", MO: "Asia/Macau", SG: "Asia/Singapore",
  JP: "Asia/Tokyo", KR: "Asia/Seoul", TH: "Asia/Bangkok", MY: "Asia/Kuala_Lumpur" };

const T = {
  zh: {
    locale: "zh-Hant",
    from: (n) => (n ? `${n} 約你打球` : "有人約你打球"),
    dur: (m) => (m % 60 === 0 ? `打 ${m / 60} 小時` : `打 ${m} 分鐘`),
    going: (n, cap) => (cap ? (n >= cap ? `${n}/${cap} 人，已額滿` : `${n}/${cap} 人，還缺 ${cap - n} 人`) : `${n} 人要去`),
    join: "已經有 App，我要去", limits: { female: "限女生", male: "限男生" },
    beginners: "歡迎第一次打的人",
    formats: HIT_FORMATS,
    balls: { yellow: "一般黃球", green: "綠球", orange: "橘球", red: "紅球" },
    surfaces: SURFACES,
    courts: (n) => `${n} 面球場`, lights: "夜間照明", indoor: "室內",
    play: "要打什麼", ball: "用球",
    nav: "導航", court: "看球場與現在的場況",
    reply: (n) => (n ? `要去的話，直接回覆 ${n}` : "要去的話，直接回覆約你的人"),
    app: "用 Tennis Nut 一起約球、記下每一場。裝好後跟對方加好友，下次在 App 裡就能約。",
    gone: "這場約球已經結束了", goneBody: "可能是時間過了，或是主辦人取消了。可以問問分享給你的人。",
    err: "現在讀不到這個邀請", errBody: "等一下再重新整理看看。",
    map: "看看附近的球場", other: "English", otherLang: "en",
    ios: "從 App Store 下載", android: "在 Google Play 下載", iosBadge: "/app-store-badge-zh-tw.svg",
  },
  en: {
    locale: "en",
    from: (n) => (n ? `${n} invited you to play tennis` : "You're invited to play tennis"),
    dur: (m) => (m % 60 === 0 ? `${m / 60} hour${m === 60 ? "" : "s"}` : `${m} minutes`),
    going: (n, cap) => (cap ? (n >= cap ? `${n}/${cap}, full` : `${n}/${cap} going, ${cap - n} more needed`) : `${n} going`),
    join: "I have the app, I'm in", limits: { female: "Women only", male: "Men only" },
    beginners: "First-timers welcome",
    formats: { rally: "Long rallies", crosscourt: "Crosscourt", serve_return: "Serve and return",
      points: "Play points", free: "Just hit" },
    balls: { yellow: "Regular yellow", green: "Green dot", orange: "Orange dot", red: "Red dot" },
    surfaces: { hard: "Hard", clay: "Clay", grass: "Grass", artificial_grass: "Artificial grass",
      omni: "Omni", concrete: "Concrete", pu: "PU", carpet: "Carpet" },
    courts: (n) => `${n} court${n === 1 ? "" : "s"}`, lights: "Floodlights", indoor: "Indoor",
    play: "What we'll play", ball: "Ball",
    nav: "Directions", court: "Court details and conditions",
    reply: (n) => (n ? `Want to come? Just reply to ${n}` : "Want to come? Just reply to whoever invited you"),
    app: "Set up hits and keep a record of every session with Tennis Nut. Add each other as friends and you can arrange the next one in the app.",
    gone: "This hit has ended", goneBody: "It may have already happened or been cancelled. Ask whoever sent it to you.",
    err: "Couldn't load this invitation", errBody: "Try reloading in a moment.",
    map: "Browse courts near you", other: "中文", otherLang: "zh",
    ios: "Download on the App Store", android: "Get it on Google Play", iosBadge: "/app-store-badge-en.svg",
  },
};

// LINE 的預覽爬蟲不帶語言，預設中文。
function pickLang(req) {
  const q = String(req.query.lang || "");
  if (q === "zh" || q === "en") return q;
  const first = String(req.headers["accept-language"] || "").split(",")[0].trim();
  return first && first !== "*" && !/^zh/i.test(first) ? "en" : "zh";
}

function when(iso, locale, timeZone) {
  const d = new Date(iso);
  const day = new Intl.DateTimeFormat(locale, { timeZone, month: "numeric", day: "numeric", weekday: "short" }).format(d);
  const time = new Intl.DateTimeFormat(locale, { timeZone, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(d);
  return `${day} ${time}`;
}

function shell({ t, lang, token, title, desc, image, body }) {
  return `<!DOCTYPE html>
<html lang="${lang === "zh" ? "zh-Hant" : "en"}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${h(title)} · Tennis Nut</title>
  <meta name="description" content="${h(desc)}" />
  <meta name="robots" content="noindex" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="${h(title)}" />
  <meta property="og:description" content="${h(desc)}" />
  <meta property="og:image" content="${h(image)}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <link rel="stylesheet" href="/styles.css" />
  <style>
    .inv { max-width: 480px; width: 100%; min-width: 0; box-sizing: border-box; margin: 0 auto; padding: 24px 20px 48px; }
    .inv section { background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
                   padding: 18px; margin-top: 14px; }
    .inv .from { margin: 0 0 6px; color: var(--text-secondary); overflow-wrap: anywhere; }
    .inv h1 { font-size: 27px; line-height: 1.3; margin: 0 0 4px; }
    .inv .sub { margin: 0; color: var(--text-secondary); }
    .inv dl { display: grid; grid-template-columns: max-content 1fr; gap: 6px 16px; margin: 16px 0 0; }
    .inv dt { color: var(--text-tertiary); }
    .inv dd { margin: 0; color: var(--text-primary); }
    .inv h2 { font-size: 18px; margin: 0 0 4px; }
    .inv .links { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
    .inv .links a { padding: 7px 14px; border-radius: 999px; border: 1px solid var(--border);
                    font-size: 14px; text-decoration: none; }
    .inv .reply { font-weight: 700; color: var(--text-primary); margin: 0 0 8px; overflow-wrap: anywhere; }
    .inv .app { margin: 0 0 14px; color: var(--text-secondary); font-size: 14px; }
    .inv .badges { display: flex; flex-wrap: wrap; gap: 10px; }
    .inv .badges img { display: block; height: 46px; width: auto; }
    .inv .lang { text-align: center; margin: 22px 0 0; font-size: 13px; }
  </style>
</head>
<body>
  <header class="site-header">
    <a href="/" class="brand-link"><img src="/wordmark-glow.png" alt="Tennis Nut" class="brand-wordmark" /></a>
  </header>
  <main class="inv">
    ${body}
    <p class="lang"><a href="/hit?t=${encodeURIComponent(token)}&amp;lang=${t.otherLang}">${t.other}</a></p>
  </main>
  <script>
    document.querySelectorAll("time[data-local]").forEach(function (el) {
      el.textContent = new Intl.DateTimeFormat(document.documentElement.lang, { month: "numeric",
        day: "numeric", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
        .format(new Date(el.dateTime));
    });
    window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
  </script>
  <script defer src="/_vercel/insights/script.js"></script>
</body>
</html>`;
}

async function loadHit(token) {
  const r = await fetch(`${SUPABASE_URL}/rest/v1/rpc/hit_by_token`, {
    method: "POST",
    headers: { apikey: ANON, Authorization: "Bearer " + ANON, "Content-Type": "application/json" },
    body: JSON.stringify({ p_token: token }),
  });
  if (!r.ok) throw new Error(`hit_by_token ${r.status}`);
  return (await r.json())[0] || null;
}

export default async function handler(req, res) {
  const token = String(req.query.t || "");
  const lang = pickLang(req);
  const t = T[lang];
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  // 人數、取消隨時會變，也不該讓 CDN 留著別人的邀請。
  res.setHeader("Cache-Control", "private, no-store");

  const message = (status, title, text) => {
    res.statusCode = status;
    res.end(shell({ t, lang, token, title, desc: text, image: `${SITE}/app-features.png`,
      body: `<section><h1>${h(title)}</h1><p class="sub">${h(text)}</p>
      <div class="links"><a href="/courts-map">${h(t.map)}</a></div></section>` }));
  };

  let hit;
  try {
    hit = /^[0-9a-f]{16}$/.test(token) ? await loadHit(token) : null;
  } catch (e) {
    console.error(e);
    return message(503, t.err, t.errBody);
  }
  // 取消的、開始超過三小時的，hit_by_token 本來就不回。LINE 不替 404 做預覽，所以回 200。
  if (!hit) return message(200, t.gone, t.goneBody);

  // 球場細節是加分：讀不到照樣顯示邀請。
  const court = await rest("courts_with_status?select=country,surface_code,court_count,light,is_indoor" +
    `&id=eq.${hit.court_id}`).then((r) => r[0] || {}).catch(() => ({}));

  const zone = ZONES[court.country];
  const at = when(hit.starts_at, t.locale, zone || "UTC");
  // 「自訂」本身沒有意義，主揪寫的內容在備註裡。
  const note = String(hit.note || "").trim();
  const format = t.formats[hit.format] || note;
  const going = [t.going(hit.participant_count || 0, hit.capacity), t.limits[hit.gender_limit]].filter(Boolean).join(" · ");
  const title = zone ? `${at} · ${hit.court_name}` : hit.court_name;
  const desc = [t.from(hit.host_name), format, t.dur(hit.duration_min), going].filter(Boolean).join(" · ");
  const spec = [hit.court_city, t.surfaces[court.surface_code], court.court_count && t.courts(court.court_count),
    court.light && t.lights, court.is_indoor && t.indoor].filter(Boolean).join(" · ");
  const facts = [[t.play, format], [t.ball, t.balls[hit.ball]]].filter(([, v]) => v);

  res.statusCode = 200;
  res.end(shell({
    t, lang, token, title, desc, image: `${SITE}/courts/${hit.court_id}/og.jpg`,
    body: `<section>
      <p class="from">${h(t.from(hit.host_name))}</p>
      <h1>${zone ? h(at) : `<time data-local datetime="${h(hit.starts_at)}">${h(at)} UTC</time>`}</h1>
      <p class="sub">${h([t.dur(hit.duration_min), going].join(" · "))}</p>
      <dl>${facts.map(([k, v]) => `<dt>${h(k)}</dt><dd>${h(v)}</dd>`).join("")}</dl>
      ${note && note !== format ? `<p class="sub" style="margin-top:12px">${h(note)}</p>` : ""}
      ${hit.beginners_welcome ? `<p class="sub" style="margin-top:12px">🌱 ${h(t.beginners)}</p>` : ""}
    </section>
    <section>
      <h2>${h(hit.court_name)}</h2>
      <p class="sub">${h(spec)}</p>
      <div class="links">
        <a href="https://www.google.com/maps/dir/?api=1&amp;destination=${hit.court_lat},${hit.court_lng}" target="_blank" rel="noopener">${h(t.nav)}</a>
        <a href="/courts/${hit.court_id}">${h(t.court)}</a>
      </div>
    </section>
    <section>
      <p class="reply">${h(t.reply(hit.host_name))}</p>
      ${APP_JOIN ? `<div class="links" style="margin:0 0 14px"><a href="tnsdiaryapp://hit?t=${token}">${h(t.join)}</a></div>` : ""}
      <p class="app">${h(t.app)}</p>
      <div class="badges">
        <a href="${h(APP_STORE)}" target="_blank" rel="noopener"><img src="${t.iosBadge}" alt="${h(t.ios)}" height="46" /></a>
        <a href="${h(PLAY_STORE)}" target="_blank" rel="noopener"><img src="/google-play-badge-en.png" alt="${h(t.android)}" height="46" /></a>
      </div>
    </section>`,
  }));
}
