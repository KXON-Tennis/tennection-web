// /invite/og.jpg?t=<token> —— 約球邀請傳到 LINE 時的預覽圖：球場空拍上面疊時間、球場、單打或雙打、
// 還缺幾人（Kayson 12-17）。在聊天室裡只有手掌寬，所以就三行。幾位球友打過放右上角，跟人數分開，
// 免得「還缺 2 人 · 3 位球友」被看成已經有 3 個人要來。
//
// LINE 會留著傳出去那一刻的圖，之後有人報名圖不會變；點進去的頁面才是即時的。
// 任何一步失敗都退回球場空拍（/courts/<id>/og.jpg），不讓預覽變成空白。

import { ImageResponse } from "@vercel/og";
import sharp from "sharp";
import { MAPBOX_TOKEN, SITE } from "./_lib/courts.mjs";
import { HIT_LANG, ZONES, hitCourt, loadHit, nutPlayers, playType, when } from "./_lib/hit-invite.mjs";

// 漸層蓋住了空拍圖自己的 Mapbox 標誌，出處另外寫上。
const CREDIT = "© Mapbox © Maxar";
const FONT_CSS = "https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@700&text=";

// 只抓這張圖用到的那幾個字（整套中文字型 5 MB 以上）。不帶瀏覽器 UA，Google 才給 TTF。
async function font(text) {
  const css = await fetch(FONT_CSS + encodeURIComponent([...new Set(text)].join("")),
    { signal: AbortSignal.timeout(4000) }).then((r) => r.text());
  const url = css.match(/src: url\(([^)]+)\) format\('(?:truetype|opentype)'\)/)?.[1];
  if (!url) throw new Error("no font");
  return fetch(url, { signal: AbortSignal.timeout(4000) }).then((r) => r.arrayBuffer());
}

async function dataUri(url, headers) {
  const r = await fetch(url, { headers, signal: AbortSignal.timeout(5000) });
  if (!r.ok) throw new Error(`image ${r.status}`);
  return `data:${r.headers.get("content-type")};base64,${Buffer.from(await r.arrayBuffer()).toString("base64")}`;
}

const el = (type, style, children, props = {}) => ({ type, props: { style, children, ...props } });

export default async function handler(req, res) {
  const token = String(req.query.t || "");
  const t = HIT_LANG[req.query.lang === "en" ? "en" : "zh"];
  const fallback = (to) => {
    res.statusCode = 302;
    res.setHeader("Location", to);
    res.setHeader("Cache-Control", "no-store");
    res.end();
  };

  let hit = null;
  try { hit = await loadHit(token); } catch (e) { console.error(e); }
  if (!hit) return fallback(`${SITE}/app-features.png`);

  try {
    const [court, players] = await Promise.all([hitCourt(hit.court_id), nutPlayers(hit.court_id)]);
    const zone = ZONES[court.country];
    // 不知道當地時區就不寫時間，寧可少一行也不要寫錯。
    const at = zone ? when(hit.starts_at, t.locale, zone) : "";
    const foot = [playType(hit, t) || t.formats[hit.format], t.need(hit.participant_count || 0, hit.capacity)]
      .filter(Boolean).join(" · ");
    const been = players ? t.players(players) : "";
    const at6 = (n) => (+n).toFixed(5);
    const [bg, logo, data] = await Promise.all([
      // 圖釘往上移：下半張是字。
      dataUri("https://api.mapbox.com/styles/v1/mapbox/satellite-v9/static/" +
        `${at6(hit.court_lng)},${at6(hit.court_lat - 0.0003)},18,0/1200x630?access_token=${MAPBOX_TOKEN}`,
        { Referer: `${SITE}/invite` }),
      dataUri(`${SITE}/wordmark-glow.png`),
      font(at + hit.court_name + foot + been + CREDIT + "…"),
    ]);

    const image = new ImageResponse(
      el("div", { display: "flex", width: "100%", height: "100%", position: "relative", fontFamily: "N" }, [
        el("img", { position: "absolute", top: 0, left: 0 }, undefined, { src: bg, width: 1200, height: 630 }),
        el("div", { position: "absolute", top: 0, left: 0, width: 1200, height: 630, display: "flex",
          backgroundImage: "linear-gradient(180deg, rgba(0,40,37,0.15) 0%, rgba(0,40,37,0.35) 35%, rgba(0,40,37,0.94) 72%)" }),
        el("img", { position: "absolute", top: 36, left: 48 }, undefined, { src: logo, width: 244, height: 72 }),
        been && el("div", { position: "absolute", top: 44, right: 48, display: "flex", padding: "10px 24px", borderRadius: 999,
          background: "rgba(0,40,37,0.82)", color: "#fff", fontSize: 32, lineHeight: 1.3 }, been),
        el("div", { position: "absolute", left: 56, right: 56, bottom: 44, display: "flex", flexDirection: "column", color: "#fff" }, [
          at && el("div", { display: "flex", fontSize: 92, lineHeight: 1.2 }, at),
          el("div", { display: "block", fontSize: 58, lineHeight: 1.35, lineClamp: 1 }, hit.court_name),
          el("div", { display: "flex", fontSize: 54, lineHeight: 1.35, marginTop: 8, color: "#DDF247" }, foot),
        ].filter(Boolean)),
        el("div", { position: "absolute", right: 20, bottom: 12, display: "flex", fontSize: 16, color: "rgba(255,255,255,0.6)" }, CREDIT),
      ].filter(Boolean)),
      { width: 1200, height: 630, fonts: [{ name: "N", data, weight: 700 }] },
    );
    // PNG 有 1.6 MB，有些聊天軟體會放棄抓；轉成 JPG 大約十分之一。
    const jpg = await sharp(Buffer.from(await image.arrayBuffer())).jpeg({ quality: 84 }).toBuffer();
    res.statusCode = 200;
    res.setHeader("Content-Type", "image/jpeg");
    res.setHeader("Cache-Control", "public, max-age=60, s-maxage=60");
    res.end(jpg);
  } catch (e) {
    console.error(e);
    fallback(`${SITE}/courts/${hit.court_id}/og.jpg`);
  }
}
