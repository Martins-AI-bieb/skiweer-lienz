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
