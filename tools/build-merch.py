"""Rewrite the <style> and <article> of tennection-web merch.html / en/merch.html
from one data set so both languages stay in step."""
import re, sys, html

WEB = '/Users/kaysoncho/dev/tennection-web'

STYLE = """  <style>
    .merch-lede { font-size: 17px; }
    .merch-hero { width: 100%; border-radius: 16px; display: block; margin: 14px 0 8px; }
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
    .price { margin: 18px 0 2px; font-size: 30px; font-weight: 800; color: var(--text, #1d2420); letter-spacing: -0.5px; }
    .price small { font-size: 14px; font-weight: 600; color: var(--text-secondary); margin-left: 4px; }
    .nut-deal { margin: 0; color: #007C72; font-weight: 600; font-size: 15px; }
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
    .how { margin-top: 12px; padding: 24px; border-radius: 16px; background: #F1F5F2; }
    .how h2 { margin-top: 0; }
    .how ol { padding-left: 1.3em; margin: 8px 0 0; }
    .how li { margin: 6px 0; }
    .as-badge-wrap { margin: 18px 0 0; }
    .as-badge { display: inline-block; margin: 0 8px 8px 0; vertical-align: top; }
    .as-badge img { display: block; height: 50px; width: auto; }
    @media (max-width: 640px) {
      .product { grid-template-columns: 1fr; gap: 16px; padding: 28px 0; }
      .price { font-size: 26px; }
    }
  </style>"""

T = {
 'zh': dict(
  h1='Tennis Nut 周邊',
  lede='Tennis Nut 的堅果<b>不能用錢買</b>，只能去球場打球、回報球場資訊賺。現在這些堅果可以換實體的東西，寄到你家。',
  hero_alt='Tennis Nut 貼紙貼在球拍與球袋上',
  live='開放兌換', signup='開放登記',
  render='設計圖，打樣後會換成實拍。',
  cta_live='到 App 兌換', cta_signup='到 App 登記',
  sizes='尺寸表（cm）', size='尺寸', chest='胸寬', length='衣長',
  color='顏色',
  how_h='怎麼換、怎麼登記',
  how=['打開 App：<b>我的堅果 → 堅果用途 → Tennis Nut 周邊</b>。',
       '貼紙直接用堅果換，填地址就寄出。',
       '排汗衫、吊飾先登記想要幾件，不用付錢。數量夠了才打樣、開放預購，開賣時通知你，到時候再決定要不要買。'],
  as_aria='從 App Store 下載 Tennis Nut', as_alt='從 App Store 下載',
  gp_aria='在 Google Play 下載 Tennis Nut', gp_alt='在 Google Play 下載',
  foot='想要別的顏色或品項？<a class="line-inline" href="https://line.me/R/ti/p/@tennisnut" target="_blank" rel="noopener">在 LINE 🌰</a> 說一聲，或寄信到 <a href="mailto:kaysoncho@gmail.com">kaysoncho@gmail.com</a>。',
 ),
 'en': dict(
  h1='Tennis Nut merch',
  lede='Nuts in Tennis Nut <b>can\'t be bought</b>. You earn them by playing and reporting courts, and now they get you real things, mailed to you.',
  hero_alt='Tennis Nut stickers on a racket and bag',
  live='Available now', signup='Open for sign-ups',
  render='Design renders. We\'ll swap in photos once samples are made.',
  cta_live='Trade in the app', cta_signup='Sign up in the app',
  sizes='Size chart (cm)', size='Size', chest='Chest width', length='Length',
  color='Colour',
  how_h='How to trade or sign up',
  how=['Open the app: <b>My nuts → What nuts are for → Tennis Nut merch</b>.',
       'Stickers: trade nuts, add your address, and we mail it.',
       'Tee and keychain: sign up for how many you want. It\'s free. Once enough people sign up we make samples and open pre-orders, let you know, and you decide then.'],
  as_aria='Download Tennis Nut on the App Store', as_alt='Download on the App Store',
  gp_aria='Get Tennis Nut on Google Play', gp_alt='Get it on Google Play',
  foot='Want another colour or item? Tell us <a class="line-inline" href="https://line.me/R/ti/p/@tennisnut" target="_blank" rel="noopener">on LINE 🌰</a> or email <a href="mailto:kaysoncho@gmail.com">kaysoncho@gmail.com</a>.',
 ),
}

SIZES = [('XS',43,60),('S',46,64),('M',50,68),('L',53,70),('XL',56,72),('2XL',60,76),('3XL',64,80),('5XL',72,84)]

PRODUCTS = [
 dict(id='stickers', live=True, ratio='835 / 900', render=False,
      name={'zh':'Tennis Nut 貼紙','en':'Tennis Nut stickers'},
      price={'zh':'150 顆堅果<small>一張</small>','en':'150 nuts<small>each</small>'},
      deal={'zh':'不用付錢，寄到你家','en':'No money needed. Mailed to you.'},
      imgs=[('sticker_t_teal.jpg',{'zh':'綠','en':'Green'}),('sticker_t_white.jpg',{'zh':'白','en':'White'})],
      specs={'zh':[('款式','綠、白兩款，各自限量'),('堅果','打球、回報賺的才算，註冊禮不算'),('寄送','台灣地址')],
             'en':[('Designs','Green and white, each limited'),('Nuts','Only nuts earned by playing and reporting; not the welcome bonus'),('Shipping','Taiwan addresses')]}),
 dict(id='tee', live=False, ratio='3 / 2', render=True,
      name={'zh':'Tennis Nut 涼感排汗衫','en':'Tennis Nut dry-fit tee'},
      price={'zh':'NT$690<small>預估</small>','en':'NT$690<small>est.</small>'},
      deal={'zh':'用 300 顆堅果折 NT$100，實付 NT$590','en':'300 nuts take NT$100 off: you pay NT$590'},
      imgs=[('tee_dryfit_white.jpg',{'zh':'白','en':'White'}),('tee_dryfit_emerald.jpg',{'zh':'翡翠綠','en':'Emerald'}),
            ('tee_dryfit_dark_green.jpg',{'zh':'墨綠','en':'Dark green'}),('tee_dryfit_black.jpg',{'zh':'黑','en':'Black'})],
      specs={'zh':[('布料','涼感排汗布，短袖'),('版型','男女共版 XS–5XL'),('印刷','左胸小 t 標誌；背領一行 YOUR TENNIS LIFE, CONNECTED.'),('開做','每個顏色登記滿 15 件')],
             'en':[('Fabric','Cooling dry-fit, short sleeve'),('Fit','Unisex, XS–5XL'),('Print','Small t logo on the left chest; YOUR TENNIS LIFE, CONNECTED. across the back collar'),('Made when','A colour reaches 15 sign-ups')]},
      sizes=True),
 dict(id='keychain', live=False, ratio='1 / 1', render=True,
      name={'zh':'Tennis Nut 軟膠吊飾','en':'Tennis Nut soft keychain'},
      price={'zh':'NT$249<small>預估</small>','en':'NT$249<small>est.</small>'},
      deal={'zh':'用 150 顆堅果折 NT$50，實付 NT$199；最多 300 顆折 NT$100，實付 NT$149','en':'150 nuts take NT$50 off (you pay NT$199); up to 300 nuts take NT$100 off (you pay NT$149)'},
      imgs=[('keychain_pvc_teal.jpg',{'zh':'青綠','en':'Teal'})],
      specs={'zh':[('材質','軟膠（PVC），掛在球袋上不刮球拍'),('大小','約 3.7 × 4 cm'),('開做','登記滿 50 個')],
             'en':[('Material','Soft PVC; hangs on your bag without scratching your racket'),('Size','About 3.7 × 4 cm'),('Made when','50 sign-ups')]}),
]

def product(p, L):
    t = T[L]
    first, cap0 = p['imgs'][0]
    suffix = '' if not p['render'] else ('（設計圖）' if L == 'zh' else ' (design)')
    out = [f'    <section class="product" id="{p["id"]}">', '      <div class="gallery">',
           f'        <img class="gallery-main" src="/merch/{first}" alt="{p["name"][L]}{"：" if L=="zh" else " – "}{cap0[L]}{suffix}" style="aspect-ratio:{p["ratio"]}" />']
    if len(p['imgs']) > 1:
        out.append(f'        <div class="thumbs" role="group" aria-label="{t["color"]}">')
        for i, (f, c) in enumerate(p['imgs']):
            out.append(f'          <button type="button" aria-pressed="{"true" if i==0 else "false"}" data-src="/merch/{f}" data-alt="{p["name"][L]}{"：" if L=="zh" else " – "}{c[L]}{suffix}" title="{c[L]}"><img src="/merch/{f}" alt="{c[L]}" loading="lazy" /></button>')
        out.append('        </div>')
    if p['render']:
        out.append(f'        <p class="render-note">{t["render"]}</p>')
    out += ['      </div>', '      <div class="info">',
            f'        <h2 class="p-name">{p["name"][L]}</h2>',
            f'        <span class="status{" live" if p["live"] else ""}">{t["live"] if p["live"] else t["signup"]}</span>',
            f'        <p class="price">{p["price"][L]}</p>',
            f'        <p class="nut-deal">{p["deal"][L]}</p>',
            '        <ul class="specs">']
    for k, v in p['specs'][L]:
        out.append(f'          <li><b>{k}</b><span>{v}</span></li>')
    out.append('        </ul>')
    if p.get('sizes'):
        out.append(f'        <details class="sizes"><summary>{t["sizes"]}</summary><table>')
        out.append(f'          <tr><th>{t["size"]}</th><th>{t["chest"]}</th><th>{t["length"]}</th></tr>')
        for s, c, l in SIZES:
            out.append(f'          <tr><td>{s}</td><td>{c}</td><td>{l}</td></tr>')
        out.append('        </table></details>')
    out.append(f'        <a class="cta" href="#app">{t["cta_live"] if p["live"] else t["cta_signup"]}</a>')
    out += ['      </div>', '    </section>']
    return '\n'.join(out)

def article(L):
    t = T[L]
    how = '\n'.join(f'        <li>{x}</li>' for x in t['how'])
    return f'''  <article class="container guide">
    <h1>{t["h1"]}</h1>
    <p class="merch-lede">{t["lede"]}</p>
    <img class="merch-hero" src="/merch/stickers_scene.jpg" alt="{t["hero_alt"]}" />

{chr(10).join(product(p, L) for p in PRODUCTS)}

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
