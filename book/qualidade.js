(() => {
  const panel = document.getElementById('qualidade-medida')
  const fields = Array.from(panel.querySelectorAll('input'))
  const output = panel.querySelector('output')
  const fmt = x => x.toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2})
  function update(){
    if(fields.some(f=>!Number.isFinite(f.valueAsNumber)||!f.checkValidity())){
      output.textContent='Confira os campos. Use contagens inteiras entre 0 e 100 e gastos não negativos.'
      return
    }
    const v = Object.fromEntries(fields.map(f=>[f.name,f.valueAsNumber]))
    output.replaceChildren()
    for(const [label,key] of [['ReAct serial','a'],['CodeAct em lote','b'],['Composição','c']]){
      const hits = v[key]
      const cost = hits ? fmt(v['c'+key]/hits) : 'indefinido'
      const line = document.createElement('span')
      line.textContent=label+' · '+hits+'% de resolução · custo por resolução '+cost+' · '+(hits>=v.floor?'atende ao mínimo':'abaixo do mínimo')
      output.append(line)
    }
  }
  panel.addEventListener('input',update)
  panel.querySelector('button').onclick=()=>{
    for(const f of fields) f.value=f.defaultValue
    update()
  }
  update()
})()
