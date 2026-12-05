// /courts/<id> —— 一座球場一頁，給搜尋引擎和 AI 讀。
//
// 為什麼在伺服器端組 HTML，而不是像 courts-map 一樣在瀏覽器裡抓資料：
// 爬蟲和 AI 讀的是回應本身，一頁要等 JavaScript 跑完才有內容，對它們來說
// 就是空白頁。場況、封閉期間又會變，所以也不在部署時烤成檔案——CDN 快取
// 十分鐘，過期的先回舊的、背景再更新。
//
// 頁面的分工：資訊在這裡給足（地址、材質、場況、封閉期間），App 給的是
// 網頁做不到的行動——打卡、回報、封場通知。不吹噓，只傳資訊。

import {
  APP_STORE_ID, APP_STORE_URL, PLAY_STORE_URL, ACCESS, CLOSURE_KINDS, COND, HIT_FORMATS,
  SURFACES, VENUE_KINDS, condEntries, courtUrl, distanceM, escapeHtml as h,
  isIndexable, isPlaceholderName, LOCAL_LANG, MAPBOX_TOKEN, rest, rpcOr, statusFresh,
  translateCourtText,
} from "./_lib/courts.mjs";

const COURT_FIELDS = [
  "id", "name", "name_en", "city", "country", "address", "lat", "lng",
  "surface_code", "venue_kind", "court_count", "light", "is_indoor", "access",
  "status_light", "status_text", "status_counts", "last_reported_at",
  "community_verify_count", "is_verified", "hours_text", "opening_notes",
  "pricing_note", "rental", "tel", "website", "booking_url",
].join(",");

const WEEKDAYS = ["日", "一", "二", "三", "四", "五", "六"];

function ago(iso, now) {
  const mins = Math.floor((now - new Date(iso).getTime()) / 60000);
  if (mins < 2) return "剛剛";
  if (mins < 60) return `${mins} 分鐘前`;
  return `${Math.floor(mins / 60)} 小時前`;
}

// starts_on / ends_on 是日期，不是時刻——當成 UTC 午夜讀，才不會被時區推前一天。
function day(ymd) {
  const d = new Date(ymd + "T00:00:00Z");
  return `${d.getUTCMonth() + 1}/${d.getUTCDate()}（${WEEKDAYS[d.getUTCDay()]}）`;
}

function hitWhen(iso) {
  const parts = new Intl.DateTimeFormat("zh-Hant", {
    timeZone: "Asia/Taipei", month: "numeric", day: "numeric",
    weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false,
  }).format(new Date(iso));
  return parts;
}

function kindLabel(c) {
  if (VENUE_KINDS[c.venue_kind]) return VENUE_KINDS[c.venue_kind];
  return "網球場";
}

// 國外球場：原文照舊，下面附中文機器翻譯（tr 是 translate-court-text 的回應）。
function factsList(c, tr = {}) {
  const t = (field) => (tr[field] ? { tr: tr[field] } : {});
  const facts = [];
  if (c.venue_kind === "court" || !c.venue_kind) {
    const s = SURFACES[c.surface_code];
    facts.push(["材質", s || "尚未標示"]);
  }
  if (c.court_count) facts.push(["場地數", `${c.court_count} 面`]);
  if (c.light != null) facts.push(["夜間照明", c.light ? "有" : "沒有"]);
  if (c.is_indoor) facts.push(["室內", "是"]);
  if (ACCESS[c.access]) facts.push(["開放方式", ACCESS[c.access]]);
  if (c.hours_text) facts.push(["開放時間", c.hours_text, t("hours_text")]);
  if (c.pricing_note) facts.push(["費用", c.pricing_note, t("pricing_note")]);
  if (c.rental === "yes") facts.push(["租借", "可租借"]);
  if (c.rental === "no") facts.push(["租借", "不開放租借"]);
  if (c.opening_notes) facts.push(["備註", c.opening_notes, t("opening_notes")]);
  return facts;
}

function jsonLd(c, url) {
  const ld = {
    "@context": "https://schema.org",
    "@type": "SportsActivityLocation",
    name: c.name,
    url,
    sport: "Tennis",
    geo: { "@type": "GeoCoordinates", latitude: c.lat, longitude: c.lng },
  };
  if (c.name_en && c.name_en !== c.name) ld.alternateName = c.name_en;
  if (c.address || c.city) {
    ld.address = { "@type": "PostalAddress", addressCountry: c.country };
    if (c.address) ld.address.streetAddress = c.address;
    if (c.city) ld.address.addressLocality = c.city;
  }
  if (c.tel) ld.telephone = c.tel;
  if (c.website) ld.sameAs = c.website;
  if (c.access === "free") ld.isAccessibleForFree = true;
  if (c.access === "paid") ld.isAccessibleForFree = false;
  const amen = [];
  if (c.court_count) amen.push(["球場數", c.court_count]);
  if (c.light != null) amen.push(["夜間照明", !!c.light]);
  if (c.is_indoor != null) amen.push(["室內", !!c.is_indoor]);
  if (SURFACES[c.surface_code]) amen.push(["材質", SURFACES[c.surface_code]]);
  if (amen.length) {
    ld.amenityFeature = amen.map(([name, value]) =>
      ({ "@type": "LocationFeatureSpecification", name, value }));
  }
  // </script> 不能出現在 JSON 裡面，否則會提前結束這個 script 區塊。
  return JSON.stringify(ld).replace(/</g, "\\u003c");
}

function describe(c) {
  const bits = [];
  if (c.address) bits.push(c.address);
  else if (c.city) bits.push(c.city);
  const s = SURFACES[c.surface_code];
  const spec = [s, c.court_count ? `${c.court_count} 面` : null].filter(Boolean).join(" ");
  if (spec) bits.push(spec);
  if (c.light) bits.push("有夜間照明");
  return `${c.name}：${bits.join("，")}。即時場況與封閉期間由在現場的球友回報。`;
}

function page({ c, now, closures, hits, live, nearby, players, photos = [], tr = {} }) {
  const url = courtUrl(c.id);
  const indexable = isIndexable(c);
  const kind = kindLabel(c);
  const place = `${c.city || ""}${kind}`;
  const title = `${c.name} · ${place} · Tennis Nut`;
  const desc = describe(c);

  // ── 現在 ──
  const fresh = statusFresh(c.status_light, c.last_reported_at, now);
  const entries = fresh ? condEntries(c.status_counts) : [];
  let statusHtml;
  if (entries.length || (fresh && c.status_text)) {
    const body = entries.length
      ? entries.map(([k, v]) =>
          `<span class="cond ${COND[k]?.light || "green"}">${h(COND[k]?.label || k)}` +
          ` <b>${v}</b> 人回報</span>`).join("")
      : `<span class="cond ${h(c.status_light || "green")}">${h(c.status_text)}</span>`;
    statusHtml = `<div class="conds">${body}</div>` +
      `<p class="when">${h(ago(c.last_reported_at, now))}更新</p>`;
  } else {
    statusHtml = `<p class="quiet">目前沒有即時場況。</p>` +
      `<p class="nudge">人在場上嗎？打開 <a href="/install">Tennis Nut App</a> 回報現在的狀況（可使用、客滿、溼滑），` +
      `下一個要來的人就知道。</p>`;
  }
  // 在 LINE 問 Tennis Nut 這座球場（11-28：LINE 是不裝 App 也能用的另一條路）。台灣的球場才放
  // ——LINE 在台灣人人都有；連結打開跟 Nutty 的一對一、先填好這一句（沒加好友 LINE 會先請他加）。
  const askLine = c.country === "TW"
    ? `<p class="nudge line-ask">沒裝 App 的話，也可以<a href="https://line.me/R/oaMessage/${encodeURIComponent("@tennisnut")}/?${encodeURIComponent(`${c.name}現在能打嗎`)}" target="_blank" rel="noopener">在 LINE 問「${h(c.name)}現在能打嗎」</a>。</p>`
    : "";
  const liveHtml = live && live.playing_now > 0
    ? `<p class="live"><span class="pulse"></span>現在 ${live.playing_now} 人在這裡打球</p>`
    : "";

  // ── 封閉期間 ──
  const upcoming = closures
    .filter((x) => x.status !== "rejected" && new Date(x.ends_at).getTime() > now)
    .sort((a, b) => a.starts_on.localeCompare(b.starts_on));
  const closureHtml = upcoming.length
    ? `<ul class="closures">` + upcoming.map((x) => {
        const range = x.starts_on === x.ends_on
          ? day(x.starts_on) : `${day(x.starts_on)} – ${day(x.ends_on)}`;
        const pending = x.status === "confirmed" ? "" : `<span class="pending">球友回報，待確認</span>`;
        return `<li><div class="cl-head"><span class="cl-kind">${h(CLOSURE_KINDS[x.kind] || x.kind)}</span>` +
          `<span class="cl-range">${h(range)}</span>${pending}</div>` +
          (x.note ? `<p>${h(x.note)}</p>` : "") + `</li>`;
      }).join("") + `</ul>`
    : `<p class="quiet">目前沒有已知的封閉期間。</p>`;

  // ── 約球 ──
  const hitsHtml = hits.length
    ? `<section><h2>有人約在這裡</h2><ul class="hits">` + hits.slice(0, 3).map((x) => {
        const n = x.capacity ? `${x.participant_count || 0}/${x.capacity} 人`
                             : `${x.participant_count || 0} 人要去`;
        return `<li><span class="dt">${h(hitWhen(x.starts_at))}</span>` +
          `<span class="meta">${h(HIT_FORMATS[x.format] || x.format || "")}` +
          (x.beginners_welcome ? " · 新手可" : "") + `</span><span class="n">${h(n)}</span></li>`;
      }).join("") + `</ul><p class="nudge">用 <a href="/install">Tennis Nut App</a> 就能報名參加。</p></section>`
    : "";

  // ── 資訊 ──
  const facts = factsList(c, tr);
  const translated = facts.some(([, , x]) => x?.tr);
  const factsHtml = `<dl class="facts">` + facts.map(([k, v, x]) =>
    `<dt>${h(k)}</dt><dd>${h(v)}${x?.tr ? `<span class="tr">${h(x.tr)}</span>` : ""}</dd>`).join("") +
    `</dl>` + (translated ? `<p class="tr-note">機器翻譯</p>` : "");
  const verify = c.community_verify_count > 0
    ? `<p class="verified">✓ ${c.community_verify_count} 位球友在現場確認過這些資料</p>` : "";

  // 官網／預約網址是球友補資料寫進來的：h() 擋得住引號和角括號，擋不住
  // javascript:——只放 http(s) 的。
  const webUrl = (u) => {
    try { return ["http:", "https:"].includes(new URL(u).protocol) ? u : null; }
    catch { return null; }
  };
  const site = webUrl(c.website), booking = webUrl(c.booking_url);
  const contact = [];
  if (c.tel) contact.push(`<a href="tel:${h(c.tel.replace(/[^\d+]/g, ""))}">電話 ${h(c.tel)}</a>`);
  if (site) contact.push(`<a href="${h(site)}" target="_blank" rel="noopener nofollow">官網</a>`);
  if (booking) contact.push(`<a href="${h(booking)}" target="_blank" rel="noopener nofollow">線上預約</a>`);

  // 球友拍的球場照片：只有 AI 看過、沒有人入鏡的（public_court_photos，Kayson 12-05）。
  // 縮圖走 Storage 的轉圖網址，點了開原圖。
  const thumb = (u) => u.includes("/object/public/")
    ? u.replace("/object/public/", "/render/image/public/") + "?width=480&height=360&resize=cover&quality=70"
    : u;
  const photosHtml = photos.length
    ? `<section><h2>球場照片</h2><div class="photos">` + photos.map((p) =>
        `<a href="${h(p.photo_url)}" target="_blank" rel="noopener">` +
        `<img src="${h(thumb(p.photo_url))}" alt="${h(c.name)}的照片" loading="lazy" width="240" height="180" /></a>`
      ).join("") + `</div><p class="nudge">球友在現場拍的。在 <a href="/install">Tennis Nut App</a> 也能上傳這座球場的照片。</p></section>`
    : "";

  const nearbyHtml = nearby.length
    ? `<section><h2>附近的球場</h2><ul class="nearby">` + nearby.map((n) => {
        const meta = [VENUE_KINDS[n.venue_kind] || SURFACES[n.surface_code], n.court_count ? `${n.court_count} 面` : null,
                      n.d < 1000 ? `${Math.round(n.d / 10) * 10} 公尺` : `${(n.d / 1000).toFixed(1)} 公里`]
          .filter(Boolean).join(" · ");
        return `<li><a href="/courts/${n.id}">${h(n.name)}</a><span>${h(meta)}</span></li>`;
      }).join("") + `</ul></section>`
    : "";

  const navUrl = `https://www.google.com/maps/dir/?api=1&destination=${c.lat},${c.lng}`;

  // 衛星空拍（跟 App 球場卡看到的一樣，12-05 Kayson）：一眼看出幾面、在公園哪一角、
  // 旁邊是什麼。權杖綁網域，只有從本站送出的請求（瀏覽器帶 Referer）才放行，
  // 所以不能拿來當 og:image——LINE／FB 的爬蟲不帶 Referer，會拿到 403。
  const ll = `${(+c.lng).toFixed(5)},${(+c.lat).toFixed(5)}`;
  const satUrl = `https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/static/` +
    `pin-l+007c72(${ll})/${ll},17,0/680x340@2x?access_token=${MAPBOX_TOKEN}`;

  return `<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${h(title)}</title>
  <meta name="description" content="${h(desc)}" />
  ${indexable ? "" : `<meta name="robots" content="noindex" />`}
  <meta name="apple-itunes-app" content="app-id=${APP_STORE_ID}" />
  <link rel="canonical" href="${url}" />
  <meta property="og:type" content="place" />
  <meta property="og:title" content="${h(c.name)} · Tennis Nut" />
  <meta property="og:description" content="${h(desc)}" />
  <meta property="og:url" content="${url}" />
  <meta property="og:image" content="${url}/og.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="icon" type="image/png" href="/icon-192.png" sizes="192x192" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <link rel="stylesheet" href="/styles.css" />
  <script type="application/ld+json">${jsonLd(c, url)}</script>
  <style>
    /* body 是 flex column：沒有 width/min-width 的話，這一欄會被最寬的內容撐開，
       再被 body 的 overflow-x: clip 切掉右邊（同 styles.css 的 .container）。 */
    .court { max-width: 680px; width: 100%; min-width: 0; box-sizing: border-box;
             margin: 0 auto; padding: 24px 20px 48px; }
    .crumbs { font-size: 13px; color: var(--text-tertiary); margin-bottom: 10px; }
    .crumbs a { color: var(--text-tertiary); }
    .court h1 { font-size: 28px; line-height: 1.3; margin: 0 0 4px; }
    .court .en { color: var(--text-tertiary); margin: 0 0 6px; font-size: 15px; }
    .court .addr { color: var(--text-secondary); margin: 0 0 14px; }
    .actions { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 8px; }
    .actions a { display: inline-block; padding: 7px 14px; border-radius: 999px;
                 border: 1px solid var(--border); background: var(--surface);
                 font-size: 14px; text-decoration: none; }
    .court section { background: var(--surface); border: 1px solid var(--border);
                     border-radius: 14px; padding: 16px 18px; margin-top: 14px; }
    .court h2 { font-size: 15px; margin: 0 0 10px; color: var(--text-primary); }
    .quiet { color: var(--text-tertiary); margin: 0; }
    .nudge { color: var(--text-secondary); font-size: 14px; margin: 8px 0 0; }
    .when { color: var(--text-tertiary); font-size: 13px; margin: 8px 0 0; }
    .conds { display: flex; flex-wrap: wrap; gap: 6px; }
    .cond { padding: 4px 10px; border-radius: 999px; font-size: 14px; background: var(--tint); }
    .cond.yellow { background: #FFF4D6; color: #7A5A00; }
    .cond.red { background: #FDE4E1; color: #9A2B1E; }
    .live { margin: 0 0 10px; font-weight: 600; display: flex; align-items: center; gap: 8px; }
    .pulse { width: 9px; height: 9px; border-radius: 50%; background: var(--accent); }
    .facts { display: grid; grid-template-columns: max-content 1fr; gap: 6px 16px; margin: 0; }
    .facts dt { color: var(--text-tertiary); }
    .facts dd { margin: 0; color: var(--text-primary); white-space: pre-line; }
    .facts .tr { display: block; margin-top: 2px; color: var(--text-tertiary); font-size: 0.9em; }
    .tr-note { margin: 4px 0 0; color: var(--text-tertiary); font-size: 12px; text-align: right; }
    .verified { color: var(--accent-d); font-size: 14px; margin: 12px 0 0; }
    .players { color: var(--accent-d); font-weight: 600; margin: -6px 0 14px; }
    .photos { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 6px; }
    .photos img { display: block; width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover;
                  border-radius: 8px; background: var(--tint); }
    .nudge a { color: var(--accent-d); font-weight: 600; }
    .closures, .hits, .nearby { list-style: none; margin: 0; padding: 0; }
    .closures li + li, .hits li + li, .nearby li + li { border-top: 1px solid var(--border);
                                                        margin-top: 10px; padding-top: 10px; }
    .cl-head { display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; }
    .cl-kind { font-weight: 700; color: #9A2B1E; }
    .pending { font-size: 12px; color: var(--text-tertiary); }
    .closures p { margin: 4px 0 0; color: var(--text-secondary); font-size: 14px; }
    .hits li { display: flex; flex-wrap: wrap; gap: 4px 12px; }
    .hits .dt { font-weight: 600; }
    .hits .meta { color: var(--text-secondary); }
    .hits .n { margin-left: auto; color: var(--text-tertiary); }
    .sat { display: block; margin: 14px 0 0; border-radius: 14px; overflow: hidden;
           border: 1px solid var(--border); aspect-ratio: 2 / 1; background: var(--tint); }
    .sat img { display: block; width: 100%; height: 100%; object-fit: cover; }
    .nearby li { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 12px; }
    .nearby span { color: var(--text-tertiary); font-size: 14px; }
    .app { background: var(--tint) !important; border-color: var(--accent-soft) !important; }
    .app p { margin: 0 0 10px; color: var(--text-secondary); }
    .app .badge img { display: block; height: 46px; width: auto; }
    .app .badges { display: flex; flex-wrap: wrap; gap: 10px; }
    .app .line-alt { margin: 12px 0 0; font-size: 14px; }
    .app .line-alt a, .line-ask a { color: var(--accent-d); font-weight: 600; }
  </style>
</head>
<body>
  <header class="site-header">
    <a href="/" class="brand-link">
      <img src="/wordmark-glow.png" alt="Tennis Nut" class="brand-wordmark" />
    </a>
    <nav>
      <a href="/install">下載</a>
      <a href="/courts-map">球場地圖</a>
      <a href="/merch">周邊</a>
      <a href="/blog">Blog</a>
    </nav>
  </header>

  <main class="court">
    <div class="crumbs"><a href="/courts-map">球場地圖</a>${c.country === "TW"
      ? ` › <a href="/courts/tw">台灣</a>${c.city ? ` › <a href="/courts/tw/${encodeURIComponent(c.city)}">${h(c.city)}</a>` : ""}`
      : (c.city ? ` › ${h(c.city)}` : "")}</div>
    <h1>${h(c.name)}</h1>
    ${c.name_en && c.name_en !== c.name && !isPlaceholderName(c.name_en) ? `<p class="en">${h(c.name_en)}</p>` : ""}
    <p class="addr">${h(c.address || c.city || "")}</p>
    ${players > 0 ? `<p class="players">${players} 位球友在這裡打過球</p>` : ""}
    <div class="actions">
      <a href="${navUrl}" target="_blank" rel="noopener">導航</a>
      <a href="/courts-map?court=${c.id}">在地圖上看</a>
      ${contact.join("\n      ")}
    </div>

    <a class="sat" href="/courts-map?court=${c.id}" aria-label="在球場地圖上看${h(c.name)}">
      <img src="${satUrl}" alt="${h(c.name)}的衛星空拍" width="680" height="340"
           loading="lazy" referrerpolicy="strict-origin-when-cross-origin" />
    </a>

    <section>
      <h2>現在的場況</h2>
      ${liveHtml}
      ${statusHtml}
      ${askLine}
    </section>

    <section>
      <h2>封閉期間</h2>
      ${closureHtml}
      <p class="nudge">在 <a href="/install">Tennis Nut App</a> 把這座球場加入最愛，有封場或比賽時會通知你。</p>
    </section>

    ${hitsHtml}

    ${photosHtml}

    <section>
      <h2>球場資訊</h2>
      ${factsHtml}
      ${verify}
    </section>

    <section class="app">
      <h2>在這裡打卡，看見更多球友與即時場況</h2>
      <p>${players > 0
        ? `已經有 ${players} 位球友在這裡打卡。`
        : "還沒有人在這裡打卡過。"}用 Tennis Nut 在這座球場打卡，記下這一場；之後就看得到還有誰常在這裡打球。把它加入最愛，有人回報場況或封場時會通知你。</p>
      <div class="badges">
        <a class="badge" href="${APP_STORE_URL}" target="_blank" rel="noopener" aria-label="從 App Store 下載 Tennis Nut">
          <img src="/app-store-badge-zh-tw.svg" alt="從 App Store 下載" width="138" height="46" />
        </a>
        <a class="badge" href="${PLAY_STORE_URL}" target="_blank" rel="noopener" aria-label="在 Google Play 下載 Tennis Nut">
          <img src="/google-play-badge-en.png" alt="在 Google Play 下載" width="154" height="46" />
        </a>
      </div>
      ${c.country === "TW"
        ? `<p class="line-alt">也可以不裝 App：<a href="https://line.me/R/ti/p/${encodeURIComponent("@tennisnut")}" target="_blank" rel="noopener">在 LINE 加 Tennis Nut</a>，在球場上一樣能回報場況、記下這一場。<a href="/line">在 LINE 怎麼用</a></p>`
        : ""}
    </section>

    ${nearbyHtml}
  </main>

  <footer>
    <div class="footer-inner">
      <div class="footer-text">
        <a href="/blog">Blog</a>·
        <a href="/privacy">隱私權政策</a>·
        <a href="/terms">服務條款</a>
        <div style="margin-top: 12px;">© 2026 Tennis Nut · KXON</div>
      </div>
    </div>
  </footer>
</body>
</html>`;
}

function notFound(res) {
  res.statusCode = 404;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Cache-Control", "public, s-maxage=300");
  res.end(`<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="robots" content="noindex" /><title>找不到這座球場 · Tennis Nut</title>
<link rel="stylesheet" href="/styles.css" /></head><body>
<main style="max-width:680px;margin:0 auto;padding:48px 20px">
<h1>找不到這座球場</h1><p>它可能已經被標記為廢棄。到 <a href="/courts-map">球場地圖</a> 找附近的球場。</p>
</main></body></html>`);
}

export default async function handler(req, res) {
  const id = Number.parseInt(String(req.query.id || ""), 10);
  if (!Number.isFinite(id) || id <= 0) return notFound(res);

  let c;
  try {
    // 從 view 讀：廢棄的球場在這裡就被濾掉了，跟 App 和地圖看到的是同一份。
    const rows = await rest(`courts_with_status?id=eq.${id}&select=${COURT_FIELDS}`);
    c = rows[0];
  } catch (e) {
    res.statusCode = 503;
    res.setHeader("Cache-Control", "no-store");
    return res.end("暫時讀不到球場資料，請稍後再試。");
  }
  if (!c || c.lat == null || c.lng == null) return notFound(res);

  const box = 0.03; // 約 3 公里見方
  const needsTr = LOCAL_LANG[c.country] && LOCAL_LANG[c.country] !== "zh" &&
    (c.hours_text || c.pricing_note || c.opening_notes);
  const [closures, hits, live, around, footprints, photos, tr] = await Promise.all([
    rpcOr("court_closures_for", { p_court_ids: [id] }, []),
    rpcOr("public_hits_at_court", { p_court_id: id }, []),
    rpcOr("court_live_activity", { p_court_id: id }, []),
    rest(`courts_with_status?select=id,name,venue_kind,surface_code,court_count,lat,lng` +
         `&lat=gte.${c.lat - box}&lat=lte.${c.lat + box}` +
         `&lng=gte.${c.lng - box}&lng=lte.${c.lng + box}&id=neq.${id}&limit=200`).catch(() => []),
    // 只有總數，說不出任何人是誰（20261004191116 開給 anon）。
    rpcOr("court_footprint_count", { p_court_id: id }, []),
    rpcOr("public_court_photos", { p_court_id: id }, []),
    needsTr ? translateCourtText(id, "zh") : {},
  ]);

  const nearby = around
    .map((n) => ({ ...n, d: distanceM(c.lat, c.lng, n.lat, n.lng) }))
    .sort((a, b) => a.d - b.d)
    .slice(0, 6);

  const html = page({
    c, now: Date.now(), tr: tr && typeof tr === "object" && !tr.error ? tr : {},
    closures: Array.isArray(closures) ? closures : [],
    hits: Array.isArray(hits) ? hits : [],
    live: Array.isArray(live) ? live[0] : null,
    nearby,
    photos: Array.isArray(photos) ? photos : [],
    players: Array.isArray(footprints) ? (footprints[0]?.total ?? 0) : 0,
  });

  res.statusCode = 200;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  // 十分鐘內的請求共用一份；過期後先回舊的、背景重組。場況的有效期是兩小時，
  // 十分鐘的落差不改變它說的事。
  res.setHeader("Cache-Control", "public, s-maxage=600, stale-while-revalidate=3600");
  res.end(html);
}
