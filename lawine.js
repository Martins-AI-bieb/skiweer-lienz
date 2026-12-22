/* Lawinekaart: niveau per hoogte en per probleem de hellingen en hoogte, in het Nederlands.
   Gebruikt door index.html en toeren.html. Gegevens: Euregio-bulletin (CAAMLv6). */
const LAW={
  niveau:{low:1,moderate:2,considerable:3,high:4,very_high:5},
  naam:['onbekend','laag','matig','aanzienlijk','groot','zeer groot'],
  kleur:['#9aa7b2','#ccff66','#ffff00','#ff9900','#ff2a2a','#7a0000'],
  // naam, wat is het, wat betekent het voor jullie
  probleem:{
    new_snow:['Nieuwe sneeuw','Verse sneeuw is nog niet goed vastgeplakt aan de laag eronder.','Wacht liever een dag of twee na flinke sneeuwval en mijd steile hellingen.'],
    wind_slab:['Ventsneeuw (door wind opgehoopt)','De wind heeft sneeuw opgehoopt tot een harde plaat, die in één keer kan afbreken.','Mijd kommen, geulen en plekken achter een graat waar de sneeuw dik en hol klinkt.'],
    persistent_weak_layers:['Oude zwakke laag','Diep in de sneeuw zit een losse, korrelige laag. Daarboven kan een hele plaat wegglijden, soms al door één skiër en ook van een afstand.','Dit zie je niet aan de buitenkant. Blijf ruim weg van steile hellingen, ook eronder.'],
    wet_snow:['Natte sneeuw','Door warmte, zon of regen verliest de sneeuw zijn houvast.','Start vroeg en wees terug voordat het warm wordt.'],
    gliding_snow:['Glijsneeuw','Het hele sneeuwdek glijdt over gladde grond, zoals gras. Dat gebeurt vanzelf en is niet te voorspellen.','Zie je een scheur in de sneeuw? Loop of rust er nooit onder.'],
    cornices:['Overhangende sneeuwranden','Op graten hangt sneeuw over de rand, die kan afbreken.','Blijf ruim van de rand af en loop er niet onder.'],
    no_distinct_avalanche_problem:['Geen duidelijk probleem','Er is niet één oorzaak aan te wijzen.','Blijf opletten op steile hellingen.'],
    favourable_situation:['Gunstige situatie','Het sneeuwdek is over het algemeen stabiel.','Blijf opletten op zeer steile hellingen.']},
  grootte:['','klein, maar kan je laten vallen','middelgroot, kan een mens bedelven','groot, kan een auto bedelven','zeer groot, kan een gebouw verwoesten','extreem groot'],
  plekken:{none:'nauwelijks plekken',few:'enkele plekken',some:'een aantal plekken',many:'veel plekken'},
  los:{very_poor:'gaat zeer makkelijk los',poor:'gaat makkelijk los, één skiër kan genoeg zijn',fair:'gaat vooral los bij grote belasting',good:'zit meestal goed vast'},
  richting:['N','NE','E','SE','S','SW','W','NW'],
  richtingNL:['noorden','noordoosten','oosten','zuidoosten','zuiden','zuidwesten','westen','noordwesten']
};
const lawEsc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const lawEn=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' en '+a[a.length-1];
const lawM=v=>v==='treeline'?'de boomgrens':v+' m';
const lawHoogte=e=>e?.lowerBound&&e?.upperBound?`tussen ${lawM(e.lowerBound)} en ${lawM(e.upperBound)}`:e?.lowerBound?`boven ${lawM(e.lowerBound)}`:e?.upperBound?`onder ${lawM(e.upperBound)}`:'op alle hoogtes';

/* Richtingen op volgorde, beginnend na een gat: west, noordwest, noorden ... */
function lawRichtingen(asp){
  const aan=LAW.richting.map(a=>asp.includes(a)),st=Math.max(0,aan.findIndex((a,i)=>a&&!aan[(i+7)%8]));
  return LAW.richting.map((_,i)=>(st+i)%8).filter(i=>aan[i]).map(i=>LAW.richtingNL[i]);
}
function lawRoos(aspects){
  const p=(g,r)=>`${(50+r*Math.sin(g*Math.PI/180)).toFixed(1)},${(50-r*Math.cos(g*Math.PI/180)).toFixed(1)}`;
  const aan=LAW.richting.map(a=>aspects.includes(a)),n=lawRichtingen(aspects);
  return `<svg class="lawsvg" viewBox="0 0 100 100" role="img" aria-label="Hellingen op het ${lawEsc(lawEn(n))}">${aan.map((a,i)=>`<polygon class="${a?'raak':'vrij'}" points="50,50 ${p(i*45-22.5,35)} ${p(i*45,i%2?41:47)} ${p(i*45+22.5,35)}"/>`).join('')}${
    [['N',0],['O',90],['Z',180],['W',270]].map(([t,g])=>{const [x,y]=p(g,32).split(',');return `<text class="${aan[g/45]?'raak':''}" x="${x}" y="${+y+4}">${t}</text>`}).join('')}</svg>`;
}
/* Berg met gekleurde hoogtebanden: [{e:elevation,kleur,tekst}] */
function lawBerg(banden,label){
  const y=v=>v?46:null; // één scheidslijn is genoeg: de hoogte staat er in tekst naast
  const vlak=banden.map(({e,kleur,tekst})=>{
    let a=8,b=88;if(e?.lowerBound&&e?.upperBound){a=34;b=62}else if(e?.lowerBound)b=y(1);else if(e?.upperBound)a=y(1);
    const l=q=>50-(q-8)*0.55,r=q=>50+(q-8)*0.55;
    return `<polygon points="${l(a)},${a} ${r(a)},${a} ${r(b)},${b} ${l(b)},${b}" fill="${kleur}"/>${tekst?`<text class="cijfer" x="50" y="${a===8&&b<88?41:b===88&&a>8?73:60}">${tekst}</text>`:''}`}).join('');
  const lijn=banden.some(q=>q.e?.lowerBound||q.e?.upperBound);
  return `<svg class="lawsvg" viewBox="0 0 100 100" role="img" aria-label="${lawEsc(label)}"><polygon class="leeg" points="50,8 94,88 6,88"/>${vlak}<polygon class="rand" points="50,8 94,88 6,88"/>${lijn&&!banden.some(q=>q.e?.lowerBound&&q.e?.upperBound)?'<path class="rand" d="M8 46H92"/>':''}</svg>`;
}
/* b = bulletin, namen = gebieden/routes in dit bulletin, raakt = p=>({open:[routenamen],pad:[routenamen]}) (alleen toerpagina) */
function lawineKaart(b,namen,raakt){
  const R=b.dangerRatings||[],P=b.avalancheProblems||[],nv=d=>LAW.niveau[d.mainValue]||0,max=Math.max(0,...R.map(nv));
  const deel=[['earlier','’s Ochtends'],['later','’s Middags']],split=R.some(d=>d.validTimePeriod&&d.validTimePeriod!=='all_day');
  const niveau=(rs,kop)=>{if(!rs.length)return'';
    const s=[...rs].sort((x,y)=>(x.elevation?.upperBound?1:0)-(y.elevation?.upperBound?1:0)); // hoog eerst
    const t=s.map(d=>`<li><span class="lv lv${nv(d)}">${nv(d)||'?'}</span> <b>${LAW.naam[nv(d)]}</b> ${lawEsc(lawHoogte(d.elevation))}</li>`).join('');
    return `<div class="lawrij">${lawBerg(s.map(d=>({e:d.elevation,kleur:LAW.kleur[nv(d)],tekst:nv(d)||'?'})),'Lawinegevaar per hoogte')}<div>${kop?`<b>${kop}</b>`:''}<ul class="lawniv">${t}</ul></div></div>`};
  const kopjes=split?deel.map(([k,n])=>niveau(R.filter(d=>!d.validTimePeriod||d.validTimePeriod==='all_day'||d.validTimePeriod===k),n)).join(''):niveau(R);
  const problemen=P.map(p=>{
    const [naam,wat,doe]=LAW.probleem[p.problemType]||[p.problemType,'',''],asp=p.aspects||[];
    const n=lawRichtingen(asp);
    const waar=asp.length?`${n.length===8?'Op alle hellingen':'Op hellingen op het '+lawEn(n)}, ${lawHoogte(p.elevation)}.`:`${lawHoogte(p.elevation)[0].toUpperCase()+lawHoogte(p.elevation).slice(1)}.`;
    const wanneer={earlier:' Vooral ’s ochtends.',later:' Vooral ’s middags.'}[p.validTimePeriod]||'';
    const feit=[LAW.plekken[p.frequency],p.problemType==='gliding_snow'?'kan vanzelf losgaan':LAW.los[p.snowpackStability],LAW.grootte[p.avalancheSize]&&'grootte: '+LAW.grootte[p.avalancheSize]].filter(Boolean);
    const h=raakt?raakt(p):null;
    return `<div class="lawprob"><h4>${lawEsc(naam)}</h4><div class="lawrij">${asp.length?lawRoos(asp):''}${lawBerg([{e:p.elevation,kleur:'var(--raak)'}],lawHoogte(p.elevation))}<div><b>${lawEsc(waar)}${wanneer}</b>${feit.length?`<ul>${feit.map(x=>`<li>${lawEsc(x[0].toUpperCase()+x.slice(1))}</li>`).join('')}</ul>`:''}</div></div>
      <p>${lawEsc(wat)} <b>${lawEsc(doe)}</b></p>${h?(h.open.length?`<p class="lawraak">Ligt op de route: ${lawEsc(lawEn(h.open))}. Mijd daar het open terrein.</p>`:'')+(h.pad.length?`<p class="lawraak">Kan boven het pad liggen: ${lawEsc(lawEn(h.pad))}. Blijf op het pad, stop niet onder steile hellingen en let op afsluitingen.</p>`:'')+(h.open.length+h.pad.length?'':'<p class="lawmute">De routes lopen vooral over andere hellingen of lager. Je kunt er wel onder of langs komen.</p>'):''}</div>`}).join('');
  const schoon=s=>lawEsc((s||'').replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim());
  const orig=[b.avalancheActivity?.highlights,b.avalancheActivity?.comment,b.snowpackStructure?.comment].map(schoon).filter(Boolean);
  return `<div class="card lawkaart"><h3><span class="lv lv${max}">${max||'?'}</span> ${LAW.naam[max]}</h3><div class="where">${namen.map(lawEsc).join(', ')}</div>
    ${kopjes}${problemen||'<p>Het bulletin noemt geen apart probleem.</p>'}
    ${P.length?'<p class="lawmute">Rood = daar zit het gevaar. Het gaat om steile hellingen buiten de piste, vanaf ongeveer 30 graden.</p>':''}
    ${orig.length?`<details><summary>Originele tekst van de lawinedienst (Engels)</summary>${orig.map(t=>`<p>${t}</p>`).join('')}</details>`:''}</div>`;
}
