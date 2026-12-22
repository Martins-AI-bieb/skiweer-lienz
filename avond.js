/* Avondadvies (AI): leest advies.json, dat elke avond door de avondrun wordt gemaakt. Gebruikt door index.html en toeren.html. */
(async()=>{
  const el=document.getElementById('avond');if(!el)return;
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const ymd=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
  let a;
  try{
    // vast adres, zodat het ook werkt als de pagina als bestand op de laptop geopend is
    const r=await fetch('https://martins-ai-bieb.github.io/skiweer-lienz/advies.json?t='+Date.now(),{cache:'no-store'});
    if(!r.ok)return;a=await r.json();
  }catch(e){return}
  const nu=new Date(),morgen=new Date(nu);morgen.setDate(nu.getDate()+1);
  const rel=a.voor===ymd(nu)?'vandaag':a.voor===ymd(morgen)?'morgen':null;
  if(!rel)return; // oud advies niet tonen
  const [y,m,d]=a.voor.split('-').map(Number);
  const dag=new Date(y,m-1,d).toLocaleDateString('nl-NL',{weekday:'long',day:'numeric',month:'long'});
  const g=new Date(a.gemaakt),toen=g.toLocaleDateString('nl-NL',{weekday:'long',day:'numeric',month:'long'})+' om '+g.toLocaleTimeString('nl-NL',{hour:'2-digit',minute:'2-digit'});
  const toer=el.dataset.pagina==='toer';
  const cm=v=>v?(v.hoogst<1?'0':Math.round(v.laagst)===Math.round(v.hoogst)?Math.round(v.hoogst):`${Math.round(v.laagst)}–${Math.round(v.hoogst)}`)+' cm':'–';
  const blok=(k,n,t)=>`<div class="ablok"><h3>${esc(k)}${n?': '+esc(n):''}</h3><p>${esc(t)}</p></div>`;
  const lw=`<div class="ablok"><h3>Lawinegevaar ${a.lawine.niveau?`<span class="lv lv${Number(a.lawine.niveau)||0}">${Number(a.lawine.niveau)||'?'}</span>`:''}</h3><p>${esc(a.lawine.tekst)}</p><p><a href="#lawine">Bekijk welke hellingen en hoogtes ↓</a></p>${a.lawine.geldig?'':'<p class="let">Bij het schrijven was het lawinebulletin voor deze dag er nog niet. Kijk na 17:00 zelf in het officiële bulletin.</p>'}</div>`;
  const tb=blok(a.toer.id?'Toer':'Toer: liever niet',a.toer.naam,a.toer.advies);
  const wd=a.wind?blok('Wind','',a.wind):'';
  el.innerHTML=`<div class="wrap"><h2>Avondadvies voor ${rel}, ${esc(dag)}</h2>
    <p class="sub">Geschreven door AI (Claude) op ${esc(toen)}, op basis van zes weermodellen, meetstations, liftstatus en het lawinebulletin. AI kan fouten maken: het officiële bulletin en de borden ter plekke gaan altijd voor.</p>
    <p class="akort">${esc(a.kort)}</p>
    <p class="zeker z-${esc(a.zekerheid.niveau)}"><b>Zekerheid: ${esc(a.zekerheid.niveau)}</b> ${esc(a.zekerheid.uitleg)}</p>
    <div class="agrid">${toer?tb+wd+lw:blok('Eerste keus',a.eerste.naam,a.eerste.waarom)+blok('Plan B',a.planB.naam,a.planB.waarom)+wd+tb+lw}</div>
    <div class="ablok check"><h3>Check ’s ochtends nog even</h3><ul>${a.ochtend.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>
    ${toer?'':`<details class="cijfers"><summary>De cijfers achter dit advies</summary><div class="heat"><table><thead><tr><th>Gebied</th><th>Liften open</th><th>Sneeuw gemeten</th><th>Nacht ervoor</th><th>Overdag</th><th>Nacht erna</th></tr></thead><tbody>${a.tabel.map(r=>`<tr><th>${esc(r.naam)}</th><td>${esc(r.liften||'–')}</td><td>${r.gemeten_cm==null?'–':esc(r.gemeten_cm)+' cm op '+esc(r.meethoogte)+' m'}</td><td>${cm(r.nacht)}</td><td>${cm(r.dag)}</td><td>${cm(r.erna)}</td></tr>`).join('')}</tbody></table></div><p class="note">Verse sneeuw boven: laagste tot hoogste uitkomst van zes weermodellen. Hoe groter het verschil, hoe onzekerder.</p></details>`}
    ${a.gisteren?`<p class="note"><b>Terugblik:</b> ${esc(a.gisteren)}</p>`:''}</div>`;
  el.hidden=false;
})();
