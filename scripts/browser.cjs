// Optional end-to-end check. Run against the local preview with Playwright installed.
const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const base = process.env.BOOK_URL || 'http://127.0.0.1:8765/'
async function main(){
  const browser = await chromium.launch({channel:process.env.BROWSER_CHANNEL || 'chrome'})
  try {
    const pages = fs.readdirSync('book/_book').filter(p=>p.endsWith('.html'))
    for(const width of [1280,390]){
      const page = await browser.newPage({viewport:{width,height:880}})
      const errors = []
      page.on('pageerror',e=>errors.push(e.message))
      let diagrams = 0
      for(const file of pages){
        await page.goto(base+file)
        const graph = page.locator('.cell-output-display')
        if(await graph.count()){
          await graph.locator('svg').first().waitFor({timeout:6000})
          assert.doesNotMatch(await graph.innerText(),/Syntax error/i,file)
          assert.ok(await graph.locator('svg .node').count(),file)
          diagrams++
        }
        const overflow = await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
        assert.ok(overflow<=2,file+' overflow '+overflow)
        if(file==='laboratorio.html'){
          assert.match(await page.locator('#result').innerText(),/90%.*30%/)
          await page.fill('#k','1')
          assert.match(await page.locator('#result').innerText(),/60%.*60%/)
          await page.fill('#k','6')
          assert.match(await page.locator('#result').innerText(),/inteiros/)
        }
        if(file==='rag.html'){
          await page.getByText('Conferir uma solução',{exact:true}).click()
          await page.getByText(/Hit@3 vale/).waitFor()
        }
        if(process.env.SHOTS && ['index.html','rag.html','laboratorio.html'].includes(file)){
          if(file==='rag.html')await graph.scrollIntoViewIfNeeded()
          await page.screenshot({path:process.env.SHOTS+'/'+width+'-'+file+'.png'})
        }
      }
      if(width===1280){
        await page.goto(base)
        await page.locator('#quarto-search input').fill('learnability')
        await page.locator('.aa-Item a').first().click()
        assert.equal(new URL(page.url()).pathname.split('/').pop(),'curadoria.html')
      }
      assert.equal(diagrams,17)
      assert.deepEqual(errors,[])
      console.log(width,pages.length,'pages',diagrams,'diagrams')
      await page.close()
    }
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
