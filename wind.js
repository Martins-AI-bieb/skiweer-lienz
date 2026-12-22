/* Windroos per gebied of route. Gebruikt door index.html en toeren.html.
   Elk blad wijst naar de kant waar de wind vandaan komt; hoe langer het blad, hoe meer uren uit die richting. */
const WINDNAAM=['noorden','noordoosten','oosten','zuidoosten','zuiden','zuidwesten','westen','noordwesten'];
function windroos(h,van,tot){
  const n=Array(8).fill(0);let x=0,y=0,som=0,uren=0,stoot=0;
  for(let i=van;i<tot;i++){
    const r=h.wind_direction_10m?.[i],v=h.wind_speed_10m?.[i];
    if(r==null||v==null)continue;
    n[Math.round(r/45)%8]++;uren++;som+=v;stoot=Math.max(stoot,h.wind_gusts_10m?.[i]||0);
    x+=v*Math.sin(r*Math.PI/180);y+=v*Math.cos(r*Math.PI/180);
  }
  if(!uren)return'';
  const gem=som/uren,vast=som?Math.hypot(x,y)/som:0;
  const uit=gem<5?'bijna windstil':vast<0.6?'uit wisselende richting':'uit het '+WINDNAAM[Math.round(((Math.atan2(x,y)*180/Math.PI)+360)%360/45)%8];
  const kleur=stoot>60?'var(--bad)':stoot>40?'var(--acc)':'#2e86de';
  const top=Math.max(...n),p=(g,r)=>`${(50+r*Math.sin(g*Math.PI/180)).toFixed(1)},${(50-r*Math.cos(g*Math.PI/180)).toFixed(1)}`;
  const bladen=n.map((k,i)=>{if(!k)return'';const r=12+22*k/top;return `<polygon points="50,50 ${p(i*45-16,r)} ${p(i*45,r+3)} ${p(i*45+16,r)}"/>`}).join('');
  return `<div class="roos"><svg viewBox="0 0 100 100" role="img" aria-label="Windroos: wind ${uit}">
    <circle cx="50" cy="50" r="37"/><circle cx="50" cy="50" r="19"/><path d="M50 13V87M13 50H87"/>
    <g fill="${kleur}">${bladen}</g><text x="50" y="10">N</text><text x="94" y="54">O</text><text x="50" y="98">Z</text><text x="6" y="54">W</text></svg>
    <div><b>Wind boven: ${uit}</b><span>gemiddeld ${Math.round(gem)} km/u, stoten tot ${Math.round(stoot)} km/u</span></div></div>`;
}

/* Gevoelstemperatuur (windchill, internationale formule); alleen zinvol onder 10 graden en met wat wind. */
function gevoel(t,v){return t==null||v==null?null:t>10||v<4.8?t:13.12+0.6215*t-11.37*v**0.16+0.3965*t*v**0.16}

/* Windbericht in gewone taal: een eigen alinea in het weerbericht.
   lijst = [{naam,h (uurgegevens boven),vers (cm in 72 uur)}], van/tot = uren van de dag, toer = toerpagina, ver = dagen vooruit */
function windbericht(lijst,{van,tot,toer,ver,plek}){
  const en=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' en '+a[a.length-1],r=Math.round;
  const w=lijst.map(({naam,h,vers})=>{
    let som=0,n=0,stoot=-1,piek=van,x=0,y=0,koud=null,temp=null,sleep=0;
    for(let i=van;i<tot;i++){
      const v=h.wind_speed_10m?.[i],g=h.wind_gusts_10m?.[i],d=h.wind_direction_10m?.[i];
      if(v==null||g==null||d==null)continue;
      som+=v;n++;if(g>stoot){stoot=g;piek=i}
      x+=v*Math.sin(d*Math.PI/180);y+=v*Math.cos(d*Math.PI/180);
      const k=gevoel(h.temperature_2m?.[i],v);if(k!=null&&(koud==null||k<koud)){koud=k;temp=h.temperature_2m[i]}
    }
    // sneeuwtransport: uren met genoeg wind sinds 24 uur voor de start
    for(let i=Math.max(van-24,0);i<tot;i++)if(h.wind_speed_10m?.[i]>=25||h.wind_gusts_10m?.[i]>=45)sleep++;
    const helft=van+Math.floor((tot-van)/2),mx=(a,b)=>Math.max(0,...(h.wind_gusts_10m||[]).slice(a,b).filter(q=>q!=null));
    const k8=som&&Math.hypot(x,y)/som>=0.6?r(((Math.atan2(x,y)*180/Math.PI)+360)%360/45)%8:null;
    return{naam,vers,n,gem:n?som/n:0,stoot,uur:h.time?.[piek]?.slice(11,16),koud,temp,k8,sleep,groei:mx(helft,tot)-mx(van,helft)};
  }).filter(q=>q.n);
  if(!w.length)return'';
  const s=[],op=[...w].sort((a,b)=>b.stoot-a.stoot),t=op[0],l=op[op.length-1];
  const uit=q=>q.gem<5?'':q.k8==null?', uit wisselende richting':', uit het '+WINDNAAM[q.k8];
  const kracht=t.stoot>75?'Boven stormt het':t.stoot>60?'Boven staat zeer harde wind':t.stoot>45?'Boven staat harde wind':t.stoot>30?'Boven staat matige wind':'Boven is er weinig wind';
  s.push(`${kracht}: het meest ${plek} ${t.naam}, gemiddeld ${r(t.gem)} km/u met stoten tot ${r(t.stoot)} km/u rond ${t.uur}${uit(t)}.`);
  if(w.length>1&&t.stoot-l.stoot>=15)s.push(`Het rustigst is het ${plek} ${l.naam} (stoten tot ${r(l.stoot)} km/u).`);
  if(t.stoot>30){
    const op1=w.filter(q=>q.groei>=12),af=w.filter(q=>q.groei<=-12);
    if(op1.length>w.length/2)s.push(toer?'De wind trekt in de loop van de ochtend aan: start vroeg en wees op tijd van de top.':'De wind trekt in de loop van de dag aan: ga vroeg.');
    else if(af.length>w.length/2)s.push(toer?'De wind neemt in de loop van de ochtend af: later starten kan prettiger zijn.':'De wind neemt in de loop van de dag af.');
  }
  const k=w.filter(q=>q.koud!=null).sort((a,b)=>a.koud-b.koud)[0];
  if(k&&k.temp-k.koud>=3)s.push(`Door de wind voelt het ${plek} ${k.naam} boven als ${r(k.koud)}°, terwijl het ${r(k.temp)}° is${k.koud<=-20?': bedek je hele gezicht':k.koud<=-12?': neem een winddichte jas en gezichtsbescherming mee':''}.`);
  const hard=op.filter(q=>q.stoot>(toer?35:50));
  if(!toer&&hard.length)s.push(`Hoge liften kunnen stilstaan ${plek} ${en(hard.map(q=>q.naam))}: check de liftstatus voordat je vertrekt.`);
  if(toer){
    if(hard.length)s.push(`Doe de overgang boven, met de huiden eraf, in de luwte ${plek} ${en(hard.map(q=>q.naam))}.`);
    if(t.stoot>60)s.push('Bij stoten boven 60 km/u: keer om bij de boomgrens of kies een route door het bos.');
    const pak=w.filter(q=>q.vers>=10&&q.sleep>=3);
    if(pak.length){
      const ri=[...new Set(pak.map(q=>q.k8).filter(q=>q!=null))];
      const lij=ri.length&&ri.length<=2?`, vooral op hellingen aan de luwe kant: het ${en(ri.map(q=>WINDNAAM[(q+4)%8]))}`:'';
      s.push(`De wind verplaatst de verse sneeuw ${plek} ${en(pak.map(q=>q.naam))}. Daardoor kunnen gevaarlijke pakketten ontstaan${lij}. Mijd open en steile hellingen en kijk in het lawinebulletin.`);
    }
  }
  if(ver>4)s.push('Zo ver vooruit is de wind nog erg onzeker.');
  return s.join(' ');
}
