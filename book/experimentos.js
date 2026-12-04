// Simulações locais. Os parâmetros são hipóteses didáticas.
(() => {
  const fmt = (x, d = 2) => x.toLocaleString('pt-BR', {maximumFractionDigits: d})
  const models = {
    inferencia({entrada, prefixo, saida}) {
      const pre = entrada * (1-prefixo/100) / 2000
      const dec = saida / 40
      const total = 0.5 + pre + dec
      return [`Tempo estimado de ${fmt(total)} s`, total, [
        ['Parcela fixa', 0.5, 's'], ['Prefill', pre, 's'], ['Decode', dec, 's']]]
    },
    rag({constante:c, posicao:p}) {
      const a = 1/(c+1), b = 1/(c+2) + 1/(c+p)
      const winner = Math.abs(a-b) < 1e-12 ? 'Empate' : a>b ? 'A fica em primeiro' : 'B fica em primeiro'
      return [winner, Math.max(a,b), [['Score de A', a, ''], ['Score de B', b, '']]]
    },
    equipes({workers, overhead}) {
      const rounds = Math.ceil(8/workers)
      const time = 6*rounds + 4 + (workers-1)*overhead
      const delta = 52-time
      return [`${rounds} ${rounds===1?"rodada":"rodadas"} de leitura. ${delta===0?'Mesmo tempo':Math.abs(delta)+' s '+(delta>0?'a menos':'a mais')} em relação a um leitor.`,
        Math.max(52,time), [['Um leitor',52,'s'],['Equipe escolhida',time,'s']]]
    },
    juizes({ruins, aceites, recusas}) {
      const bad = ruins*aceites/100
      const good = (1000-ruins)*(1-recusas/100)
      const total = bad+good
      return [total ? `${fmt(100*bad/total)}% das entregas automáticas contêm erro.` : 'Nenhuma entrega automática.',
        1000, [['Erros entregues',bad,''],['Acertos entregues',good,''],['Fila de revisão',1000-total,'']]]
    }
  }
  for (const panel of document.querySelectorAll('[data-experiment]')) {
    const fields = Array.from(panel.querySelectorAll('input'))
    const result = panel.querySelector('output')
    function update(){
      const values = {}
      for(const field of fields){
        values[field.name] = field.valueAsNumber
        field.previousElementSibling.textContent = fmt(field.valueAsNumber)
      }
      const [summary,max,rows] = models[panel.dataset.experiment](values)
      const title = document.createElement('strong')
      title.textContent = summary
      result.replaceChildren(title)
      for(const [label,value,unit] of rows){
        const row = document.createElement('span')
        row.textContent = label+' · '+fmt(value,5)+' '+unit
        const bar = document.createElement('span')
        bar.className = 'scale'
        bar.setAttribute('aria-hidden','true')
        bar.style.setProperty('--fill', (100*value/max)+'%')
        row.append(bar)
        result.append(row)
      }
    }
    panel.addEventListener('input',update)
    panel.querySelector('button').onclick = () => {
      for(const field of fields) field.value = field.defaultValue
      update()
    }
    update()
  }
})()
