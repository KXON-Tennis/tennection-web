// 約球邀請頁（hit-invite）與它的預覽圖（hit-invite-og）共用：讀那一場、時區、人數與球友數的寫法。

import { SUPABASE_URL, ANON, HIT_FORMATS, rest, rpcOr } from "./courts.mjs";

// 時間用球場當地的時區。只列全國同一個時區的；其他國家由瀏覽器換成看的人的時區。
export const ZONES = { TW: "Asia/Taipei", HK: "Asia/Hong_Kong", MO: "Asia/Macau", SG: "Asia/Singapore",
  JP: "Asia/Tokyo", KR: "Asia/Seoul", TH: "Asia/Bangkok", MY: "Asia/Kuala_Lumpur" };

export const HIT_LANG = {
  zh: {
    locale: "zh-Hant",
    going: (n, cap) => (cap ? (n >= cap ? `${n}/${cap} 人，已額滿` : `${n}/${cap} 人，還缺 ${cap - n} 人`) : `${n} 人要去`),
    // 預覽圖用的短版：字要大，只講最能讓人回覆的那一句。
    need: (n, cap) => (cap ? (n >= cap ? "已額滿" : `還缺 ${cap - n} 人`) : `${n} 人要去`),
    // 收到的人多半沒聽過 Nut，寫成一看就懂的話（Kayson 12-17）。
    players: (n) => `${n} 位球友在這裡打過球`,
    types: { 2: "單打", 4: "雙打" }, formats: HIT_FORMATS,
  },
  en: {
    locale: "en",
    going: (n, cap) => (cap ? (n >= cap ? `${n}/${cap}, full` : `${n}/${cap} going, ${cap - n} more needed`) : `${n} going`),
    need: (n, cap) => (cap ? (n >= cap ? "Full" : `${cap - n} more needed`) : `${n} going`),
    players: (n) => `${n} players have played here`,
    types: { 2: "Singles", 4: "Doubles" },
    formats: { rally: "Long rallies", crosscourt: "Crosscourt", serve_return: "Serve and return",
      points: "Play points", free: "Just hit" },
  },
};

/** 單打還是雙打。App 的人數上限就是從這個選擇來的（create_hit_sheet `_capacity`：只選單打＝2、
 *  只選雙打＝4），兩種都選或都沒選就沒有上限，這裡也不寫。 */
export const playType = (hit, t) => t.types[hit.capacity] || "";

/** 滿這個數才寫「N 位球友在這裡打過球」：1、2 位寫出來反而像沒人去。 */
const MIN_PLAYERS = 3;

export function when(iso, locale, timeZone) {
  const d = new Date(iso);
  const day = new Intl.DateTimeFormat(locale, { timeZone, month: "numeric", day: "numeric", weekday: "short" }).format(d);
  const time = new Intl.DateTimeFormat(locale, { timeZone, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(d);
  return `${day} ${time}`;
}

/** /hit?t=demo：不用真的開約球（好友會收到推播）就看得到邀請頁和 LINE 預覽長怎樣。球場是真的，
 *  人和時間是假的，永遠是兩天後的 19:00。 */
function demoHit() {
  const d = new Date(Date.now() + 2 * 86400_000 + 8 * 3600_000).toISOString().slice(0, 10);
  return { court_id: 451, court_name: "桃園市中路網球場", court_city: "桃園市", court_lat: 25.004155, court_lng: 121.293962,
    starts_at: `${d}T11:00:00+00:00`, duration_min: 120, format: "rally", ball: "yellow", beginners_welcome: false,
    host_name: "Mia", participant_count: 2, capacity: 4, gender_limit: "any",
    note: "這是示範，不是真的約球。This is a demo." };
}

/** 取消、過期、token 不對都回 null；讀取失敗才丟例外。 */
export async function loadHit(token) {
  if (token === "demo") return demoHit();
  if (!/^[0-9a-f]{16}$/.test(token)) return null;
  const r = await fetch(`${SUPABASE_URL}/rest/v1/rpc/hit_by_token`, {
    method: "POST",
    headers: { apikey: ANON, Authorization: "Bearer " + ANON, "Content-Type": "application/json" },
    body: JSON.stringify({ p_token: token }),
  });
  if (!r.ok) throw new Error(`hit_by_token ${r.status}`);
  return (await r.json())[0] || null;
}

/** 在這座球場打過的球友數；不到 MIN_PLAYERS 或讀不到回 0。只有總數，說不出是誰。 */
export async function nutPlayers(courtId) {
  const rows = await rpcOr("court_footprint_count", { p_court_id: courtId }, []);
  const n = Array.isArray(rows) ? (rows[0]?.total ?? 0) : 0;
  return n >= MIN_PLAYERS ? n : 0;
}

/** 球場細節是加分：讀不到照樣顯示邀請。 */
export const hitCourt = (id) =>
  rest("courts_with_status?select=country,lat,lng,surface_code,court_count,light,is_indoor," +
    `status_light,status_counts,last_reported_at&id=eq.${id}`).then((r) => r[0] || {}).catch(() => ({}));
