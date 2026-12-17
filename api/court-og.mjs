// /courts/<id>/og.jpg —— 分享到 LINE、FB 時預覽卡上的圖：這座球場的衛星空拍。
//
// 原本每座球場共用同一張插畫（share-court.jpg），Kayson 12-05 看到竹林的預覽卡
// 是一座不相干的藍色球場。空拍跟頁面上那張同一種，但爬蟲不帶 Referer，綁網域的
// 權杖直接給它會 403——所以由這裡（我們自己的伺服器）替它跟 Mapbox 要，再快取。

import { MAPBOX_TOKEN, SITE, rest } from "./_lib/courts.mjs";

export default async function handler(req, res) {
  const id = Number.parseInt(String(req.query.id || ""), 10);
  const fallback = () => {
    res.statusCode = 302;
    res.setHeader("Location", `${SITE}/share-court.jpg`);
    res.setHeader("Cache-Control", "public, s-maxage=300");
    res.end();
  };
  if (!Number.isFinite(id) || id <= 0) return fallback();
  let c;
  try {
    c = (await rest(`courts_with_status?id=eq.${id}&select=lat,lng`))[0];
  } catch { return fallback(); }
  if (!c || c.lat == null || c.lng == null) return fallback();

  const ll = `${(+c.lng).toFixed(5)},${(+c.lat).toFixed(5)}`;
  // ?close=1：約球邀請頁用的近一倍、沒有圖釘和路名的版本（Kayson 12-17：原本拉太遠）。
  const view = req.query.close === "1"
    ? `satellite-v9/static/${ll},18,0`
    : `satellite-streets-v12/static/pin-l+007c72(${ll})/${ll},17,0`;
  const url = `https://api.mapbox.com/styles/v1/mapbox/${view}/1200x630?access_token=${MAPBOX_TOKEN}`;
  const r = await fetch(url, { headers: { Referer: `${SITE}/courts/${id}` } }).catch(() => null);
  if (!r || !r.ok) return fallback();

  res.statusCode = 200;
  res.setHeader("Content-Type", r.headers.get("content-type") || "image/jpeg");
  // 球場不會搬家：CDN 留一週。
  res.setHeader("Cache-Control", "public, max-age=86400, s-maxage=604800");
  res.end(Buffer.from(await r.arrayBuffer()));
}
