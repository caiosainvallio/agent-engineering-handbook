(() => {
  const panel = document.getElementById('arquitetura')
  const fields = Array.from(panel.querySelectorAll('input'))
  const fmt = x => x.toLocaleString('pt-BR',{maximumFractionDigits:2})
  function update(){
    const v = {}
    for(const field of fields){
      v[field.name] = field.valueAsNumber
      field.previousElementSibling.textContent = fmt(field.valueAsNumber)
    }
    const {items:n,exceptions,model:m,setup:s} = v
    const e = Math.round(n*exceptions/100)
    const rows = [
      ['ReAct serial', (n+e+1)*m+100*(n+e),400*(n+e+1),n+e+1],
      ['CodeAct em lote', 2*m+s+100*n,1100,2],
      ['Composição', (2+e)*m+s+100*(n+e),1100+400*e,2+e]
    ]
    const max = Math.max(...rows.map(r=>r[1]))
    const output = panel.querySelector('output')
    const title = document.createElement('strong')
    title.textContent = 'Itens com consulta adicional: '+e+' de '+n+'. O lote isolado deixa '+e+(e===1?' pendência.':' pendências.')
    output.replaceChildren(title)
    for(const [label,time,tokens,calls] of rows){
      const row = document.createElement('span')
      row.textContent = label+' · '+fmt(time/1000)+' s · '+fmt(tokens)+' tokens · '+calls+' chamadas'
      const bar = document.createElement('span')
      bar.className='scale'
      bar.style.setProperty('--fill',(100*time/max)+'%')
      bar.setAttribute('aria-hidden','true')
      row.append(bar)
      output.append(row)
    }
  }
  panel.addEventListener('input',update)
  panel.querySelector('button').onclick=()=>{
    for(const f of fields) f.value=f.defaultValue
    update()
  }
  update()
})()
