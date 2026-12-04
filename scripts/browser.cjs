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
        const graphs = page.locator('.cell-output-display')
        const source = fs.readFileSync('book/'+file.replace('.html','.qmd'),'utf8')
        const expected = source.split('```{mermaid}').length-1
        assert.equal(await graphs.count(),expected,file)
        for(const graph of await graphs.all()){
          await graph.locator('svg').first().waitFor({timeout:8000})
          assert.doesNotMatch(await graph.innerText(),/Syntax error/i,file)
          assert.ok(await graph.locator('svg .node, svg .actor, svg .statediagram-state').count(),file)
          diagrams++
        }
        if(file==='temas.html'){
          await page.getByText('Expandir tudo',{exact:true}).click()
          assert.equal(await page.locator('details.branch[open]').count(),5)
          assert.equal(await page.locator('details.twig[open] a:visible').count(),29)
          await page.getByText('Recolher tudo',{exact:true}).click()
          assert.equal(await page.locator('.mindtree details[open]').count(),0)
          await page.locator('details.branch').nth(3).locator('summary').first().click()
          await page.locator('details.branch').nth(3).locator('.twig summary').first().click()
          assert.ok(await page.locator('.twig[open] a[href$="riscos.html#acidentes"]').isVisible())
        }
        const panel = page.locator('.experiment:not(.quality)')
        if(await panel.count()){
          const result = panel.locator('output')
          const initial = await result.innerText()
          assert.ok(initial.length>15,file)
          const field = panel.locator('input').first()
          await field.press('End')
          assert.notEqual(await result.innerText(),initial,file)
          await panel.getByRole('button').click()
          assert.equal(await result.innerText(),initial,file)
          if(file==='arquiteturas.html'){
            const quality = page.locator('#qualidade-medida')
            const report = quality.locator('output')
            assert.match(await report.innerText(),/Composição.*1,50.*atende/)
            await quality.locator('[name=floor]').fill('90')
            assert.match(await report.innerText(),/Composição.*abaixo/)
            await quality.locator('[name=a]').fill('0')
            assert.match(await report.innerText(),/indefinido/)
            await quality.locator('[name=a]').fill('101')
            assert.match(await report.innerText(),/Confira/)
            await quality.getByRole('button').click()
            assert.match(initial,/5,9 s.*2.400 tokens/s)
            assert.match(initial,/3,8 s.*1.500 tokens/s)
            await panel.locator('[name=exceptions]').press('Home')
            assert.match(await result.innerText(),/0 pendência/)
            await panel.getByRole('button').click()
          }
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
        if(file==='codigo.html'){
          const block = page.locator('pre.code-with-copy').first()
          assert.ok(await block.evaluate(pre=>{
            const code = pre.querySelector('code')
            const button = pre.querySelector('.code-copy-button')
            return code.getBoundingClientRect().right <= button.getBoundingClientRect().left &&
              (code.scrollWidth <= code.clientWidth || getComputedStyle(code).overflowX === 'auto')
          }), 'O botão de copiar precisa deixar o código legível e acessível')
        }
        if(file==='rag.html' && width===390){
          const frame = graphs.first()
          const toggle = page.getByRole('button',{name:'Ampliar diagrama'}).first()
          await toggle.click()
          assert.ok(await frame.evaluate(el=>el.scrollWidth>el.clientWidth))
          assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2))
          await page.getByRole('button',{name:'Ajustar à largura'}).click()
          assert.ok(await frame.evaluate(el=>el.scrollWidth<=el.clientWidth+1))
        }
        if(file==='rag.html'){
          await page.getByText('Conferir uma solução',{exact:true}).click()
          await page.getByText(/Hit@3 vale/).waitFor()
        }
        if(process.env.SHOTS && ['index.html','rag.html','laboratorio.html','temas.html','arquiteturas.html','tools.html'].includes(file)){
          if(file==='rag.html'||file==='tools.html')await graphs.last().scrollIntoViewIfNeeded()
          if(file==='arquiteturas.html')await panel.scrollIntoViewIfNeeded()
          if(file==='temas.html')await page.locator('.mindtree').scrollIntoViewIfNeeded()
          await page.screenshot({path:process.env.SHOTS+'/'+width+'-'+file+'.png'})
        }
      }
      if(width===390){
        await page.goto(base)
        await page.locator('.quarto-btn-toggle').click()
        await page.locator('#quarto-sidebar a[href$="temas.html"]').click()
        await page.locator('.mindtree').waitFor()
      }
      if(width===1280){
        await page.goto(base)
        await page.locator('#quarto-search input').fill('learnability')
        await page.locator('.aa-Item a').first().click()
        assert.equal(new URL(page.url()).pathname.split('/').pop(),'curadoria.html')
      }
      assert.ok(diagrams>=43)
      assert.deepEqual(errors,[])
      console.log(width,pages.length,'pages',diagrams,'diagrams')
      await page.close()
    }
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
