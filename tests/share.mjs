import {chromium} from 'playwright-core'
import {readFileSync} from 'node:fs'
const place=process.argv[2]
const img=key=>'data:image/jpeg;base64,'+readFileSync(place+'/desktop-'+key+'.jpg').toString('base64')
const qr='data:image/png;base64,'+readFileSync('docs/share/Sakura-Bay-QR.png').toString('base64')
const browser=await chromium.launch({channel:'chrome'})
const page=await browser.newPage({viewport:{width:960,height:1350},deviceScaleFactor:2})
await page.setContent(`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;color:#50382e;background:#fbf6ed;font-family:"Songti SC",STSong,serif;-webkit-font-smoothing:antialiased}main{margin:29px;height:1292px;border:1px solid #c7a77c;position:relative;padding:0 31px}header{position:relative;display:flex;justify-content:space-between;align-items:center;margin:32px 0 0;height:53px;color:#956b4f;font:16px Georgia;letter-spacing:.2em}header svg{position:absolute;top:0;left:50%;transform:translateX(-50%);width:58px;color:#af675a}h1{text-align:center;margin:18px 0 10px;font-weight:500;font-size:60px;letter-spacing:.12em}h2{font:italic 30px Baskerville,Georgia;letter-spacing:.09em;text-align:center;margin:0 0 33px;color:#935e4f}
.hero{display:block;width:100%;border-radius:180px 180px 0 0}
.row{display:flex;gap:11px;margin-top:11px}
.row img{width:calc((100% - 22px)/3)}
footer{margin-top:26px;border-top:1px solid #cfbba3;padding:23px 0 0;display:flex;align-items:center;justify-content:space-between}footer img{width:205px;height:205px;image-rendering:pixelated;border:1px solid #cba785}h3{font-weight:500;letter-spacing:.085em;font-size:32px;margin:0 0 24px}p{font:17px "PingFang SC",sans-serif;letter-spacing:.12em;color:#725548;margin:0 0 10px}em{font:14px Georgia;letter-spacing:.22em;color:#996a4c}svg.wave{display:block;margin-bottom:27px}
</style><main><header><span>SAKURA BAY</span><svg viewBox="-26 -26 52 52" fill="none" stroke="currentColor" stroke-width="1.2">${Array.from({length:5},(_,i)=>`<path transform="rotate(${72*i})" d="M0 -3 Q-11 -11 -3 -21 L0 -18 L3 -21 Q11 -11 0 -3Z"/>`).join('')}<circle r="2"/></svg><span>RESIDENCE　/　01</span></header>
<h1>樱屿 · 海岸私邸</h1><h2>Sakura Bay Residence</h2>
<img class="hero" src="${img('bay')}"><div class="row">${['salon','bedroom','kitchen'].map(k=>'<img src="'+img(k)+'">').join('')}</div>
<footer><div><svg class="wave" width="164" height="22" viewBox="0 0 164 22" fill="none" stroke="#b28360" stroke-width="1.5"><path d="M0 8q20-10 40 0t40 0t40 0t40 0M0 14q20-10 40 0t40 0t40 0t40 0"/></svg>
<h3>一半是海，一半是我们。</h3><p>扫码走进我们的海边小家</p><em>3D WALKTHROUGH　 /　 R01</em></div><img src="${qr}"></footer></main></html>`)
await page.waitForFunction(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0))
const bottom=await page.locator('footer').evaluate(x=>x.getBoundingClientRect().bottom)
if(bottom>1318)throw new Error('Card exceeds trim '+bottom)
await page.screenshot({path:'docs/share/Sakura-Bay-Card.png'})
await browser.close()
