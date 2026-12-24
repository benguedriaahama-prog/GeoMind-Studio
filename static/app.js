const $=id=>document.getElementById(id);
let model=null,summary=null,visible=[],zoom=1,selected=-1;
const canvas=$("canvas"),ctx=canvas.getContext("2d");
const colors={"Парк":"#128355","Дом":"#b06525","Школа":"#753fbc","Дорога":"#246aa8"};
const palettes={Point:"#116e68",LineString:"#387ca6",Polygon:"#be7b31"};
$("kind").onchange=()=>{const kind=$("kind").value;$("presets").hidden=kind!=="district";$("count").disabled=kind==="district";$("count").parentElement.hidden=kind==="district";$("templates").hidden=kind!=="offline";$("ai-fields").hidden=kind==="offline";$("external-consent").hidden=kind!=="ai";};
function allPoints(g){return g.type==="Point"?[g.coordinates]:g.type==="LineString"?g.coordinates:g.coordinates.flat();}
function draw(){
 const bounds=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;canvas.width=Math.max(1,bounds.width*dpr);canvas.height=Math.max(1,bounds.height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
 const w=bounds.width,h=bounds.height;ctx.fillStyle="#eaf2ef";ctx.fillRect(0,0,w,h);
 if(!model){ctx.fillStyle="#617b79";ctx.font="14px Segoe UI";ctx.textAlign="center";ctx.fillText("Создайте модель для отображения объектов",w/2,h/2);return;}
 const bbox=summary.bbox,cx=(bbox[0]+bbox[2])/2,cy=(bbox[1]+bbox[3])/2,cos=Math.cos(cy*Math.PI/180);
 const spanX=Math.max((bbox[2]-bbox[0])*cos,.006),spanY=Math.max(bbox[3]-bbox[1],.006),scale=Math.min((w-85)/spanX,(h-70)/spanY)*zoom;
 const project=p=>[w/2+(p[0]-cx)*cos*scale,h/2-(p[1]-cy)*scale];
 ctx.strokeStyle="#c7d9d4";ctx.lineWidth=1;ctx.font="10px Segoe UI";ctx.fillStyle="#708984";ctx.textAlign="left";
 const stepX=spanX/(cos*5),stepY=spanY/5;
 for(let i=-6;i<=6;i++){let x=cx+i*stepX,y=cy+i*stepY;let px=project([x,cy])[0],py=project([cx,y])[1];ctx.beginPath();ctx.moveTo(px,0);ctx.lineTo(px,h);ctx.stroke();ctx.fillText(x.toFixed(3)+"°",px+3,13);ctx.beginPath();ctx.moveTo(0,py);ctx.lineTo(w,py);ctx.stroke();ctx.fillText(y.toFixed(3)+"°",4,py-3);}
 model.features.forEach((f,i)=>{if(!visible[i])return;const g=f.geometry,color=colors[f.properties.layer]||palettes[g.type];ctx.strokeStyle=color;ctx.fillStyle=color;ctx.lineWidth=i===selected?3.5:2;
 if(g.type==="Point"){const [x,y]=project(g.coordinates);ctx.beginPath();ctx.arc(x,y,i===selected?9:5,0,Math.PI*2);ctx.fill();ctx.strokeStyle="white";ctx.lineWidth=1.5;ctx.stroke();}
 else if(g.type==="LineString"){ctx.beginPath();g.coordinates.forEach((p,j)=>{const [x,y]=project(p);j?ctx.lineTo(x,y):ctx.moveTo(x,y);});ctx.stroke();}
 else{ctx.beginPath();g.coordinates.forEach(r=>{r.forEach((p,j)=>{const [x,y]=project(p);j?ctx.lineTo(x,y):ctx.moveTo(x,y);});ctx.closePath();});ctx.fillStyle=color+"55";ctx.fill("evenodd");ctx.stroke();}
 if(i===selected){const pts=allPoints(g),[x,y]=project(pts[0]);ctx.fillStyle="#173c39";ctx.font="bold 12px Segoe UI";ctx.fillText(String(f.properties.name||"Объект"),x+10,y-10);}
 });
 ctx.fillStyle="#193e3a";ctx.font="bold 12px Segoe UI";ctx.textAlign="center";ctx.fillText("N ↑",w-22,27);
}
function refresh(data){model=data.model;
 $("legend").replaceChildren();
 for(const [name,color] of Object.entries(colors)){
 const count=model.features.filter(f=>f.properties.layer===name).length;
 if(count){const tag=document.createElement("button");
 tag.setAttribute("aria-pressed","true");
 tag.onclick=()=>{
   const state=tag.getAttribute("aria-pressed")!=="true";
   tag.setAttribute("aria-pressed",String(state));
   model.features.forEach((f,i)=>{
     if(f.properties.layer===name){ visible[i]=state; $("rows").children[i].querySelector("input").checked=state; }
   });
   draw();
 };tag.style.color=color;tag.textContent="● "+name+" × "+count+"　";$("legend").append(tag);}
 }summary=data.summary;visible=model.features.map(()=>true);zoom=1;selected=-1;$("featurecount").textContent=summary.feature_count;$("types").textContent=Object.entries(summary.types).map(([k,v])=>k+" "+v).join(" · ");$("source").textContent=data.kind==="ai"?"OpenRouter · синтетический":["district","local_ml"].includes(data.kind)?"ML · синтетический":"Демо · синтетический";$("bbox").textContent=summary.bbox.map(v=>v.toFixed(4)).join(" / ");$("rows").replaceChildren();$("empty").hidden=true;$("export").disabled=false;
 model.features.forEach((f,i)=>{const tr=document.createElement("tr");[f.properties.name||"Объект "+(i+1),f.geometry.type,f.properties.source].forEach(t=>{const td=document.createElement("td");td.textContent=t;tr.append(td);});const td=document.createElement("td"),check=document.createElement("input");check.type="checkbox";check.checked=true;check.setAttribute("aria-label","Показать объект "+(i+1));check.onchange=()=>{visible[i]=check.checked;draw();};td.append(check);tr.append(td);tr.onclick=e=>{if(e.target!==check){selected=i;draw();}};$("rows").append(tr);});draw();
}
$("generate").onclick=async()=>{const button=$("generate");button.disabled=true;$("export").disabled=true;$("message").textContent="Генерация…";try{const body={kind:$("kind").value,template:$("template").value,prompt:$("prompt").value,consent:$("consent").checked,lat:Number($("lat").value),lon:Number($("lon").value),count:Number($("count").value),seed:Number($("seed").value)};
 const res=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}),data=await res.json();if(!res.ok)throw Error(data.error||"Ошибка");
 refresh(data);$("message").textContent=data.model.model_info?"Локальная ML-модель выбрала: "+data.model.model_info.intent+". Все объекты синтетические.":"Модель готова. Все объекты синтетические.";
 }catch(e){$("message").textContent=e.message+(model?" На карте предыдущий результат.":"");}finally{button.disabled=false;}};
$("zoomout").onclick=()=>{zoom=Math.max(.4,zoom/1.3);draw();};$("zoomin").onclick=()=>{zoom=Math.min(8,zoom*1.3);draw();};$("reset").onclick=()=>{zoom=1;draw();};
$("export").onclick=()=>{if(!model)return;const url=URL.createObjectURL(new Blob([JSON.stringify(model,null,2)],{type:"application/geo+json"})),a=document.createElement("a");a.href=url;a.download="geomind_model.geojson";a.click();URL.revokeObjectURL(url);};
window.addEventListener("resize",draw);fetch("/api/status").then(r=>r.json()).then(d=>$("status").textContent=d.ai_configured?"Локальный ML + OpenRouter":"Локальный ИИ готов").catch(()=>$("status").textContent="Нет соединения");draw();

const initial=$("prompt").value;
function preset(text){$("prompt").value=text;$("generate").click();}
$("sample").onclick=()=>preset(initial);
$("streets").onclick=()=>preset("3 парка, 2 школы, 4 дома и 6 дорог");
$("kind").onchange();$("generate").click();
