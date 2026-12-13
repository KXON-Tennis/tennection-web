"""Rewrite the <style> and <article> of tennection-web merch.html / en/merch.html
from one data set so both languages stay in step."""
import re, sys, html, json
from urllib.parse import quote

WEB = '/Users/kaysoncho/dev/tennection-web'

STYLE = """  <style>
    .merch-lede { font-size: 17px; }
    .merch-hero { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; object-position: 95% 50%;
                  border-radius: 16px; display: block; margin: 14px 0 8px; }
    .product { display: grid; grid-template-columns: 1.1fr 1fr; gap: 28px; align-items: start;
               padding: 36px 0; border-top: 1px solid #E4E6E0; }
    .product:first-of-type { margin-top: 28px; }
    .gallery-main { width: 100%; display: block; border-radius: 14px; background: #EFEFEA; object-fit: cover; }
    .thumbs { display: flex; gap: 8px; margin-top: 10px; flex-wrap: wrap; }
    .thumbs button { padding: 0; border: 2px solid transparent; border-radius: 10px; background: none;
                     cursor: pointer; width: 60px; height: 60px; overflow: hidden; }
    .thumbs button[aria-pressed="true"] { border-color: var(--accent); }
    .thumbs img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .render-note { font-size: 12px; color: var(--text-secondary); margin: 8px 0 0; }
    .p-name { margin: 0 0 8px; font-size: 22px; line-height: 1.3; }
    .status { display: inline-block; font-size: 12px; font-weight: 700; padding: 3px 10px;
              border-radius: 999px; background: #E3F1EF; color: #007C72; }
    .status.live { background: #007C72; color: #fff; }
    .status.soon { background: #fff; color: #7A817C; border: 1px dashed #B8BDB9; }
    .card.soon .c-img { opacity: .62; filter: grayscale(.35); }
    .soon-note { margin: 22px 0 0; padding: 12px 14px; border-radius: 12px; background: #F0F1EE; color: #5F6662; font-size: 14.5px; }
    .price { margin: 18px 0 2px; font-size: 30px; font-weight: 800; color: var(--text, #1d2420); letter-spacing: -0.5px; }
    .price small { font-size: 14px; font-weight: 600; color: var(--text-secondary); margin-left: 4px; }
    .nut-deal { margin: 0; color: #007C72; font-weight: 600; font-size: 15px; }
    .p-desc { margin: 14px 0 0; font-size: 15px; line-height: 1.7; }
    .specs { margin: 18px 0 0; padding: 0; list-style: none; border-top: 1px solid #E4E6E0; }
    .specs li { padding: 9px 0; border-bottom: 1px solid #E4E6E0; font-size: 15px; display: flex; gap: 12px; }
    .specs li b { flex: 0 0 5.5em; color: var(--text-secondary); font-weight: 600; }
    .sizes { margin: 12px 0 0; font-size: 14px; }
    .sizes summary { cursor: pointer; color: #007C72; font-weight: 600; }
    .sizes table { border-collapse: collapse; margin-top: 8px; width: 100%; }
    .sizes th, .sizes td { padding: 5px 6px; text-align: center; border-bottom: 1px solid #E4E6E0; }
    .sizes th { color: var(--text-secondary); font-weight: 600; }
    .cta { display: inline-block; margin-top: 20px; padding: 11px 22px; border-radius: 999px;
           background: #007C72; color: #fff !important; font-weight: 700; text-decoration: none; }
    .cta:hover { background: #00695F; }
    .cta-row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 20px; }
    .cta-row .cta { margin-top: 0; }
    .cta.ghost { background: #fff; color: #007C72 !important; border: 1.5px solid #007C72; cursor: pointer; font: inherit; font-weight: 700; }
    .cta.ghost:hover { background: #EEF7F5; }
    .gs { margin-top: 16px; padding: 16px; border-radius: 14px; background: #F1F5F2; display: grid; gap: 10px; }
    .gs[hidden] { display: none; }
    .gs label { display: grid; gap: 4px; font-size: 14px; color: var(--text-secondary); }
    .gs input, .gs select { font: inherit; padding: 9px 10px; border: 1px solid #D5DAD3; border-radius: 10px; background: #fff; color: inherit; }
    .gs .gs-lines { display: grid; gap: 8px; }
    .gs .gs-line { display: grid; grid-template-columns: 1fr 1fr 76px; gap: 8px; }
    .gs .gs-line.nosize { grid-template-columns: 1fr 76px; }
    .gs .gs-add { justify-self: start; background: none; border: 0; color: #007C72; font: inherit; font-weight: 600; cursor: pointer; padding: 0; }
    .gs .gs-hint { font-size: 13px; color: var(--text-secondary); margin: 0; }
    .gs .gs-msg { font-weight: 600; margin: 0; }
    .gs .gs-msg.err { color: #B3261E; }
    .gs .gs-msg.ok { color: #007C72; }
    .how { margin-top: 12px; padding: 24px; border-radius: 16px; background: #F1F5F2; }
    .how h2 { margin-top: 0; }
    .how ol { padding-left: 1.3em; margin: 8px 0 0; }
    .how li { margin: 6px 0; }
    /* 兩個商店徽章並排（Kayson 12-05）：窄螢幕一起等比縮小，不換行。
       flex-basis 用各自的原寬，縮的比例相同，高度維持一致。 */
    .as-badge-wrap { margin: 18px 0 0; display: flex; gap: 8px; flex-wrap: nowrap; align-items: flex-start; }
    .as-badge { display: block; flex: 0 1 150px; min-width: 0; }
    .as-badge + .as-badge { flex-basis: 168px; }
    .as-badge img { display: block; width: 100%; height: auto; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin: 28px 0 36px; }
    .card { display: flex; flex-direction: column; text-decoration: none; color: inherit; background: #fff;
            border: 1px solid #E4E6E0; border-radius: 14px; overflow: hidden;
            transition: box-shadow .15s, transform .15s; }
    .card:hover { box-shadow: 0 8px 24px rgba(0,0,0,.08); transform: translateY(-2px); }
    .card:focus-visible { outline: 3px solid #007C72; outline-offset: 2px; }
    .c-img { width: 100%; aspect-ratio: 4 / 3; object-fit: cover; display: block; margin: 0 !important;
             border-radius: 0; background: #EFEFEA; }
    .c-img.contain { object-fit: contain; background: #fff; padding: 10px; box-sizing: border-box; }
    .c-body { padding: 12px 14px 16px; }
    .guide .card .c-name { margin: 0 0 8px; padding: 0; border: none; font-size: 16px; line-height: 1.35; }
    .c-price { margin: 10px 0 0; font-size: 18px; font-weight: 800; color: var(--text, #1d2420); }
    .c-price small { font-size: 12px; font-weight: 600; color: var(--text-secondary); margin-left: 3px; }
    .c-price.tbd { font-size: 14px; font-weight: 600; color: var(--text-secondary); }
    .c-count { margin: 6px 0 0; font-size: 12.5px; color: var(--text-secondary); }
    .p-count { display: inline-block; margin: 0 0 0 10px; font-size: 13px; color: var(--text-secondary); vertical-align: middle; }
    .c-deal { margin: 2px 0 0; font-size: 12.5px; font-weight: 600; color: #007C72; }
    dialog.pd { width: min(940px, calc(100% - 32px)); max-height: calc(100% - 48px); border: none;
                border-radius: 18px; padding: 0 28px 28px; background: var(--bg, #FAFAF7); }
    dialog.pd:focus, dialog.pd:focus-visible { outline: none; }
    dialog.pd::backdrop { background: rgba(20, 30, 25, .5); }
    .pd .product { border-top: none; margin: 0; padding: 8px 0 0; }
    .pd-bar { position: sticky; top: 0; display: flex; justify-content: flex-end; padding: 14px 0 0;
              margin-right: -14px; z-index: 1; pointer-events: none; }
    .pd-close { pointer-events: auto; width: 38px; height: 38px; border-radius: 50%; border: none; cursor: pointer;
                background: #E9EEEA; color: #1d2420; font-size: 22px; line-height: 38px; }
    .pd-close:hover { background: #DCE4DE; }
    body.pd-open { overflow: hidden; }
    @media (max-width: 820px) {
      .grid { grid-template-columns: repeat(2, 1fr); gap: 12px; }
      .c-body { padding: 10px 12px 14px; }
      .guide .card .c-name { font-size: 15px; }
    }
    @media (max-width: 640px) {
      .product { grid-template-columns: 1fr; gap: 16px; padding: 28px 0; }
      .price { font-size: 26px; }
      dialog.pd { width: 100%; max-width: 100%; height: 100%; max-height: 100%; margin: 0;
                  border-radius: 0; padding: 0 18px 28px; }
      .pd-bar { margin-right: -6px; }
    }
  </style>"""

T = {
 'zh': dict(
  h1='Tennis Nut 周邊',
  lede='Tennis Nut 的堅果，能在球場打球、回報球場資訊獲得，除了用於專家諮詢。現在這些堅果可以換實體的東西，寄到你家。',
  hero_alt='Tennis Nut 周邊平放在藍色球場上：外套、排汗衫、毛帽、娃娃吊飾、鑰匙圈與貼紙',
  live='開放兌換', signup='開放登記', funding='募資籌備中', count='已有 {n} 人登記', tbd='售價打樣後公布', nuts_ok='可用堅果折抵', close='關閉',
  render='設計圖，打樣後會換成實拍。',
  cta_live='到 App 兌換', cta_signup='用 App 登記', cta_guest='沒有 App？用 Email 登記',
  gs_name='名字', gs_email='Email（開放付款時通知你）', gs_region='地區', gs_regions=[('TW','台灣'),('HK','香港'),('OT','其他')],
  gs_color='顏色', gs_size='尺寸', gs_qty='件數', gs_add='＋ 再加一個顏色／尺寸', gs_note='備註（選填）', gs_send='送出登記',
  gs_hint='有 App 的話請在 App 登記就好，不用兩邊都登記。登記不用付錢。開放付款時會寄信給你，香港與其他地區也能刷卡付款，到時候再決定要不要買。',
  gs_hints={'tee_dryfit':'有 App 的話請在 App 登記就好（可用堅果折抵），不用兩邊都登記。第一批預購：登記後我們會把付款連結寄到你的 Email，12/18（五）前付款就完成，截止後統一生產。'},
  gs_oks={'tee_dryfit':'登記好了！付款連結會寄到 {email}，12/18（五）前付款就完成。寄件者是「Tennis Nut 周邊」，沒看到請找一下垃圾郵件匣。同一個 Email 再送一次，會覆蓋原訂單。'},
  gs_ok='登記好了！開放付款時會寄信到 {email}，寄件者是「Tennis Nut 周邊」，沒看到請找一下垃圾郵件匣。同一個 Email 再送一次，會覆蓋原訂單。', gs_err='沒送出去：', gs_errs={'bad_email':'Email 格式不對','bad_name':'請填名字','merch_limit_reached':'一個人最多 20 件','merch_unavailable':'這個品項目前沒有開放登記','no_qty':'至少填一件'},
  sizes='尺寸表（cm）', size='尺寸', chest='胸寬', length='衣長',
  color='顏色',
  how_h='怎麼換、怎麼登記',
  how=['打開 App：<b>我的堅果 → 堅果用途 → Tennis Nut 周邊</b>。',
       '貼紙直接用堅果換，填地址就寄出。',
       '排汗衫第一批預購中：在 App 登記顏色、尺寸和件數，付款連結會傳到「與開發者的對話」，12/18（五）前付款就完成（可用堅果折抵）。吊飾、娃娃先登記想要幾件，不用付錢，數量夠了才開放預購。',
       '沒有 App 也能登記：打開商品，按「沒有 App？用 Email 登記」，填名字、Email 和想要的顏色尺寸。香港與其他地區的球友也可以。開放付款時寄信通知你。'],
  as_aria='從 App Store 下載 Tennis Nut', as_alt='從 App Store 下載',
  gp_aria='在 Google Play 下載 Tennis Nut', gp_alt='在 Google Play 下載',
  foot='想要別的顏色或品項？寄信到 <a href="mailto:kaysoncho@gmail.com">kaysoncho@gmail.com</a> 跟我們說。',
 ),
 'en': dict(
  h1='Tennis Nut merch',
  lede='You earn nuts in Tennis Nut by playing at courts and reporting court info, and they already go toward expert consultations. Now they also get you real things, mailed to you.',
  hero_alt='Tennis Nut merch laid out on a blue court: jacket, tees, beanies, plush charm, keychain and stickers',
  live='Available now', signup='Open for sign-ups', funding='Crowdfunding in prep', count='{n} signed up so far', tbd='Price after sampling', nuts_ok='Nuts can take money off', close='Close',
  render='Design renders. We\'ll swap in photos once samples are made.',
  cta_live='Trade in the app', cta_signup='Sign up in the app', cta_guest='No app? Sign up with email',
  gs_name='Name', gs_email='Email (we\'ll tell you when payment opens)', gs_region='Where you are', gs_regions=[('TW','Taiwan'),('HK','Hong Kong'),('OT','Elsewhere')],
  gs_color='Colour', gs_size='Size', gs_qty='Qty', gs_add='+ Add another colour / size', gs_note='Note (optional)', gs_send='Sign up',
  gs_hint='Already have the app? Sign up there instead — no need to do both. Signing up is free. When payment opens we\'ll email you; cards work from Hong Kong and elsewhere too. You decide then.',
  gs_hints={'tee_dryfit':'Already have the app? Sign up there instead (you can use nuts for money off) — no need to do both. First-batch pre-order: we\'ll email your payment link after you sign up; pay by Fri 12/18 and you\'re done. Production starts after the deadline.'},
  gs_oks={'tee_dryfit':'You\'re signed up! We\'ll email your payment link to {email}; pay by Fri 12/18. It comes from "Tennis Nut 周邊" — if you don\'t see it, check your junk/spam folder. Sending again with the same email replaces your previous order.'},
  gs_ok='You\'re signed up! We\'ll email {email} when payment opens. It comes from "Tennis Nut 周邊" — if you don\'t see it, check your junk/spam folder. Sending again with the same email replaces your previous order.', gs_err='Didn\'t go through: ', gs_errs={'bad_email':'Check the email address','bad_name':'Please add your name','merch_limit_reached':'Up to 20 pieces per person','merch_unavailable':'This item isn\'t open for sign-ups right now','no_qty':'Add at least one'},
  sizes='Size chart (cm)', size='Size', chest='Chest width', length='Length',
  color='Colour',
  how_h='How to trade or sign up',
  how=['Open the app: <b>My nuts → What nuts are for → Tennis Nut merch</b>.',
       'Stickers: trade nuts, add your address, and we mail it.',
       'Tee: first-batch pre-orders are open. Sign up in the app with colours, sizes and quantities; your payment link arrives in Chat with the developer. Pay by Fri 12/18 (nuts can take money off). Keychain and plush: sign up for how many you want, free; pre-orders open once enough people sign up.',
       'No app? Open an item and tap <b>No app? Sign up with email</b> — add your name, email and the colour and size you want. Players in Hong Kong and elsewhere are welcome. We\'ll email you when payment opens.'],
  as_aria='Download Tennis Nut on the App Store', as_alt='Download on the App Store',
  gp_aria='Get Tennis Nut on Google Play', gp_alt='Get it on Google Play',
  foot='Want another colour or item? Email us at <a href="mailto:kaysoncho@gmail.com">kaysoncho@gmail.com</a>.',
 ),
}

SIZES = [('XS',46.5,64),('S',49.5,67),('M',52,69.5),('L',54.5,72),('XL',56.5,75),('2L',59,78),('3L',61.5,79.5),('4L',64.5,81)]  # 12-11 同 merch_planned.size_chart

PRODUCTS = [
 dict(id='stickers', live=True, card_contain=True, ratio='835 / 900', render=False,
      name={'zh':'Tennis Nut 貼紙','en':'Tennis Nut stickers'},
      price={'zh':'150 顆堅果<small>一張</small>','en':'150 nuts<small>each</small>'},
      deal={'zh':'不用付錢，寄到你家','en':'No money needed. Mailed to you.'},
      imgs=[('sticker_t_teal.jpg',{'zh':'綠','en':'Green'}),('sticker_t_white.jpg',{'zh':'白','en':'White'})],
      specs={'zh':[('款式','綠、白兩款，各自限量'),('堅果','打球、回報賺的才算，註冊禮不算'),('寄送','台灣地址')],
             'en':[('Designs','Green and white, each limited'),('Nuts','Only nuts earned by playing and reporting; not the welcome bonus'),('Shipping','Taiwan addresses')]}),
 # Nutty LINE 貼圖（12-12 上架）：Kayson 自己畫的，在 LINE 貼圖小舖賣，不走堅果兌換。
 # 貼圖上的字是中文，只出中文頁（首頁底部連結也只放中文）。
 dict(id='line-daily', live=True, langs=('zh',), ratio='4 / 3', render=False,
      name={'zh':'Nutty LINE 貼圖・網球日常'}, card_name={'zh':'Nutty 貼圖・網球日常'},
      status={'zh':'LINE 販售中'}, thumbs_label={'zh':'預覽'},
      price={'zh':'NT$42<small>一套 24 張</small>'},
      deal={'zh':'收到、謝謝、約球嗎、缺一位、搶到場、誰帶球…不打網球也用得到'},
      imgs=[('line_sticker_daily.jpg',{'zh':'精選'}),('line_sticker_daily_all.jpg',{'zh':'全部 24 張'})],
      specs={'zh':[('內容','24 張靜態貼圖，主角是 Tennis Nut 的 Nutty'),('購買','LINE 貼圖小舖，買了在 LINE 聊天就能用'),('App 裡','Tennis Nut 的聊天也有 Nutty 貼圖，用堅果解鎖')]},
      buy=('https://line.me/S/sticker/38659537', {'zh':'在 LINE 貼圖小舖看'})),
 # Nutty LINE 貼圖（12-12 上架）：Kayson 自己畫的，在 LINE 貼圖小舖賣，不走堅果兌換。
 # 貼圖上的字是中文，只出中文頁（首頁底部連結也只放中文）。
 dict(id='line-quotes', live=True, langs=('zh',), ratio='4 / 3', render=False,
      name={'zh':'Nutty LINE 貼圖・網球語錄'}, card_name={'zh':'Nutty 貼圖・網球語錄'},
      status={'zh':'LINE 販售中'}, thumbs_label={'zh':'預覽'},
      price={'zh':'NT$42<small>一套 24 張</small>'},
      deal={'zh':'玻璃人、聲波攻擊、單反必須繼續存在、想抽爆對面…打球的都懂'},
      imgs=[('line_sticker_quotes.jpg',{'zh':'精選'}),('line_sticker_quotes_all.jpg',{'zh':'全部 24 張'})],
      specs={'zh':[('內容','24 張靜態貼圖，主角是 Tennis Nut 的 Nutty'),('購買','LINE 貼圖小舖，買了在 LINE 聊天就能用'),('App 裡','Tennis Nut 的聊天也有 Nutty 貼圖，用堅果解鎖')]},
      buy=('https://line.me/S/sticker/38659585', {'zh':'在 LINE 貼圖小舖看'})),
 dict(id='tee', planned='tee_dryfit', live=False, ratio='3 / 2', render=True,
      name={'zh':'Tennis Nut 涼感排汗衫','en':'Tennis Nut dry-fit tee'},
      price={'zh':'NT$790<small>第一批預購</small>','en':'NT$790<small>first batch pre-order</small>'},
      deal={'zh':'App 用 300 顆堅果折 NT$100，實付 NT$690','en':'In the app, 300 nuts take NT$100 off: you pay NT$690'},
      imgs=[('tee_dryfit_white.jpg',{'zh':'白','en':'White'}),
            ('tee_dryfit_dark_green.jpg',{'zh':'墨綠','en':'Dark green'}),('tee_dryfit_black.jpg',{'zh':'黑','en':'Black'})],
      specs={'zh':[('布料','涼感排汗布，短袖'),('版型','男女共版 XS–4L'),('印刷','左胸小 t 標誌；背領一行 YOUR TENNIS LIFE, CONNECTED.'),('預購','第一批登記和付款到 12/18（五），截止後統一生產'),('寄送','台灣配送 80 元')],
             'en':[('Fabric','Cooling dry-fit, short sleeve'),('Fit','Unisex, XS–4L'),('Print','Small t logo on the left chest; YOUR TENNIS LIFE, CONNECTED. across the back collar'),('Pre-order','First batch: sign up and pay by Fri 12/18; made after the deadline'),('Shipping','Delivery in Taiwan NT$80')]},
      sizes=True),
 dict(id='acorn', planned='plush_acorn', live=False, card_pos='25% 60%', ratio='3 / 2', render=True,
      goal={'zh':'已登記 {n} 隻・滿 40 隻開做','en':'{n} of 40 signed up — made at 40'},
      name={'zh':'Tennis Nut 網球橡果娃娃吊飾','en':'Tennis Nut acorn tennis-ball plush charm'},
      price={'zh':'NT$890<small>預估</small>','en':'NT$890<small>est.</small>'},
      deal={'zh':'用 300 顆堅果折 NT$100，實付 NT$790；最多 600 顆折 NT$200，實付 NT$690','en':'300 nuts take NT$100 off (you pay NT$790); up to 600 nuts take NT$200 off (you pay NT$690)'},
      desc={'zh':['把喜歡網球的日常，變成可以帶著走的小夥伴。Nutty 戴著橡果帽、頂著小葉子，以坐姿毛絨玩偶呈現，搭配掛扣與透明娃包，能掛在球袋或日常包包上。',
                  '目前規劃製作約 10～11 公分的短毛絨吊飾，使用柔軟絨料與高回彈填充，網球上的白色縫線則以立體刺繡呈現。募資將支持樣品開發與後續製作，尺寸、材質與細節會依打樣結果確認後更新。',
                  '讓 Nutty 陪你去球場，也陪你過日常。'],
            'en':['A little companion for your tennis days. Nutty, in an acorn cap with a tiny leaf, sits as a soft plush in a clear carry case with a clip, ready to hang on your tennis bag or everyday bag.',
                  'We plan a 10–11 cm short-pile plush charm with soft fabric and high-rebound filling, and raised embroidery for the white seam on the ball. Crowdfunding will fund the sample and production; size, materials and details will be confirmed after sampling.',
                  'Let Nutty come to the court with you, and everywhere else.']},
      imgs=[('plush_acorn_clip.jpg',{'zh':'示意：單隻與透明娃包（銀色金屬扣）','en':'Mock-up: on its own and in the clear case with a silver metal clasp'})],
      specs={'zh':[('大小','約 10～11 cm'),('材質','規劃中：短毛絨、高回彈填充、立體刺繡縫線'),('配件','銀色金屬扣、透明娃包'),('開做','登記滿 40 隻')],
             'en':[('Size','About 10–11 cm'),('Materials','Planned: short-pile plush, high-rebound filling, raised embroidered seam'),('Comes with','Silver metal clasp and clear carry case'),('Made when','40 sign-ups')]}),
 dict(id='keychain', planned='keychain_pvc', live=False, ratio='1 / 1', render=True,
      name={'zh':'Tennis Nut 軟膠吊飾','en':'Tennis Nut soft keychain'},
      price={'zh':'NT$249<small>預估</small>','en':'NT$249<small>est.</small>'},
      deal={'zh':'用 150 顆堅果折 NT$50，實付 NT$199；最多 300 顆折 NT$100，實付 NT$149','en':'150 nuts take NT$50 off (you pay NT$199); up to 300 nuts take NT$100 off (you pay NT$149)'},
      imgs=[('keychain_pvc_teal.jpg',{'zh':'青綠','en':'Teal'})],
      specs={'zh':[('材質','軟膠（PVC），掛在球袋上不刮球拍'),('大小','約 3.7 × 4 cm'),('開做','登記滿 50 個')],
             'en':[('Material','Soft PVC; hangs on your bag without scratching your racket'),('Size','About 3.7 × 4 cm'),('Made when','50 sign-ups')]}),
 dict(id='jacket', planned='jacket_tennis', live=False, no_cta=True,
      status={'zh':'還不能登記','en':'Not open yet'},
      soon={'zh':'還不能登記：打樣確認後公布售價，才會開放登記。','en':'Not open for sign-ups yet: the price will be announced after sampling, and sign-ups open then.'},
      card_note={'zh':'打樣後公布售價、開放登記','en':'Price and sign-ups after sampling'}, ratio='3 / 2', render=True,
      name={'zh':'Tennis Nut 白綠拼色網球機能外套','en':'Tennis Nut white & green tennis jacket'},
      desc={'zh':['從球場出發，為每一次練球與移動設計。外套採用白色上身搭配深綠拼接，搭配立領、全開拉鍊與雙側口袋，呈現俐落的網球運動風格，也融入 Tennis Nut 的品牌識別。',
                  '目前規劃以霧面、具彈性的機能布料製作，並開發適合男女穿著的版型。這次募資將支持樣衣開發與後續製作；實際布料、尺寸、售價與生產安排，將在打樣確認後更新。',
                  ],
            'en':['Made for the court and everything around it. A white upper with a deep green panel, stand collar, full-length zip and two side pockets give it a clean tennis look, with the Tennis Nut mark built in.',
                  'We plan to use a matte, stretchy performance fabric and develop fits for both men and women. Crowdfunding will fund the sample and production; fabric, sizes, price and timing will be updated once the sample is confirmed.',
                  ]},
      imgs=[('jacket_white_green_matte.jpg',{'zh':'正面與背面','en':'Front and back'})],
      specs={'zh':[('設計','立領、全開拉鍊、雙側口袋'),('布料','規劃中：霧面、具彈性的機能布'),('版型','開發男女版型'),('售價','打樣確認後公布')],
             'en':[('Design','Stand collar, full zip, two side pockets'),('Fabric','Planned: matte, stretchy performance fabric'),('Fit','Men\'s and women\'s fits in development'),('Price','Announced after sampling')]}),
 dict(id='beanie', planned='beanie_knit', live=False, ratio='57 / 62', render=True,
      cover='beanie_trio.jpg', card_contain=True, card_bg='#E5E0DC',
      goal={'zh':'已登記 {n} 頂・每色滿 10 頂開做','en':'{n} signed up — each colour is made at 10'},
      name={'zh':'Tennis Nut 經典針織毛帽','en':'Tennis Nut classic knit beanie'},
      price={'zh':'NT$590<small>預估</small>','en':'NT$590<small>est.</small>'},
      deal={'zh':'用 300 顆堅果折 NT$100，實付 NT$490','en':'300 nuts take NT$100 off: you pay NT$490'},
      desc={'zh':['從球場到日常，都能輕鬆搭配。毛帽採用羅紋針織與反摺帽沿，正面中央以刺繡呈現 Tennis Nut 標誌，保留簡潔俐落的運動風格。',
                  '首波規劃推出乳白、黑、墨綠三色，皆為成人中性款。帽型以日常佩戴舒適、方便搭配為方向，實際材質、帽圍與帽深將於樣品確認後更新。',
                  '戴上 Tennis Nut，把網球融入每天的穿搭。'],
            'en':['Easy to wear from the court to everyday. A ribbed knit with a fold-over cuff and the Tennis Nut mark embroidered on the front keeps it clean and sporty.',
                  'The first run is planned in cream, black and dark green, all unisex adult sizes. The fit is aimed at everyday comfort; materials, circumference and depth will be updated once the sample is confirmed.',
                  'Wear Tennis Nut and bring tennis into what you wear every day.']},
      imgs=[('beanie_cream.jpg',{'zh':'乳白','en':'Cream'}),('beanie_black.jpg',{'zh':'黑','en':'Black'}),('beanie_dark_green.jpg',{'zh':'墨綠','en':'Dark green'})],
      specs={'zh':[('設計','羅紋針織、反摺帽沿、正面刺繡 t 標誌'),('顏色','乳白、黑、墨綠'),('尺寸','成人中性款；帽圍、帽深打樣後公布'),('開做','每個顏色登記滿 10 頂')],
             'en':[('Design','Ribbed knit, fold-over cuff, embroidered t mark on the front'),('Colours','Cream, black, dark green'),('Size','Unisex adult; circumference and depth after sampling'),('Made when','10 sign-ups per colour')]}),
]

def product(p, L):
    t = T[L]
    first, cap0 = p['imgs'][0]
    suffix = '' if not p['render'] else ('（設計圖）' if L == 'zh' else ' (design)')
    out = [f'    <div class="product">', '      <div class="gallery">',
           f'        <img class="gallery-main" src="/merch/{first}" alt="{p["name"][L]}{"：" if L=="zh" else " – "}{cap0[L]}{suffix}" style="aspect-ratio:{p["ratio"]}" />']
    if len(p['imgs']) > 1:
        out.append(f'        <div class="thumbs" role="group" aria-label="{p.get("thumbs_label", {}).get(L) or t["color"]}">')
        for i, (f, c) in enumerate(p['imgs']):
            out.append(f'          <button type="button" aria-pressed="{"true" if i==0 else "false"}" data-src="/merch/{f}" data-alt="{p["name"][L]}{"：" if L=="zh" else " – "}{c[L]}{suffix}" title="{c[L]}"><img src="/merch/{f}" alt="{c[L]}" loading="lazy" /></button>')
        out.append('        </div>')
    if p['render']:
        out.append(f'        <p class="render-note">{t["render"]}</p>')
    out += ['      </div>', '      <div class="info">',
            f'        <h2 class="p-name">{p["name"][L]}</h2>',
            f'        <span class="status{" live" if p["live"] else " soon" if p.get("no_cta") else ""}">{status_label(p, t)}</span>{count_el(p, "p-count", L)}']
    if p.get('price'):
        out.append(f'        <p class="price">{p["price"][L]}</p>')
    if p.get('deal'):
        out.append(f'        <p class="nut-deal">{p["deal"][L]}</p>')
    for para in p.get('desc', {}).get(L, []):
        out.append(f'        <p class="p-desc">{para}</p>')
    out.append('        <ul class="specs">')
    for k, v in p['specs'][L]:
        out.append(f'          <li><b>{k}</b><span>{v}</span></li>')
    out.append('        </ul>')
    if p.get('sizes'):
        out.append(f'        <details class="sizes"><summary>{t["sizes"]}</summary><table>')
        out.append(f'          <tr><th>{t["size"]}</th><th>{t["chest"]}</th><th>{t["length"]}</th></tr>')
        for s, c, l in SIZES:
            out.append(f'          <tr><td>{s}</td><td>{c}</td><td>{l}</td></tr>')
        out.append('        </table></details>')
    if p.get('buy'):
        out.append(f'        <a class="cta" href="{p["buy"][0]}" target="_blank" rel="noopener">{p["buy"][1][L]}</a>')
    elif p.get('no_cta'):
        # 還沒開放登記（merch_planned.active=false），App 裡也看不到：不放按鈕，直接寫還不能登記（12-13）
        out.append(f'        <p class="soon-note">{p["soon"][L]}</p>')
    elif p['live'] or not p.get('planned'):
        out.append(f'        <a class="cta" href="#app">{t["cta_live"] if p["live"] else t["cta_signup"]}</a>')
    else:
        # 周邊不走 LINE（12-10）：App 使用者在 App 登記，其他人（含香港）在這裡用 Email 登記。
        out.append('        <div class="cta-row">')
        out.append(f'          <a class="cta" href="#app">{t["cta_signup"]}</a>')
        out.append(f'          <button type="button" class="cta ghost" data-guest="{p["planned"]}">{t["cta_guest"]}</button>')
        out.append('        </div>')
        out.append(f'        <form class="gs" data-item="{p["planned"]}" hidden></form>')
    out += ['      </div>', '    </div>']
    return '\n'.join(out)

def gs_json(t, L):
    keys = dict(name='gs_name', email='gs_email', region='gs_region', regions='gs_regions', color='gs_color',
                size='gs_size', qty='gs_qty', add='gs_add', note='gs_note', send='gs_send', hint='gs_hint', hints='gs_hints',
                ok='gs_ok', oks='gs_oks', err='gs_err', errs='gs_errs')
    d = {k: t[v] for k, v in keys.items()}
    d['lang'] = 'zh' if L == 'zh' else 'en'
    return json.dumps(d, ensure_ascii=False).replace('{', '{{').replace('}', '}}') if False else json.dumps(d, ensure_ascii=False)

def count_el(p, cls, L):
    # goal：開做門檻的進度文字（{n}＝登記件數）。數字要跟 merch_planned.target 一樣，改一邊要改另一邊。
    g = f' data-goal="{p["goal"]["zh" if L == "zh" else "en"]}"' if p.get('goal') else ''
    return f'<p class="{cls}" data-count="{p["planned"]}"{g} hidden></p>' if p.get('planned') else ''

def status_label(p, t):
    if p.get('status'):
        return p['status']['zh' if t is T['zh'] else 'en']
    return t['live'] if p['live'] else t['funding'] if p.get('funding') else t['signup']

def card(p, L):
    t = T[L]
    f = p.get('cover') or p['imgs'][0][0]
    if p.get('price'):
        price = f'<p class="c-price">{p["price"][L]}</p>'
        deal = '' if p['live'] else f'<p class="c-deal">{t["nuts_ok"]}</p>'
    else:
        price, deal = f'<p class="c-price tbd">{p.get("card_note", {}).get(L) or t["tbd"]}</p>', ''
    pos = f' style="object-position:{p["card_pos"]}"' if p.get('card_pos') else ''
    if p.get('card_bg'):
        pos = f' style="background:{p["card_bg"]};padding:0"'  # 封面圖兩邊留的底色跟圖接起來
    fit = ' contain' if p.get('card_contain') else ''
    return (f'      <a class="card{" soon" if p.get("no_cta") else ""}" href="#{p["id"]}" data-open="{p["id"]}">\n'
            f'        <img class="c-img{fit}" src="/merch/{f}" alt="" loading="lazy"{pos} />\n'
            f'        <div class="c-body">\n'
            f'          <h2 class="c-name">{p.get("card_name", p["name"])[L]}</h2>\n'
            f'          <span class="status{" live" if p["live"] else " soon" if p.get("no_cta") else ""}">{status_label(p, t)}</span>\n'
            f'          {price}{deal}{count_el(p, "c-count", L)}\n'
            f'        </div>\n'
            f'      </a>')

def dialog(p, L):
    t = T[L]
    return (f'    <dialog class="pd" id="{p["id"]}" aria-label="{p["name"][L]}">\n'
            f'      <div class="pd-bar"><button type="button" class="pd-close" aria-label="{t["close"]}">×</button></div>\n'
            f'{product(p, L)}\n'
            f'    </dialog>')

def article(L):
    t = T[L]
    how = '\n'.join(f'        <li>{x}</li>' for x in t['how'])
    return f'''  <article class="container guide">
    <h1>{t["h1"]}</h1>
    <p class="merch-lede">{t["lede"]}</p>
    <img class="merch-hero" src="/merch/collection_court_wide.jpg" alt="{t["hero_alt"]}" />

    <div class="grid">
{chr(10).join(card(p, L) for p in PRODUCTS if L in p.get('langs', (L,)))}
    </div>
{chr(10).join(dialog(p, L) for p in PRODUCTS if L in p.get('langs', (L,)))}

    <section class="how" id="app">
      <h2>{t["how_h"]}</h2>
      <ol>
{how}
      </ol>
      <p class="as-badge-wrap">
        <a class="as-badge" href="https://apps.apple.com/app/id6761720650" target="_blank" rel="noopener" aria-label="{t["as_aria"]}"><img src="/app-store-badge-en.svg" alt="{t["as_alt"]}" width="150" height="50" /></a>
        <a class="as-badge" href="https://play.google.com/store/apps/details?id=com.tns.passport" target="_blank" rel="noopener" aria-label="{t["gp_aria"]}"><img src="/google-play-badge-en.png" alt="{t["gp_alt"]}" width="168" height="50" /></a>
      </p>
    </section>

    <div class="guide-foot">
      {t["foot"]}
    </div>
  </article>
  <script>
    var ANON = 'sb_publishable_-M3m33CyJIROw7mP2x0Sxg_pPErO_oc', COUNT = '{t["count"]}';
    var GS = {gs_json(t, L)};
    (function () {{
      function dlg(id) {{ var d = id && document.getElementById(id); return d && d.tagName === 'DIALOG' ? d : null; }}
      function open(id) {{
        var d = dlg(id); if (!d || d.open) return;
        d.showModal(); document.body.classList.add('pd-open'); d.scrollTop = 0;
        history.replaceState(null, '', '#' + id);
      }}
      document.querySelectorAll('dialog.pd').forEach(function (d) {{
        d.addEventListener('close', function () {{
          document.body.classList.remove('pd-open');
          if (location.hash === '#' + d.id) history.replaceState(null, '', location.pathname + location.search);
        }});
        d.addEventListener('click', function (e) {{ if (e.target === d) d.close(); }});
        d.querySelector('.pd-close').addEventListener('click', function () {{ d.close(); }});
        d.querySelectorAll('a[href="#app"]').forEach(function (a) {{
          a.addEventListener('click', function (e) {{
            e.preventDefault(); d.close();
            document.getElementById('app').scrollIntoView({{ behavior: 'smooth' }});
          }});
        }});
      }});
      document.querySelectorAll('[data-open]').forEach(function (c) {{
        c.addEventListener('click', function (e) {{ e.preventDefault(); open(c.dataset.open); }});
      }});
      window.addEventListener('hashchange', function () {{ open(location.hash.slice(1)); }});
      open(location.hash.slice(1));
      // 登記人數：讀不到（還沒開權限、離線）就不顯示，0 人也不顯示。
      fetch('https://dwjwisgbpnrxtcvpbkec.supabase.co/rest/v1/rpc/merch_interest_counts', {{
        method: 'POST', body: '{{}}',
        headers: {{ apikey: ANON, Authorization: 'Bearer ' + ANON, 'Content-Type': 'application/json' }}
      }}).then(function (r) {{ return r.ok ? r.json() : []; }}).then(function (rows) {{
        rows.forEach(function (row) {{
          if (!row.people) return;
          document.querySelectorAll('[data-count="' + row.item_id + '"]').forEach(function (el) {{
            var g = el.dataset.goal;
            el.textContent = g ? g.replace('{{n}}', row.pieces) : COUNT.replace('{{n}}', row.people);
            el.hidden = false;
          }});
        }});
      }}).catch(function () {{}});
    }})();
    // 沒有 App 的球友用 Email 登記（12-10）：品項、顏色、尺寸讀伺服器（public_merch_items），
    // 沒開放登記的品項把按鈕收起來。送出走 public_merch_signup。
    (function () {{
      var API = 'https://dwjwisgbpnrxtcvpbkec.supabase.co/rest/v1/rpc/';
      function rpc(name, body) {{
        return fetch(API + name, {{ method: 'POST', body: JSON.stringify(body || {{}}),
          headers: {{ apikey: ANON, Authorization: 'Bearer ' + ANON, 'Content-Type': 'application/json' }} }});
      }}
      function el(tag, attrs, kids) {{
        var e = document.createElement(tag);
        Object.keys(attrs || {{}}).forEach(function (k) {{ if (k === 'text') e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); }});
        (kids || []).forEach(function (c) {{ e.appendChild(c); }});
        return e;
      }}
      function cname(it, c) {{ var n = (it.color_names || {{}})[c]; return (n && (n[GS.lang] || n.zh)) || c; }}
      function line(it) {{
        var oneSize = it.sizes.length === 1;
        var color = el('select', {{ 'aria-label': GS.color, name: 'color' }}, it.colors.map(function (c) {{ return el('option', {{ value: c, text: cname(it, c) }}); }}));
        var size = el('select', {{ 'aria-label': GS.size, name: 'size' }}, it.sizes.map(function (z) {{ return el('option', {{ value: z, text: z }}); }}));
        var qty = el('input', {{ type: 'number', min: '1', max: '20', value: '1', 'aria-label': GS.qty, name: 'qty' }});
        var row = el('div', {{ 'class': 'gs-line' + (oneSize ? ' nosize' : '') }}, oneSize ? [color, qty] : [color, size, qty]);
        if (it.colors.length === 1 && oneSize) color.hidden = true;
        return row;
      }}
      function build(form, it) {{
        // 單一尺寸的（毛帽、娃娃、鑰匙圈）：每個顏色一列直接填件數，不用「再加一個」（Kayson 12-10）。
        var oneSize = it.sizes.length === 1;
        var lines = el('div', {{ 'class': 'gs-lines' }}, oneSize ? it.colors.map(function (c) {{
          var q = el('input', {{ type: 'number', min: '0', max: '20', value: it.colors.length === 1 ? '1' : '0', 'aria-label': GS.qty, name: 'qty' }});
          var hid = el('input', {{ type: 'hidden', name: 'color', value: c }});
          return el('div', {{ 'class': 'gs-line nosize' }}, [el('span', {{ text: cname(it, c), style: 'align-self:center' }}), hid, q]);
        }}) : [line(it)]);
        var add = el('button', {{ type: 'button', 'class': 'gs-add', text: GS.add }});
        add.addEventListener('click', function () {{ lines.appendChild(line(it)); }});
        if (oneSize) add.hidden = true;
        var region = el('select', {{ name: 'region' }}, GS.regions.map(function (r) {{ return el('option', {{ value: r[0], text: r[1] }}); }}));
        var msg = el('p', {{ 'class': 'gs-msg', 'aria-live': 'polite' }});
        var send = el('button', {{ type: 'submit', 'class': 'cta', text: GS.send }});
        [
          el('p', {{ 'class': 'gs-hint', text: (GS.hints || {{}})[it.id] || GS.hint }}),
          el('label', {{}}, [document.createTextNode(GS.name), el('input', {{ name: 'name', required: '', maxlength: '50', autocomplete: 'name' }})]),
          el('label', {{}}, [document.createTextNode(GS.email), el('input', {{ name: 'email', type: 'email', required: '', maxlength: '120', autocomplete: 'email' }})]),
          el('label', {{}}, [document.createTextNode(GS.region), region]),
          el('div', {{ 'class': 'gs-hint', text: (it.sizes.length === 1 ? GS.color : GS.color + ' · ' + GS.size) + ' · ' + GS.qty }}),
          lines, add,
          el('label', {{}}, [document.createTextNode(GS.note), el('input', {{ name: 'note', maxlength: '300' }})]),
          send, msg
        ].forEach(function (c) {{ form.appendChild(c); }});
        form.addEventListener('submit', function (e) {{
          e.preventDefault();
          var f = form.elements, ls = [];
          lines.querySelectorAll('.gs-line').forEach(function (r) {{
            ls.push({{ color: r.querySelector('[name=color]').value,
                       size: r.querySelector('[name=size]') ? r.querySelector('[name=size]').value : it.sizes[0],
                       quantity: parseInt(r.querySelector('[name=qty]').value, 10) || 0 }});
          }});
          ls = ls.filter(function (l) {{ return l.quantity > 0; }});
          if (!ls.length) {{ msg.className = 'gs-msg err'; msg.textContent = GS.err + GS.errs.no_qty; return; }}
          send.disabled = true; msg.className = 'gs-msg'; msg.textContent = '';
          rpc('public_merch_signup', {{ p_item_id: it.id, p_name: f.name.value, p_email: f.email.value,
            p_region: f.region.value, p_lines: ls, p_note: f.note.value, p_lang: GS.lang }})
            .then(function (r) {{ return r.ok ? null : r.json().then(function (j) {{ return (j && j.message) || 'error'; }}); }})
            .then(function (err) {{
              send.disabled = false;
              if (!err) {{ msg.className = 'gs-msg ok'; msg.textContent = ((GS.oks || {{}})[form.dataset.item] || GS.ok).replace('{{email}}', f.email.value.trim()); return; }}
              var k = Object.keys(GS.errs).filter(function (k) {{ return err.indexOf(k) >= 0; }})[0];
              msg.className = 'gs-msg err'; msg.textContent = GS.err + (k ? GS.errs[k] : err);
            }})
            .catch(function () {{ send.disabled = false; msg.className = 'gs-msg err'; msg.textContent = GS.err + 'network'; }});
        }});
      }}
      var btns = document.querySelectorAll('[data-guest]');
      btns.forEach(function (b) {{ b.hidden = true; }});
      rpc('public_merch_items').then(function (r) {{ return r.ok ? r.json() : []; }}).then(function (items) {{
        var by = {{}}; items.forEach(function (it) {{ by[it.id] = it; }});
        btns.forEach(function (b) {{
          var it = by[b.dataset.guest]; if (!it) return;
          b.hidden = false;
          var form = b.closest('.p-body, .product, dialog').querySelector('form.gs[data-item="' + it.id + '"]');
          b.addEventListener('click', function () {{
            if (!form.childNodes.length) build(form, it);
            form.hidden = !form.hidden;
            if (!form.hidden) form.querySelector('input').focus();
          }});
        }});
      }}).catch(function () {{}});
    }})();
    document.querySelectorAll('.gallery').forEach(function (g) {{
      var main = g.querySelector('.gallery-main');
      g.querySelectorAll('.thumbs button').forEach(function (b) {{
        b.addEventListener('click', function () {{
          main.src = b.dataset.src; main.alt = b.dataset.alt;
          g.querySelectorAll('.thumbs button').forEach(function (o) {{ o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); }});
        }});
      }});
    }});
  </script>'''

for L, path in (('zh', f'{WEB}/merch.html'), ('en', f'{WEB}/en/merch.html')):
    s = open(path, encoding='utf-8').read()
    s, n1 = re.subn(r'  <style>.*?</style>', lambda m: STYLE, s, flags=re.S)
    s, n2 = re.subn(r'  <article class="container guide">.*?</article>(\s*<script>.*?</script>)?', lambda m: article(L), s, flags=re.S)
    assert n1 == 1 and n2 == 1, (path, n1, n2)
    open(path, 'w', encoding='utf-8').write(s)
    print('wrote', path)
