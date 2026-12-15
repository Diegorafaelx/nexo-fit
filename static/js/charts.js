'use strict';
const el = id => document.getElementById(id);
const canvas = el('grafico');
const itens = JSON.parse(canvas.dataset.itens);
const metas = JSON.parse(canvas.dataset.metas);
const series = {
    peso: ['Peso (kg)', '#12624c', 'kg'],
    percentual_gordura: ['Gordura (%)', '#c35a27', '%']
};
let chart;
function desenhar() {
    const periodo = el('periodo').value;
    const dados = itens.filter(i => !periodo || i.periodicidade === periodo);
    if (chart) chart.destroy();
    el('vazio').hidden = dados.length > 0;
    canvas.hidden = !dados.length;
    if (!dados.length) return;
    const labels = dados.map(i => i.data_registro.slice(0,10).split('-').reverse().join('/'));
    if (labels.length === 1) labels.push('');
    const datasets = Object.entries(series).map(([campo,[label,color,axis]]) => ({
        label, data:dados.map(i => i[campo]), borderColor:color, backgroundColor:color,
        yAxisID:axis, tension:0.18, pointRadius:4
    }));
    for (const m of metas.filter(m => !m.concluida)) {
        const [,color,axis] = series[m.metrica];
        datasets.push({label:m.titulo+' ('+axis+')',data:labels.map(()=>m.valor_alvo),
            borderDash:[7,5], pointRadius:0, borderWidth:2, borderColor:color, yAxisID:axis});
    }
    chart = new Chart(canvas, {type:'line',data:{labels,datasets},options:{
        maintainAspectRatio:false,interaction:{mode:'index',intersect:false},
        scales:{kg:{position:'left',title:{display:true,text:'kg'}},
            '%':{position:'right',grid:{drawOnChartArea:false},title:{display:true,text:'%'}}}
    }});
}
el('periodo').addEventListener('change',desenhar);
desenhar();

const cards = [...document.querySelectorAll('.gallery article')];
function filtrar() {
    const termo = el('busca').value.toLowerCase();
    const periodo = el('filtro').value;
    cards.forEach((c,i) => {
        c.hidden = !c.textContent.toLowerCase().includes(termo) || !!(periodo && periodo !== c.dataset.periodo);
        c.style.order = el('ordem').selectedIndex ? -i : i;
    });
    el('sem-fotos').hidden = cards.some(c => !c.hidden);
}
for (const id of ['busca','filtro','ordem']) el(id).addEventListener('input',filtrar);
