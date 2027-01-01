/* Wat is er veranderd in de sneeuwvoorspelling sinds gisteren? Gebruikt door index.html en toeren.html.
   Dichtbij (ongeveer 24 uur): Open-Meteo bewaart de voorspelling van een dag eerder.
   Verder weg geeft Open-Meteo als 'oude' voorspelling stilletjes de nieuwe terug. Daarom vergelijken we die dagen
   met sneeuw.json, dat de avondrun bij elk advies bewaart. Is er geen vergelijking, dan zeggen we dat. */
const VS={uur:null,snaps:null,klaar:false};
const vsKey=a=>`${a.lat},${a.lon},${a.top}`;
const vsNu=()=>new Date().toLocaleString('sv-SE',{timeZone:'Europe/Vienna'}).replace(' ','T').slice(0,13)+':00';
async function verschilLaden(plekken){
  const u='https://previous-runs-api.open-meteo.com/v1/forecast?latitude='+plekken.map(a=>a.lat).join(',')+'&longitude='+plekken.map(a=>a.lon).join(',')+'&elevation='+plekken.map(a=>a.top).join(',')+
    '&hourly=snowfall,snowfall_previous_day1,temperature_2m,temperature_2m_previous_day1&past_days=0&forecast_days=3&timezone=Europe%2FVienna';
  const haal=x=>fetch(x).then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
  const [a,b]=await Promise.allSettled([haal(u),haal('sneeuw.json?t='+Date.now())]);
  VS.uur=null;VS.snaps=null;
  if(a.status==='fulfilled'){const arr=[].concat(a.value);if(arr.length===plekken.length)VS.uur=new Map(plekken.map((p,i)=>[vsKey(p),arr[i].hourly]))}
  if(b.status==='fulfilled'&&Array.isArray(b.value.voorspellingen))VS.snaps=b.value.voorspellingen;
  VS.klaar=true;
}
/* Laatste uur (index) waarvoor de oude voorspelling echt een andere is: daarna zijn ook alle temperaturen gelijk. */
function vsEinde(H){
  let e=-1;for(const h of H)h.temperature_2m.forEach((t,i)=>{const o=h.temperature_2m_previous_day1[i];if(t!=null&&o!=null&&t!==o&&i>e)e=i});
  return e;
}
/* rijen: [{naam,nu,oud}] in cm. Geeft één of meer zinnen. */
function vsZinnen(rijen,plek){
  const en=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' en '+a[a.length-1],r=Math.round;
  if(rijen.every(x=>x.nu<0.5&&x.oud<0.5))return 'er wordt geen sneeuw verwacht, net als in de vorige voorspelling.';
  const v=rijen.map(x=>({...x,d:x.nu-x.oud})),groot=x=>Math.abs(x.d)>=1.5&&Math.abs(x.d)>=0.2*Math.max(x.nu,x.oud);
  const meer=v.filter(x=>groot(x)&&x.d>0).sort((a,b)=>b.d-a.d),minder=v.filter(x=>groot(x)&&x.d<0).sort((a,b)=>a.d-b.d);
  const top=[...v].sort((a,b)=>b.nu-a.nu)[0];
  if(!meer.length&&!minder.length)return `de sneeuwverwachting is vrijwel gelijk gebleven (hooguit ${r(top.nu)} cm, ${plek} ${top.naam}).`;
  const lijst=a=>en(a.slice(0,3).map(x=>`${x.naam} ${r(x.nu)} cm in plaats van ${r(x.oud)}`));
  const kop=!minder.length?'er komt meer sneeuw dan eerst verwacht':!meer.length?'er komt minder sneeuw dan eerst verwacht':'het verschilt per plek';
  const z=[`${kop}.`];
  if(meer.length)z.push(`${minder.length?'Meer':'Het grootste verschil'}: ${plek} ${lijst(meer)}.`);
  if(minder.length)z.push(`${meer.length?'Minder':'Het grootste verschil'}: ${plek} ${lijst(minder)}.`);
  const rest=v.length-meer.length-minder.length;
  if(rest)z.push(rest===1?`${plek[0].toUpperCase()+plek.slice(1)} ${v.find(x=>!groot(x)).naam} verandert er weinig.`:'Op de andere plekken verandert er weinig.');
  return z.join(' ');
}
/* lijst: gebieden of routes met naam, lat, lon, top en T (uurwaarden van de pagina). label: datum -> tekst */
function verschilBericht(lijst,plek,label){
  if(!VS.klaar)return 'Vergelijking laden…';
  const uit=[],nu=vsNu(),som=a=>a.reduce((s,x)=>s+(x||0),0);let vanaf=nu.slice(0,10);
  const H=VS.uur&&lijst.map(a=>VS.uur.get(vsKey(a)));
  if(H&&H.length&&H.every(Boolean)){
    const t=H[0].time,i0=t.indexOf(nu),e=vsEinde([...VS.uur.values()]);
    if(i0>=0&&e-i0>=5){
      // een uurwaarde is de sneeuw van het uur ervoor
      const rijen=lijst.map((a,k)=>({naam:a.name,nu:som(H[k].snowfall.slice(i0+1,e+1)),oud:som(H[k].snowfall_previous_day1.slice(i0+1,e+1))}));
      uit.push(`Vanaf nu tot ${label(t[e].slice(0,10))} ${t[e].slice(11)}: ${vsZinnen(rijen,plek)}`);
      vanaf=t[e].slice(0,10);
    }
  }
  if(!uit.length)uit.push('Voor de komende 24 uur is er nu geen vergelijking met gisteren.');
  // dagen erna, met de bewaarde voorspelling die het dichtst bij 24 uur oud is
  const oud=s=>(Date.now()-new Date(s.gemaakt))/36e5;
  const s=(VS.snaps||[]).filter(x=>oud(x)>=12&&oud(x)<=60).sort((a,b)=>Math.abs(oud(a)-24)-Math.abs(oud(b)-24))[0];
  const perDag=a=>{const m={};a.T.time.forEach((t,i)=>{const d=t.slice(0,10);(m[d]=m[d]||[]).push(a.T.snowfall[i])});return m};
  let later=false;
  // een nieuw gebied staat nog niet in de bewaarde voorspelling: vergelijk de rest en zeg het erbij
  const mist=s?lijst.filter(a=>!s.dagen[vsKey(a)]).map(a=>a.name):[];
  if(s)lijst=lijst.filter(a=>s.dagen[vsKey(a)]&&a.T);
  if(s&&lijst.length){
    const P=lijst.map(perDag),dagen=Object.keys(P[0]).filter(d=>d>vanaf&&lijst.every((a,k)=>s.dagen[vsKey(a)][d]!=null&&P[k][d]?.length===24&&P[k][d].every(x=>x!=null))).slice(0,7);
    if(dagen.length){
      const rijen=lijst.map((a,k)=>({naam:a.name,nu:som(dagen.map(d=>som(P[k][d]))),oud:som(dagen.map(d=>s.dagen[vsKey(a)][d]))}));
      const g=new Date(s.gemaakt).toLocaleString('nl-NL',{timeZone:'Europe/Vienna',weekday:'long',hour:'2-digit',minute:'2-digit'});
      uit.push(`De dagen erna (${dagen.length>1?label(dagen[0])+' tot en met '+label(dagen.at(-1)):label(dagen[0])}), vergeleken met de voorspelling van ${g}: ${vsZinnen(rijen,plek)}${mist.length?` Nog niet te vergelijken: ${mist.join(', ')}.`:''}`);
      later=true;
    }
  }
  if(!later)uit.push('Voor de dagen erna is er nog geen bewaarde voorspelling van gisteren om mee te vergelijken.');
  return uit.join(' ');
}
