function startsWord(q,t){const A={rct:['randomized','randomised','ngẫu nhiên'],rcts:['randomized','randomised','ngẫu nhiên']};t=t.toLocaleLowerCase();return String(q).toLocaleLowerCase().split(/\s+/).filter(Boolean).every(w=>new RegExp('(?<![\\p{L}\\p{N}_])'+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'u').test(t)||(A[w]||[]).some(a=>t.includes(a)))}
'use strict';
const $=id=>document.getElementById(id), token=document.querySelector('meta[name=panda-token]').content;
let data=null,status=null,projects=[],project=null,view='welcome',runId=null,cursor=0,pollTimer=null,pollBusy=false,toastTimer=null;
const names={welcome:'Chào mừng',home:'Tổng quan',manage:'Quản lý dự án',agent:'Panda Agent',bamboo:'Bamboo',files:'File dự án',setup:'Cài đặt & kết nối'};
const LOCAL_URLS={ollama:'http://127.0.0.1:11434',lmstudio:'http://127.0.0.1:1234',llamacpp:'http://127.0.0.1:8080',custom:''};
const workflows=[['◇','Thiết kế PowerPoint','Journal club, seminar, báo cáo PhD, hội nghị.','medical-deck','PPTX','Tạo bài thuyết trình khoa học từ tài liệu nguồn. '],['◎','Journal club từ bài báo','Thẩm định theo đúng thiết kế, mỗi câu trả lời trích từ bài; phiếu thẩm định và slide.','journal-club','PPTX','Thẩm định bài báo đã tải lên cho buổi journal club, rồi dựng phiếu thẩm định và slide. Đối tượng và thời lượng: '],['↻','Làm lại slide cũ','Giữ nội dung và số liệu, dựng lại theo template, bớt chữ, thêm ghi chú.','deck-makeover','PPTX','Làm lại bộ slide đã tải lên: giữ nguyên nội dung và số liệu, dựng lại gọn hơn theo template. '],['✚','Báo cáo ca lâm sàng','Từ tóm tắt bệnh án ra slide: diễn tiến, bảng xét nghiệm, bàn luận, bài học.','case-presentation','PPTX','Làm slide báo cáo ca lâm sàng từ tóm tắt bệnh án (đã ẩn danh): '],['?','Câu hỏi trắc nghiệm từ bài giảng','Câu hỏi có đáp án, giải thích và slide nguồn; xuất Word, Moodle; tài liệu phát tay.','teaching-materials','DOCX','Soạn câu hỏi trắc nghiệm và tài liệu phát tay từ bài giảng đã tải lên. Đối tượng và số câu: '],['◫','Bài giảng theo mục tiêu','Mục tiêu học tập đo được, dàn ý theo trọng số, bảng đối chiếu mục tiêu với slide và câu hỏi.','teaching-materials','DOCX','Lập dàn ý bài giảng từ mục tiêu học tập và bảng đối chiếu mục tiêu với câu hỏi. Đối tượng, thời lượng và mục tiêu: '],['▣','Che thông tin trên ảnh','Tìm và che họ tên, mã bệnh nhân, ngày sinh in trên phim, ảnh nội soi, ảnh chụp màn hình.','image-deidentify','PPTX','Kiểm tra và che thông tin người bệnh trên các ảnh trong tài liệu đã tải lên. '],['▤','Scientific Poster','Poster hội nghị, khổ in và e-poster.','presentation-bamboo','PPTX','Thiết kế scientific poster từ tài liệu nguồn. '],['⌕','Tổng quan tài liệu','Tìm kiếm, đánh giá và tổng hợp bằng chứng khoa học.','literature-review','Markdown','Thực hiện tổng quan tài liệu về: '],['✎','Viết bài báo khoa học','Manuscript, abstract, discussion, peer review.','scientific-writing','DOCX','Hỗ trợ viết bài báo khoa học dựa trên tài liệu đã cung cấp. '],['≡','Abstract hội nghị','Đối chiếu với thông báo hội nghị: giới hạn chữ, đề mục, viết tắt; số liệu khớp kết quả; bản Việt và Anh.','conference-abstract','DOCX','Kiểm tra abstract hội nghị đã tải lên theo thông báo của hội nghị (tên hội nghị, loại bài): '],['☑','Kiểm tra trước khi nộp','Đối chiếu bản thảo với hướng dẫn tác giả của tạp chí: việc cần sửa, danh sách kiểm tra.','submission-readiness','HTML','Kiểm tra bản thảo đã tải lên theo hướng dẫn tác giả của tạp chí (tạp chí, loại bài): '],['↩','Trả lời phản biện','Tách từng ý của phản biện, trả lời từng ý, kiểm tra mỗi chỉnh sửa có trong bản thảo mới.','reviewer-response','DOCX','Soạn thư trả lời phản biện từ thư quyết định đã tải lên, kèm bản thảo đã sửa. Tạp chí: '],['§','Đề cương và cỡ mẫu','Tính cỡ mẫu có nguồn công thức, bảng biến số, phiếu thu thập, file nhập liệu.','research-protocol','DOCX','Xây dựng đề cương nghiên cứu (thiết kế, cỡ mẫu, biến số, phiếu thu thập). Câu hỏi nghiên cứu: '],['∑','Phân tích số liệu','Từ file Excel, CSV hoặc SPSS ra bảng 1, phép kiểm, RR, OR, KTC 95%.','data-analysis','DOCX','Phân tích số liệu nghiên cứu đã tải lên (kiểm tra số liệu, bảng 1, so sánh kết cục). Biến nhóm và kết cục: '],['¶','Kiểm tra trình bày luận văn','Đối chiếu file Word với quy định của trường: lề, phông, giãn dòng, bảng, hình.','thesis-format','HTML','Kiểm tra trình bày luận văn đã tải lên theo quy định của trường (đã tải lên hoặc dán vào đây): '],['⎔','Nghiên cứu Dry Lab / Wet Lab','Lập kế hoạch, phân tích nghiên cứu và trình bày kết quả.','auto','Auto','Hỗ trợ nghiên cứu dry lab / wet lab. Mục tiêu: '],['◈','Đề cương PhD / Grant','Research gap, specific aims, phương pháp và timeline.','research-grants','DOCX','Xây dựng đề cương nghiên cứu. Mục tiêu: ']];
function el(tag,cl,text){let e=document.createElement(tag);if(cl)e.className=cl;if(text!==undefined)e.textContent=text;return e;}
function toast(t){$('toast').textContent=String(t);$('toast').classList.remove('hidden');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.add('hidden'),5000);}
async function api(path,body){let opts={headers:{'X-Panda-Token':token}};if(body!==undefined){opts.method='POST';opts.headers['Content-Type']='application/json';opts.body=JSON.stringify(body);}let r=await fetch(path,opts);let d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d;}
async function guard(fn){try{await fn();}catch(e){toast(e.message||e);}}
function navigate(v){view=v;document.querySelectorAll('.view').forEach(e=>e.classList.toggle('hidden',e.id!==v));document.querySelectorAll('#nav button').forEach(e=>e.classList.toggle('active',e.dataset.view===v));$('crumb').textContent=t(names[v]);document.querySelector('.sidebar').classList.remove('open');window.scrollTo(0,0);if(v==='bamboo')renderBamboo();if(v==='setup'){checkAll();checkUpdate();loadTools().catch(e=>toast(e.message));}if(v==='welcome'){renderWelcome();if(checked())['claude','codex'].forEach(k=>runCheck(k));}if(v==='manage')guard(renderManage);if(v==='files'&&project)guard(()=>loadProject(project.id,false));}
function workflow(w){$('skill').value=w[3];$('format').value=w[4];$('prompt').value=t(w[5]);renderJobLine();navigate('agent');$('prompt').focus();}
function renderHome(){let a=$('stats');a.replaceChildren();[[data.skills.length,'Skill tích hợp'],[Object.keys(data.bamboo.patterns).length,'Kiểu slide'],[data.bamboo.scenarios.filter(s=>s.kind==='recipe').length,'Bộ khung bài'],[data.posters.scenarios.length,'Mẫu poster']].forEach(([n,s])=>{let d=el('div','stat');d.append(el('strong','',n),el('small','',t(s)));a.append(d);});$('workflows').replaceChildren();for(let [i,w] of workflows.entries()){let b=el('button','workflow');b.append(el('span','work-no',String(i+1).padStart(2,'0')),el('strong','',t(w[1])),el('p','',t(w[2])),el('span','arrow',t('Bắt đầu →')));b.onclick=()=>workflow(w);$('workflows').append(b);}}
function fillSelects(){for(let s of data.skills){let o=el('option','',s.label);o.value=s.id;$('skill').append(o);}for(let [id,th] of Object.entries(data.bamboo.themes)){for(let sel of ['theme','pickTheme','bambooTheme']){let o=el('option','',th.label);o.value=id;$(sel).append(o);}}let cm=localStorage.getItem('panda-claude-model');if(cm&&[...$('model').options].some(o=>o.value===cm))$('model').value=cm;$('claudeModelId').value=localStorage.getItem('panda-claude-model-id')||'';$('codexModel').value=localStorage.getItem('panda-codex-model')||'';noteText();for(let s of [...data.bamboo.scenarios,...data.posters.scenarios]){let o=el('option');o.value=s.id;o.label=s.vi+' / '+s.en;$('scenarioList').append(o);}renderJobLine();}
function svgEl(tag,attrs){let e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(let [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));return e;}
// Bamboo drawings. A slide or poster is drawn from its pattern regions; each region kind gets a small glyph
// (bars, curve, table, image, flow…) so a layout reads at a glance, and the large preview adds region labels.
function groupName(g){let p=String(g||'').split(' / ');return p.length>1?(LANG==='en'?p.slice(1).join(' / '):p[0]):String(g||'');}
function themeOf(id){return data.bamboo.themes[id]||data.bamboo.themes.academic;}
function glyph(svg,kind,x,y,w,h,c){if(w<8||h<6)return;const A='#'+c.accent,M='#'+c.muted,I='#'+c.ink,B='#'+c.border,P='#'+c.bg;
  let R=(a,b,ww,hh,f,o)=>svg.append(svgEl('rect',{x:a,y:b,width:Math.max(0,ww),height:Math.max(0,hh),fill:f,opacity:o===undefined?1:o}));
  let L=(pts,col,sw)=>svg.append(svgEl('polyline',{points:pts.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' '),fill:'none',stroke:col,'stroke-width':sw||1}));
  let C=(a,b,r,f)=>svg.append(svgEl('circle',{cx:a,cy:b,r,fill:f}));
  let axes=()=>{R(x,y+h-.7,w,.7,M);R(x,y,.7,h,M);};
  let at=(pts)=>pts.map(([a,b])=>[x+a*w,y+b*h]);
  switch(kind){
  case 'hero':R(x,y+h*.2,w*.82,Math.min(9,h*.2),I);R(x,y+h*.2+Math.min(9,h*.2)+4,w*.55,Math.min(4,h*.08),A);R(x,y+h*.72,w*.4,1.6,M);break;
  case 'metric':{let n=Math.max(1,Math.min(4,Math.round(w/Math.max(h,18))));let cw=w/n;for(let i=0;i<n;i++){R(x+i*cw,y+h*.15,cw*.55,Math.min(12,h*.38),A);R(x+i*cw,y+h*.15+Math.min(12,h*.38)+3,cw*.75,1.6,M);}break;}
  case 'bar':case 'chart':{let hs=[.45,.8,.32,.62,.92,.5],bw=w/hs.length;axes();hs.forEach((v,i)=>R(x+i*bw+bw*.2,y+h-v*h*.92,bw*.6,v*h*.92,i%2?M:A,i%2?.55:1));break;}
  case 'waterfall':{let bw=w/7;axes();for(let i=0;i<7;i++){let v=.15+.12*i;R(x+i*bw+bw*.2,y+h*(1-v)-h*.06,bw*.6,h*v*.9,i>3?M:A,i>3?.6:1);}break;}
  case 'trend':axes();L(at([[0,.8],[.2,.62],[.4,.68],[.6,.4],[.8,.32],[1,.15]]),A,1.4);L(at([[0,.9],[.2,.84],[.4,.8],[.6,.7],[.8,.66],[1,.6]]),M,1);break;
  case 'survival':axes();L(at([[0,.05],[.18,.05],[.18,.2],[.42,.2],[.42,.34],[.7,.34],[.7,.45],[1,.45]]),A,1.4);L(at([[0,.05],[.12,.05],[.12,.3],[.35,.3],[.35,.55],[.62,.55],[.62,.75],[1,.75]]),M,1.1);break;
  case 'roc':axes();L(at([[0,1],[1,0]]),B,.8);L(at([[0,1],[.06,.45],[.2,.2],[.5,.08],[1,0]]),A,1.4);break;
  case 'calibration':axes();L(at([[0,1],[1,0]]),B,.8);[[.1,.88],[.3,.66],[.5,.52],[.7,.27],[.9,.14]].forEach(([a,b])=>C(x+a*w,y+b*h,1.4,A));break;
  case 'scatter':axes();[[.1,.8],[.18,.6],[.25,.72],[.33,.5],[.42,.55],[.5,.38],[.58,.45],[.66,.28],[.74,.33],[.82,.2],[.9,.15],[.3,.85],[.7,.6]].forEach(([a,b],i)=>C(x+a*w,y+b*h,1.3,i%3?A:M));break;
  case 'forest':{R(x+w*.55,y,.7,h,M);let n=Math.max(3,Math.min(7,Math.floor(h/7)));for(let i=0;i<n-1;i++){let cy=y+(i+.5)*h/n,cx=x+w*(.35+((i*37)%30)/100);R(cx-w*.14,cy-.35,w*.28,.7,I);R(cx-1.6,cy-1.6,3.2,3.2,A);}let cy=y+(n-.5)*h/n,cx=x+w*.48;svg.append(svgEl('polygon',{points:[[cx-w*.1,cy],[cx,cy-2.4],[cx+w*.1,cy],[cx,cy+2.4]].map(p=>p.join(',')).join(' '),fill:A}));break;}
  case 'table':{let rows=Math.max(2,Math.min(7,Math.floor(h/6))),rh=h/rows;R(x,y,w,rh*.8,A,.85);for(let i=1;i<rows;i++)R(x,y+i*rh,w,.5,B);for(let j=1;j<4;j++)R(x+j*w/4,y,.5,h,B);break;}
  case 'matrix':{for(let i=0;i<3;i++)for(let j=0;j<3;j++)R(x+j*w/3+1,y+i*h/3+1,w/3-2,h/3-2,(i+j)%2?A:B,(i+j)%2?.35:.6);break;}
  case 'heatmap':{let cols=8,rows=5;for(let i=0;i<rows;i++)for(let j=0;j<cols;j++)R(x+j*w/cols,y+i*h/rows,w/cols-.5,h/rows-.5,A,.12+((i*5+j*3)%9)/10);break;}
  case 'image':{R(x,y,w,h,B,.55);L(at([[0,.95],[.3,.5],[.5,.75],[.7,.35],[1,.9]]),M,1.1);C(x+w*.78,y+h*.25,Math.min(w,h)*.08,P);break;}
  case 'flow':case 'pathway':{let tall=h>w*1.1,n=Math.max(2,Math.min(4,Math.floor((tall?h:w)/26)));if(tall){let bh=Math.min(10,h/(n*1.6));for(let i=0;i<n;i++){let by=y+i*bh*1.6;R(x+w*.15,by,w*.7,bh,i?B:A,i?1:.85);if(i)R(x+w*.5-.4,by-bh*.6,.8,bh*.6,M);}}else{let bw=w/(n*1.5-.5),bh=Math.min(12,h*.45),by=y+(h-bh)/2;for(let i=0;i<n;i++){let bx=x+i*bw*1.5;R(bx,by,bw,bh,i?B:A,i?1:.85);if(i)R(bx-bw*.5,by+bh/2-.4,bw*.5,.8,M);}}break;}
  case 'timeline':{R(x,y+h*.5,w,.8,M);for(let i=0;i<5;i++){let cx=x+w*(.06+i*.22);C(cx,y+h*.5+.4,2,i%2?M:A);R(cx-w*.06,y+h*(i%2?.66:.22),w*.12,1.6,M);}break;}
  case 'gantt':{let n=Math.max(3,Math.min(6,Math.floor(h/6)));for(let i=0;i<n;i++)R(x+w*(.05+i*.12),y+i*h/n+1,w*(.3+(i%3)*.1),h/n-2.5,i%2?M:A,i%2?.6:1);break;}
  case 'network':{let N=[[.15,.3],[.4,.15],[.7,.3],[.3,.7],[.6,.75],[.88,.65],[.5,.45]];[[0,6],[1,6],[2,6],[3,6],[4,6],[5,2],[4,5],[0,3]].forEach(([a,b])=>L(at([N[a],N[b]]),B,.8));N.forEach(([a,b],i)=>C(x+a*w,y+b*h,i===6?3:2,i===6?A:M));break;}
  default:{let n=Math.max(1,Math.min(6,Math.floor(h/6)));for(let i=0;i<n;i++)R(x,y+i*6+1,Math.max(0,w*(i%2?.64:.9)),1.6,M);}
  }
}
function svgText(svg,x,y,text,size,fill,weight,maxW){let n=Math.max(4,Math.floor(maxW/(size*.52)));let s=String(text);if(s.length>n)s=s.slice(0,n-1)+'…';let e=svgEl('text',{x,y,'font-size':size,fill,'font-weight':weight||500,'font-family':'Inter, Arial, sans-serif'});e.textContent=s;svg.append(e);}
// One slide, 16:9. labels: draw region names (large preview); otherwise a short accent bar stands for them.
function slideSvg(regions,c,labels,title,num){let svg=svgEl('svg',{viewBox:'0 0 240 135',role:'img'});let R=(x,y,w,h,f,s)=>svg.append(svgEl('rect',{x,y,width:Math.max(0,w),height:Math.max(0,h),fill:f,stroke:s||'none','stroke-width':.6}));
  R(0,0,240,135,'#'+c.bg);if(title)svg.append(Object.assign(svgEl('title',{}),{textContent:title}));
  if(c.mode==='side'){R(9,8,3,11,'#'+c.accent);R(16,9,140,6,'#'+c.ink);R(16,17,70,2,'#'+c.muted);}
  else if(c.mode==='minimal'){R(10,8,120,8,'#'+c.ink);R(10,20,24,1.6,'#'+c.accent);}
  else{R(10,9,150,6,'#'+c.ink);R(10,21,220,1.2,'#'+c.accent);}
  const X=10,Y=28,W=220,H=99;
  for(let r of regions){let x=X+r.x*W,y=Y+r.y*H,w=r.w*W-3,h=r.h*H-3;if(w<4||h<4)continue;
    if(c.mode==='minimal'){R(x,y,w,.6,'#'+c.border);}else R(x,y,w,h,'#'+c.panel,'#'+c.border);
    let top=y+4;if(labels&&r.label){svgText(svg,x+4,y+7.5,r.label,5,'#'+c.accent,650,w-8);top=y+11;}else if(r.kind!=='hero'){R(x+4,y+4,w*.5,2.4,'#'+c.accent);top=y+10;}
    glyph(svg,r.kind,x+4,top,w-8,y+h-top-4,c);}
  R(10,129,60,1.2,'#'+c.muted);if(num){let n=svgEl('text',{x:230,y:131.5,'text-anchor':'end','font-size':5,fill:'#'+c.muted,'font-weight':600,'font-family':'Inter, Arial, sans-serif'});n.textContent=String(num);svg.append(n);}return svg;}
function posterRegions(s,orient){let p=data.posters.patterns[s.pattern];return p[orient].map(([x,y,w,h],i)=>{let slot=p.slots[i]||'';let kind=/result|data|finding/.test(slot)?(i%2?'trend':'bar'):/figure|image/.test(slot)?'image':/method|design|workflow|approach/.test(slot)?'flow':'text';return {x:x/12,y:y/12,w:w/12,h:h/12,kind,label:(s.labels&&s.labels[slot])||slot};});}
function posterSvg(s,c,orient,labels){let land=orient!=='portrait',VW=land?240:170,VH=land?170:240,svg=svgEl('svg',{viewBox:'0 0 '+VW+' '+VH,role:'img'});let R=(x,y,w,h,f,st)=>svg.append(svgEl('rect',{x,y,width:Math.max(0,w),height:Math.max(0,h),fill:f,stroke:st||'none','stroke-width':.6}));
  R(0,0,VW,VH,'#'+c.bg);R(0,0,VW,22,'#'+c.panel);R(8,6,VW*.62,6,'#'+c.ink);R(8,15,VW*.38,2,'#'+c.muted);R(0,22,VW,1.4,'#'+c.accent);
  const X=7,Y=28,W=VW-14,H=VH-34;
  for(let r of posterRegions(s,orient)){let x=X+r.x*W,y=Y+r.y*H,w=r.w*W-3,h=r.h*H-3;R(x,y,w,h,'#'+c.panel,'#'+c.border);let top=y+4;if(labels){svgText(svg,x+3,y+7,r.label,4.6,'#'+c.accent,650,w-6);top=y+10;}else{R(x+3,y+3,w*.5,2.2,'#'+c.accent);top=y+8;}glyph(svg,r.kind,x+3,top,w-6,y+h-top-3,c);}
  return svg;}
function thumbnail(s,poster,themeId){let c=themeOf(themeId||s.theme);return poster?posterSvg(s,c,'landscape',false):slideSvg(data.bamboo.patterns[s.sequence[0]].regions,c,false,'',1);}
function chooseScenario(s,poster,theme){$('scenario').value=s.id;$('theme').value=theme===undefined?(s.theme||''):theme;showPick();$('skill').value=poster?'presentation-bamboo':'medical-deck';$('format').value='PPTX';$('prompt').value=t(poster?'Thiết kế scientific poster':'Tạo bài thuyết trình')+' '+t('theo bố cục Bamboo')+' '+s.id+' ('+s.en+'). ';navigate('agent');$('prompt').focus();toast(t('Đã chọn')+' '+s.id+' · '+(LANG==='en'?s.en:s.vi));}
function layoutCards(box,poster,keep,q,themeId,onPick,label){let all=poster?data.posters.scenarios:data.bamboo.scenarios;let list=all.filter(s=>keep(s)&&(!q||startsWord(q,[s.id,s.vi,s.en,s.group,s.guidance].join(' '))));if(!poster)list.sort((a,b)=>(a.kind===b.kind?0:a.kind==='recipe'?-1:1));box.replaceChildren();for(let s of list){let card=el('div','bamboo-card');card.append(thumbnail(s,poster,themeId),el('span','tag',s.id+' · '+(poster?'Poster':s.slides+' slide')),el('h3','',LANG==='en'?s.en:s.vi),el('p','',LANG==='en'?s.vi:s.en));let b=el('button','outline',t(label));b.onclick=()=>onPick(s,poster);card.append(b);box.append(card);}if(!list.length)box.append(el('p','muted',t('Không tìm thấy bố cục phù hợp.')));return list.length;}
// A select rebuilt from [value,label] pairs; `want` is the value to show (undefined keeps the current one if it still exists).
function bbSelect(sel,first,items,want){let v=want===undefined?sel.value:want;sel.replaceChildren();let o=el('option','',t(first));o.value='';sel.append(o);for(let [id,name] of items){let x=el('option','',name);x.value=id;sel.append(x);}sel.value=items.some(([id])=>id===v)?v:'';}
// Bamboo is organised in three layers: talks (what is presented), jobs (what one slide has to say; each of the
// 60 slide types belongs to one job) and scenarios (recipes of several slides, examples of one slide type).
// bbSuggest follows the rules of skills/presentation-bamboo/scripts/bamboo_suggest.py, so Studio, the script
// and the MCP app give the same three picks.
function nameOf(x){return x?(LANG==='en'?x.en:x.vi):'';}
function patName(pid){let p=data.bamboo.patterns[pid];return LANG==='en'?p.label:p.vi;}
function jobOf(id){return data.bamboo.jobs.find(j=>j.id===id);}
function talkNames(s){return (s.talk||[]).map(id=>nameOf(data.bamboo.talks.find(x=>x.id===id))).join(' · ');}
function examplesOf(pid){return data.bamboo.scenarios.filter(s=>s.kind==='example'&&s.sequence[0]===pid);}
function recipesWith(pid){return data.bamboo.scenarios.filter(s=>s.kind==='recipe'&&s.sequence.includes(pid));}
function bbNorm(s){return String(s||'').toLocaleLowerCase().replace(/đ/g,'d').normalize('NFD').replace(/\p{Mn}/gu,'');}
function bbHas(w,text){return new RegExp('(?<![\\p{L}\\p{N}_])'+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'u').test(text);}
let bbUseCount=null;function bbUses(pid){if(!bbUseCount){bbUseCount={};for(let x of data.bamboo.scenarios)for(let p of new Set(x.sequence))bbUseCount[p]=(bbUseCount[p]||0)+1;}return bbUseCount[pid]||0;}
function bbScore(s,talk,job,q){const P=data.bamboo.patterns;let pts=0,why=[];
  if(talk){if(!(s.talk||[]).includes(talk))return null;pts+=4;}
  if(job){let inJob=s.sequence.filter(p=>P[p].job===job);if(!inJob.length)return null;pts+=(s.kind==='example'?6:2+Math.min(inJob.length,3))+Math.min(bbUses(inJob[0]),20)/10;why.push(['type',inJob[0]]);}
  else if(s.kind==='recipe')pts+=3+(s.sequence.some(p=>p==='cover'||p==='summary')?2:0)+Math.min(s.slides,6)/3;
  let words=bbNorm(q).match(/[\p{L}\p{N}_-]+/gu)||[];
  if(words.length){let labels=s.sequence.map(p=>P[p].label+' '+P[p].vi).join(' '),title=bbNorm(s.vi+' '+s.en),body=bbNorm(s.group+' '+s.guidance+' '+s.sequence.join(' ')+' '+labels);
    let hit=words.filter(w=>bbHas(w,title)||bbHas(w,body));if(!hit.length)return null;pts+=hit.reduce((a,w)=>a+(bbHas(w,title)?5:1),0);why.push(['words',hit.join(' ')]);}
  if(s.kind==='recipe')why.push(['slides',s.slides]);return [pts,why];}
function bbSuggest(talk,job,q,n=3){let out=[],seen=new Set();
  for(let tk of talk?[talk,'']:['']){let r=[];for(let s of data.bamboo.scenarios){let x=bbScore(s,tk,job,q);if(x)r.push([x[0],s,x[1]]);}r.sort((a,b)=>b[0]-a[0]||(a[1].id<b[1].id?-1:1));
    for(let [,s,why] of r){let key=s.sequence.join(',');if(out.some(o=>o.s.id===s.id)||seen.has(key))continue;seen.add(key);out.push({s,why:(tk&&talk?[['talk',talk]]:[]).concat(why)});if(out.length>=n)return out;}}
  return out;}
function bbWhy(why){return why.map(([k,v])=>k==='talk'?t('hợp với')+' '+nameOf(data.bamboo.talks.find(x=>x.id===v)):k==='type'?t('kiểu slide')+': '+patName(v):k==='words'?t('khớp')+': '+v:t('bộ khung {n} slide').replace('{n}',v)).join('; ');}
// Bamboo library page: suggestions, slide types by job, whole-talk recipes, posters and styles, with a detail
// panel that shows every slide of the choice with its regions labelled, so a choice is made by content, not by ID.
let bbTab='suggest',bbOrient='landscape',bbTalk='',bbJob='';const bbSel={suggest:null,types:null,recipes:null,posters:null,styles:null};const bbF={job:'',talk:'',rjob:'',pgroup:''};
const MODES={rule:'Tiêu đề có đường kẻ màu nhấn',side:'Thanh màu cạnh tiêu đề',minimal:'Tối giản, tiêu đề lớn'};
function bbTheme(s){return $('bambooTheme').value||(s&&s.theme)||'academic';}
function bbCard(selected){let b=el('button','bamboo-card'+(selected?' selected':''));b.type='button';b.setAttribute('aria-pressed',selected?'true':'false');return b;}
function bbMark(box,card){box.querySelectorAll('.bamboo-card').forEach(x=>{x.classList.toggle('selected',x===card);x.setAttribute('aria-pressed',x===card?'true':'false');});}
function bbReveal(){if(window.innerWidth<1180)$('bambooDetail').scrollIntoView({behavior:'smooth',block:'start'});}
function swatches(c){let d=el('div','bb-palette');for(let k of ['bg','ink','accent','panel','border']){let i=el('i');i.style.background='#'+c[k];i.title=k+' #'+c[k];d.append(i);}return d;}
function bbChips(label,items,cur,onPick){let w=el('div','bb-ask');w.append(el('h4','',t(label)));let row=el('div','bb-chips');for(let [id,name] of items){let b=el('button','bb-chip'+(id===cur?' active':''),name);b.type='button';b.setAttribute('aria-pressed',id===cur?'true':'false');b.onclick=()=>onPick(id);row.append(b);}w.append(row);return w;}
function bbGo(tab,set){bbTab=tab;Object.assign(bbF,set||{});$('bambooSearch').value='';renderBamboo();window.scrollTo(0,0);}
function bbScenarioCard(box,s,tab,sub){let card=bbCard(s.id===bbSel[tab]);card.append(thumbnail(s,tab==='posters',$('bambooTheme').value),el('span','tag',s.id+' · '+(tab==='posters'?'Poster':s.slides+' slide')),el('h3','',nameOf(s)),el('p',tab==='suggest'?'bb-why':'',sub));card.onclick=()=>{bbSel[tab]=s.id;bbMark(box,card);bbDetail();bbReveal();};box.append(card);}
function renderBamboo(){if(!data)return;const B=data.bamboo,tab=bbTab,q=$('bambooSearch').value.trim(),box=$('bambooResults');
  $('nTypes').textContent=Object.keys(B.patterns).length;$('nRecipes').textContent=B.scenarios.filter(s=>s.kind==='recipe').length;$('nPosters').textContent=data.posters.scenarios.length;$('nStyles').textContent=Object.keys(B.themes).length;
  document.querySelectorAll('#bambooTabs button').forEach(b=>{b.classList.toggle('active',b.dataset.tab===tab);b.setAttribute('aria-selected',b.dataset.tab===tab?'true':'false');});
  const jobs=B.jobs.map(j=>[j.id,nameOf(j)]),talks=B.talks.map(x=>[x.id,nameOf(x)]);
  $('bambooTalk').classList.toggle('hidden',tab!=='recipes');$('bambooGroup').classList.toggle('hidden',!['types','recipes','posters'].includes(tab));$('bambooTheme').classList.toggle('hidden',tab==='styles');
  $('bambooSearch').placeholder=t(tab==='suggest'?'Thêm từ khoá nếu muốn: forest plot, ALI, Western blot...':'Tìm RCT, RNA-seq, Western blot, ALI...');
  box.classList.toggle('styles',tab==='styles');box.replaceChildren();
  if(tab==='suggest'){
    box.append(bbChips('Bạn đang trình bày gì?',[['',t('Chưa chọn')],...talks],bbTalk,id=>{bbTalk=id;bbSel.suggest=null;renderBamboo();}),bbChips('Slide này cần nói gì?',[['',t('Cả bài')],...jobs],bbJob,id=>{bbJob=id;bbSel.suggest=null;renderBamboo();}));
    let list=bbSuggest(bbTalk,bbJob,q);if(!list.some(x=>x.s.id===bbSel.suggest))bbSel.suggest=list.length?list[0].s.id:null;
    for(let {s,why} of list)bbScenarioCard(box,s,'suggest',bbWhy(why));
    let more=el('div','bb-more');
    if(bbJob){let b=el('button','text-btn',t('Xem mọi kiểu slide của việc này')+' ('+jobOf(bbJob).patterns.length+') →');b.type='button';b.onclick=()=>bbGo('types',{job:bbJob});more.append(b);}
    let b=el('button','text-btn',t('Xem mọi bộ khung bài')+(bbTalk?' · '+nameOf(B.talks.find(x=>x.id===bbTalk)):'')+' →');b.type='button';b.onclick=()=>bbGo('recipes',{talk:bbTalk,rjob:bbJob});more.append(b);box.append(more);
    $('bambooCount').textContent=list.length+' '+t('gợi ý');
  }else if(tab==='types'){bbSelect($('bambooGroup'),'Tất cả việc',jobs,bbF.job);
    let match=pid=>{let p=B.patterns[pid];return !q||startsWord(q,[pid,p.label,p.vi,...examplesOf(pid).map(s=>[s.id,s.vi,s.en,s.guidance].join(' '))].join(' '));};
    let shown=B.jobs.filter(j=>!bbF.job||j.id===bbF.job).map(j=>[j,j.patterns.filter(match)]).filter(([,p])=>p.length),all=shown.flatMap(([,p])=>p);
    if(!all.includes(bbSel.types))bbSel.types=all.length?all[0]:null;const c=themeOf(bbTheme(null));
    for(let [j,pats] of shown){box.append(el('h3','bb-head',nameOf(j)+' · '+pats.length));
      for(let pid of pats){let p=B.patterns[pid],n=examplesOf(pid).length,card=bbCard(pid===bbSel.types);card.append(slideSvg(p.regions,c,false,'',1),el('span','tag',n?n+' '+t('ví dụ'):t('kiểu slide')),el('h3','',patName(pid)),el('p','',LANG==='en'?p.vi:p.label));card.onclick=()=>{bbSel.types=pid;bbMark(box,card);bbDetail();bbReveal();};box.append(card);}}
    $('bambooCount').textContent=all.length+' '+t('kiểu slide');
  }else if(tab==='recipes'){bbSelect($('bambooTalk'),'Mọi loại bài',talks,bbF.talk);bbSelect($('bambooGroup'),'Mọi việc',jobs,bbF.rjob);
    let list=B.scenarios.filter(s=>s.kind==='recipe'&&(!bbF.talk||s.talk.includes(bbF.talk))&&(!bbF.rjob||s.sequence.some(p=>B.patterns[p].job===bbF.rjob))&&(!q||startsWord(q,[s.id,s.vi,s.en,s.group,s.guidance].join(' '))));
    if(!list.some(s=>s.id===bbSel.recipes))bbSel.recipes=list.length?list[0].id:null;for(let s of list)bbScenarioCard(box,s,'recipes',talkNames(s));
    $('bambooCount').textContent=list.length+' '+t('bộ khung');
  }else if(tab==='posters'){let all=data.posters.scenarios;bbSelect($('bambooGroup'),'Tất cả nhóm',[...new Set(all.map(s=>s.group))].map(g=>[g,groupName(g)]),bbF.pgroup);
    let list=all.filter(s=>(!bbF.pgroup||s.group===bbF.pgroup)&&(!q||startsWord(q,[s.id,s.vi,s.en,s.group,s.guidance].join(' '))));
    if(!list.some(s=>s.id===bbSel.posters))bbSel.posters=list.length?list[0].id:null;for(let s of list)bbScenarioCard(box,s,'posters',groupName(s.group));
    $('bambooCount').textContent=list.length+' poster';
  }else{let list=Object.entries(B.themes).filter(([id,c])=>!q||startsWord(q,[id,c.label,c.guidance].join(' ')));
    if(!list.some(([id])=>id===bbSel.styles))bbSel.styles=list.length?list[0][0]:null;
    for(let [id,c] of list){let card=bbCard(id===bbSel.styles);card.append(slideSvg(B.patterns.result.regions,c,false,'',1),el('span','tag',t(MODES[c.mode]||c.mode)),el('h3','',c.label),swatches(c));card.onclick=()=>{bbSel.styles=id;bbMark(box,card);bbDetail();bbReveal();};box.append(card);}
    $('bambooCount').textContent=list.length+' style';}
  if(!box.querySelector('.bamboo-card'))box.append(el('p','muted',t('Không tìm thấy bố cục phù hợp.')));
  bbDetail();}
function bbActions(d,primary,onPrimary,second,onSecond){let a=el('div','bb-actions'),p=el('button','primary',t(primary)),o=el('button','outline',t(second));p.type=o.type='button';p.onclick=onPrimary;o.onclick=onSecond;a.append(p,o);d.append(a);}
function bbFacts(d,rows){let f=el('p','bb-meta');rows.forEach(([k,v],i)=>{if(i)f.append(document.createTextNode(' · '));f.append(document.createTextNode(t(k)+': '),el('strong','',v));});d.append(f);}
function styleRow(s){let row=el('div','bb-styles'),cur=bbTheme(s);for(let [id,c] of Object.entries(data.bamboo.themes)){let b=el('button','bb-sw'+(id===cur?' active':''));b.type='button';let i=el('i');i.style.background='#'+c.accent;i.style.borderColor='#'+c.bg==='#FFFFFF'?'#'+c.border:'#'+c.bg;b.append(i,document.createTextNode(c.label+(s&&id===s.theme?' · '+t('gợi ý'):'')));b.onclick=()=>{$('bambooTheme').value=s&&id===s.theme?'':id;renderBamboo();};row.append(b);}return row;}
function choosePattern(pid){let p=data.bamboo.patterns[pid];$('scenario').value='';$('theme').value=$('bambooTheme').value||'';showPick();$('skill').value='medical-deck';$('format').value='PPTX';$('prompt').value=t('Tạo bài thuyết trình')+' '+t('dùng kiểu slide Bamboo')+' '+pid+' ('+p.label+'). ';navigate('agent');$('prompt').focus();toast(t('Đã chọn')+' '+patName(pid));}
function bbPattern(d,pid){const B=data.bamboo,p=B.patterns[pid],c=themeOf(bbTheme(null)),ex=examplesOf(pid),rc=recipesWith(pid),j=jobOf(p.job);
  d.append(el('div','eyebrow',pid.toUpperCase()+' · '+nameOf(j)),el('h2','',patName(pid)),el('p','bb-sub',LANG==='en'?p.vi:p.label));
  bbFacts(d,[['Việc',nameOf(j)],['Ví dụ',String(ex.length)],['Có trong bộ khung',String(rc.length)]]);
  bbActions(d,'Dùng trong Agent →',()=>ex.length?chooseScenario(ex[0],false,$('bambooTheme').value||ex[0].theme||''):choosePattern(pid),'Sao chép ID',()=>copyText(ex.length?ex[0].id:pid));
  let f=el('div','bb-one');f.append(slideSvg(p.regions,c,true,patName(pid),1));d.append(f);let ul=el('ul','bb-regions');for(let r of p.regions)ul.append(el('li','',r.label));d.append(ul);
  d.append(el('h4','',t('Xem với style')),styleRow(null));
  if(ex.length){d.append(el('h4','',t('Ví dụ dùng kiểu slide này')+' ('+ex.length+')'));let ol=el('ul','bb-examples');for(let s of ex){let li=el('li'),b=el('button','text-btn',s.id+' · '+nameOf(s));b.type='button';b.onclick=()=>chooseScenario(s,false,$('bambooTheme').value||s.theme||'');li.append(b,el('p','',s.guidance));ol.append(li);}d.append(ol);}
  if(rc.length){d.append(el('h4','',t('Có trong các bộ khung')+' ('+rc.length+')'));let row=el('div','bb-chips');for(let s of rc.slice(0,8)){let b=el('button','bb-chip',s.id+' · '+nameOf(s));b.type='button';b.onclick=()=>{bbSel.recipes=s.id;bbGo('recipes',{talk:'',rjob:''});};row.append(b);}d.append(row);}}
function bbDetail(){let d=$('bambooDetail');d.replaceChildren();
  if(bbTab==='styles'){let id=bbSel.styles,c=data.bamboo.themes[id];if(!c)return;
    d.append(el('div','eyebrow','STYLE · '+id.toUpperCase()),el('h2','',c.label),el('p','bb-sub',t(MODES[c.mode]||c.mode)));
    bbActions(d,'Dùng style này trong Agent →',()=>{$('theme').value=id;showPick();$('skill').value=$('skill').value==='auto'?'medical-deck':$('skill').value;navigate('agent');toast(t('Đã chọn')+' '+c.label);},'Xem kiểu slide với style này',()=>{$('bambooTheme').value=id;bbGo('types');});
    d.append(el('h4','',t('Bảng màu')));let pal=el('div','bb-colors');for(let [k,n] of [['bg','Nền'],['ink','Chữ'],['accent','Nhấn'],['muted','Chữ phụ'],['panel','Khung'],['border','Viền']]){let r=el('div'),i=el('i');i.style.background='#'+c[k];r.append(i,el('span','',t(n)),el('code','','#'+c[k]));pal.append(r);}d.append(pal);
    d.append(el('h4','',t('Cách dùng')),el('p','bb-guide',c.guidance),el('h4','',t('Ví dụ')));
    let seq=el('ol','bb-seq');['cover','result','figure','table'].filter(pid=>data.bamboo.patterns[pid]).forEach((pid,i)=>{let p=data.bamboo.patterns[pid];let li=el('li');li.append(el('small','',patName(pid)),slideSvg(p.regions,c,true,patName(pid),i+1));seq.append(li);});d.append(seq);return;}
  if(bbTab==='types'){if(bbSel.types)bbPattern(d,bbSel.types);return;}
  let poster=bbTab==='posters',s=(poster?data.posters.scenarios:data.bamboo.scenarios).find(x=>x.id===bbSel[bbTab]);if(!s)return;
  let th=bbTheme(s),c=themeOf(th);
  d.append(el('div','eyebrow',s.id+' · '+(poster?groupName(s.group):talkNames(s))),el('h2','',nameOf(s)));if(s.vi!==s.en)d.append(el('p','bb-sub',LANG==='en'?s.vi:s.en));
  if(poster){let p=data.posters.patterns[s.pattern];bbFacts(d,[['Khung',p.label],['Số phần',String(p.slots.length)],['Khổ in','A0 · A1 · A2 · 90×120 cm · 36×48 in'],['Style gợi ý',themeOf(s.theme).label]]);}
  else bbFacts(d,[['Số slide',String(s.slides)],['Biến thể',s.variants.join(' · ')],['Style gợi ý',themeOf(s.theme).label]]);
  bbActions(d,'Dùng trong Agent →',()=>chooseScenario(s,poster,$('bambooTheme').value||s.theme||''),'Sao chép ID',()=>copyText(s.id));
  d.append(el('h4','',t('Nội dung cần có')),el('p','bb-guide',s.guidance),el('h4','',t('Xem với style')),styleRow(s));
  if(poster){let seg=el('div','bb-orient');for(let [o,n] of [['landscape','Ngang'],['portrait','Dọc']]){let b=el('button',o===bbOrient?'active':'',t(n));b.type='button';b.onclick=()=>{bbOrient=o;bbDetail();};seg.append(b);}
    d.append(el('h4','',t('Bố cục poster')),seg);let f=el('div','bb-poster '+bbOrient);f.append(posterSvg(s,c,bbOrient,true));d.append(f);
    let ol=el('ol','bb-slots');for(let r of posterRegions(s,bbOrient))ol.append(el('li','',r.label));d.append(ol);}
  else{d.append(el('h4','',t('Từng slide')+' ('+s.sequence.length+')'));let seq=el('ol','bb-seq');s.sequence.forEach((pid,i)=>{let p=data.bamboo.patterns[pid];if(!p)return;let li=el('li'),sm=el('small','',t('Slide')+' '+(i+1)+' · '+patName(pid)+' · ');let go=el('button','text-btn',nameOf(jobOf(p.job)));go.type='button';go.onclick=()=>{bbSel.types=pid;bbGo('types',{job:''});};sm.append(go);li.append(sm,slideSvg(p.regions,c,true,patName(pid),i+1));let ul=el('ul','bb-regions');for(let r of p.regions)ul.append(el('li','',r.label));li.append(ul);seq.append(li);});d.append(seq);}
}
// Layout picker: a dialog of previews next to the Agent form, so a layout is chosen by sight, not by ID.
function findScenario(id){id=String(id||'').trim().toUpperCase();let s=data?.bamboo.scenarios.find(x=>x.id===id);if(s)return [s,false];s=data?.posters.scenarios.find(x=>x.id===id);return s?[s,true]:[null,false];}
function openPicker(){if(!data)return;let [cur,poster]=findScenario($('scenario').value);if(cur)$('pickType').value=poster?'posters':'slides';else if($('skill').value==='presentation-bamboo')$('pickType').value='posters';$('pickTheme').value=$('theme').value;renderPicker();$('layoutDialog').showModal();$('pickSearch').focus();}
function renderPicker(){const B=data.bamboo;let poster=$('pickType').value==='posters';
  if(poster)bbSelect($('pickGroup'),'Tất cả nhóm',[...new Set(data.posters.scenarios.map(s=>s.group))].map(g=>[g,groupName(g)]));else bbSelect($('pickGroup'),'Mọi loại bài',B.talks.map(x=>[x.id,nameOf(x)]));
  $('pickJob').classList.toggle('hidden',poster);if(!poster)bbSelect($('pickJob'),'Mọi việc',B.jobs.map(j=>[j.id,nameOf(j)]));
  let g=$('pickGroup').value,j=poster?'':$('pickJob').value;
  let n=layoutCards($('pickResults'),poster,s=>poster?(!g||s.group===g):((!g||s.talk.includes(g))&&(!j||s.sequence.some(p=>B.patterns[p].job===j))),$('pickSearch').value.toLowerCase().trim(),$('pickTheme').value,pickLayout,'Chọn bố cục này');$('pickCount').textContent=n+' '+t('bố cục');}
function pickLayout(s,poster){$('scenario').value=s.id;$('theme').value=$('pickTheme').value||s.theme||'';if($('skill').value==='auto')$('skill').value=poster?'presentation-bamboo':'medical-deck';$('format').value='PPTX';$('layoutDialog').close();showPick();toast(t('Đã chọn')+' '+s.id+' · '+(LANG==='en'?s.en:s.vi));}
function showPick(){renderJobLine();}
// The choices the first turn of a session will carry (workflow, Bamboo layout, style, format),
// shown as one line above the prompt box now that the settings panel is gone.
function renderJobLine(){let box=$('jobLine');if(!data)return;box.replaceChildren();let bits=[];
 let sk=$('skill').value;if(sk!=='auto'){let x=data.skills.find(k=>k.id===sk);bits.push(['Workflow',x?x.label:sk]);}
 let [sc]=findScenario($('scenario').value);if(sc)bits.push(['Bố cục',sc.id+' · '+(LANG==='en'?sc.en:sc.vi),openPicker]);
 let th=data.bamboo.themes[$('theme').value];if(th)bits.push(['Phong cách',th.label]);
 if($('format').value!=='Auto')bits.push(['Định dạng',$('format').value]);
 if(project?.session)bits=[];box.classList.toggle('hidden',!bits.length);if(!bits.length)return;
 box.append(el('span','job-label',t('Đã chọn:')));
 for(let [k,v,fn] of bits){let c=el(fn?'button':'span','job-chip');c.append(el('small','',t(k)),document.createTextNode(' '+v));if(fn){c.type='button';c.onclick=fn;}box.append(c);}
 let x=el('button','text-btn',t('Bỏ chọn'));x.type='button';x.onclick=clearJob;box.append(x);}
function clearJob(){$('skill').value='auto';$('format').value='Auto';$('language').value='Auto';$('scenario').value='';$('theme').value='';$('spec').value='';renderJobLine();}
function engineLabel(){let v=project?.session?(project.provider||'claude'):$('provider').value;let m=v==='claude'?claudeModel():v==='codex'?$('codexModel').value.trim():$('localModel').value.trim();$('engineBtn').textContent='AI: '+({codex:'Codex',local:t('LLM trên máy')}[v]||'Claude')+(m&&m!=='default'?' · '+m:'')+(v!=='codex'&&$('permMode').value!=='ask'?' · '+t($('permMode').value==='all'?'không hỏi quyền':'tự sửa file'):'');}
// How Claude Code handles tool requests: ask in the browser, accept file edits in the project, or
// run everything without asking. Remembered in this browser; hooks still run in every mode.
const PERM_NOTES={ask:'Mỗi khi Claude cần chạy lệnh hoặc ghi file, Studio hiện hộp hỏi bạn.',edits:'Claude tự tạo và sửa file trong thư mục dự án. Chạy script, cài gói hoặc dùng mạng vẫn hỏi.',all:'Claude dùng mọi công cụ không hỏi, kể cả chạy lệnh trên máy và truy cập mạng. Chỉ dùng với tài liệu bạn tin tưởng. Bước duyệt dàn ý và các kiểm tra slide vẫn giữ nguyên.'};
// The choice is kept by the Studio server (settings.json next to the projects), so it survives a
// change of browser; a choice saved by 2.13 in this browser is moved there once.
const PERM_LABELS=[['ask','Hỏi mỗi lần (an toàn nhất)'],['edits','Tự cho phép tạo và sửa file trong dự án'],['all','Cho phép tất cả, không hỏi']];
function syncPerm(){let s=status?.settings?.permissions,old=localStorage.getItem('panda-permissions');if(!s&&old&&PERM_NOTES[old]){guard(()=>setPerm(old));s=old;}$('permMode').value=s||'ask';noteText();renderWPerm();}
async function setPerm(v){status.settings=await api('/api/settings',{permissions:v});localStorage.removeItem('panda-permissions');$('permMode').value=v;noteText();renderWPerm();}
function renderWPerm(){let box=$('wPerm');if(!box||!status)return;let cur=status.settings?.permissions;box.replaceChildren();for(let [v,l] of PERM_LABELS){let lab=el('label','perm-opt'+(v==='all'?' risky':''));let i=radio('wperm',v,v===cur);i.onchange=()=>guard(()=>setPerm(v));let d=el('div');d.append(el('strong','',t(l)),el('small','',t(PERM_NOTES[v])));lab.append(i,d);box.append(lab);}$('wPermState').textContent=t(cur?'Đã lưu trong Studio. Đổi lại bất cứ lúc nào ở Cài đặt & kết nối.':'Chưa chọn: Panda hỏi mỗi lần cho tới khi bạn chọn.');}
function permNote(){$('permNote').textContent=t(PERM_NOTES[$('permMode').value]||PERM_NOTES.ask);$('permNote').classList.toggle('warn',$('permMode').value==='all');}
// Update from GitHub: shown on the Plugin row when main has a newer version. Studio restarts itself
// on the same address afterwards; the page waits for the new version and reloads.
let update=null,updating=false;
async function checkUpdate(fresh){try{update=await api('/api/update'+(fresh?'?fresh=1':''));}catch{update=null;}renderUpdate();renderStatus();}
function mb(n){return (n/1048576).toFixed(1)+' MB';}
// Setup page: a large Update button next to Check again, and a line under the title with the progress.
function renderUpdate(){let b=$('updateBtn'),bar=$('updateBar');if(!b)return;let avail=!!(update&&update.available);document.querySelectorAll('.sidebar [data-view=setup]').forEach(x=>{x.classList.toggle('has-update',avail);x.title=avail?t('Có bản mới')+' v'+update.latest:'';});
 b.classList.toggle('hidden',!avail&&!updating);if(!updating){b.disabled=false;b.textContent=avail?t('Cập nhật lên')+' v'+update.latest:t('Cập nhật');}
 if(!updating){bar.classList.toggle('hidden',!avail);if(avail){$('updateTitle').textContent=t('Có bản mới')+' v'+update.latest;$('updateNote').textContent=t('Bạn đang dùng')+' v'+update.current+'. '+t('Cập nhật tải bản mới từ GitHub, chép đè thư mục cài rồi khởi động lại Studio; dự án của bạn được giữ nguyên.');$('updateMeter').classList.add('hidden');}releaseNotes(avail?update:null);}}
// Release notes from GitHub, drawn as plain elements: '- ' items (wrapped lines joined), **bold** and `code`.
function inlineMd(box,text){String(text).split(/(\*\*.+?\*\*|`[^`]+`)/).forEach(part=>{if(!part)return;if(/^\*\*.+\*\*$/.test(part))box.append(el('strong','',part.slice(2,-2)));else if(/^`.+`$/.test(part))box.append(el('code','',part.slice(1,-1)));else box.append(document.createTextNode(part));});}
function releaseNotes(u){let d=$('updateNotes'),body=$('updateNotesBody');if(!d)return;body.replaceChildren();let notes=(u&&u.notes||'').trim();d.classList.toggle('hidden',!notes);let a=$('updatePage');a.classList.toggle('hidden',!(u&&u.page));if(u&&u.page)a.href=u.page;if(!notes)return;
 let blocks=[];for(let line of notes.split(/\r?\n/)){let m=line.match(/^\s*[-*]\s+(.*)$/),last=blocks[blocks.length-1];
  if(m)blocks.push({li:true,text:m[1]});else if(!line.trim())blocks.push(null);else if(last)last.text+=' '+line.trim();else blocks.push({li:false,text:line.trim().replace(/^#+\s*/,'')});}
 let list=null;for(let x of blocks){if(!x){list=null;continue;}if(x.li){if(!list){list=el('ul');body.append(list);}let li=el('li');inlineMd(li,x.text);list.append(li);}else{list=null;let p=el('p');inlineMd(p,x.text);body.append(p);}}}
function updateProgress(title,note,pct){$('updateBar').classList.remove('hidden');$('updateTitle').textContent=title;$('updateNote').textContent=note||'';let m=$('updateMeter');m.classList.remove('hidden');m.classList.toggle('busy',pct==null);$('updateFill').style.width=(pct==null?30:Math.max(3,pct))+'%';}
async function runUpdate(){if(!update||!update.available||updating)return;if(!confirm(t('Cập nhật Medskill Panda lên bản mới và khởi động lại Studio? Dự án của bạn được giữ nguyên.')))return;
 updating=true;let b=$('updateBtn');b.disabled=true;b.textContent=t('Đang cập nhật…');let target=update.latest;
 try{await api('/api/update',{});let j;
  for(;;){await new Promise(z=>setTimeout(z,700));j=await api('/api/update?job=1');
   if(j.phase==='download')updateProgress(t('Đang tải bản mới')+' v'+target,mb(j.done||0)+(j.total?' / '+mb(j.total):''),j.total?Math.round(100*j.done/j.total):null);
   else if(j.phase==='install'||j.phase==='start')updateProgress(t('Đang cài bản mới')+' v'+target,t('Kiểm tra và chép file vào thư mục cài…'),null);
   else break;}
  let r=j.result||{};if(!r.ok)throw Error(t('Không cập nhật được:')+' '+((r.log||'').trim().split('\n').pop()||''));
  if(r.version===update.current){updating=false;update=null;toast(t('Đã là bản mới nhất.'));renderUpdate();return;}
  updateProgress(t('Đã cập nhật lên')+' v'+r.version,t('Đang khởi động lại Studio…'),100);
  for(let i=0;i<60;i++){await new Promise(z=>setTimeout(z,1000));try{let s=await api('/api/status');if(s.version===r.version){location.reload();return;}}catch{}}
  throw Error(t('Studio chưa khởi động lại. Đóng cửa sổ Studio và mở lại.'));
 }catch(e){updating=false;renderUpdate();throw e;}}
// Welcome page: who made Studio, how to use it, and a live connection check with one-click install
// and sign-in. First visit stays here until the user goes on; later visits skip it when an AI is ready.
const PROGRAMS={claude:'Claude Code',codex:'OpenAI Codex'};let installs={},wasReady=null,loginWatch=null;
function aiReady(){return ['claude','codex'].some(k=>checks[k]&&!checks[k].busy&&checks[k].installed&&checks[k].signed_in);}
function checked(){return ['claude','codex'].every(k=>checks[k]&&!checks[k].busy);}
function renderWelcome(){if(!$('wRows'))return;if(status&&status.author){$('authorName').textContent=status.author.name||'Medskill Panda';if(status.author.url)$('authorLink').href=status.author.url;}
 let box=$('wRows');box.replaceChildren();
 for(let k of ['claude','codex']){let r=checks[k],job=installs[k],row=el('div','w-row'),txt=el('div');txt.append(el('strong','',PROGRAMS[k]));let st,cls='',act=null;
  if(job&&job.running){st=t('Đang cài… (1–3 phút)')+(job.log?' · '+job.log.split('\n').pop().slice(0,80):'');}
  else if(!r||r.busy){st=t('Đang kiểm tra...');}
  else if(!r.installed){st=job&&job.ok===false?t('Cài không thành công:')+' '+(job.log||'').split('\n').pop().slice(0,120):t('Chưa cài trên máy này');cls='bad';act=[t('Cài')+' '+PROGRAMS[k],()=>wInstall(k)];}
  else if(!r.signed_in){st=(r.version||'CLI')+' · '+t('chưa đăng nhập');cls='bad';act=[t('Đăng nhập'),()=>wLogin(k)];if(loginWatch&&loginWatch.k===k&&loginWatch.url){st=t('Đăng nhập trong trình duyệt, Studio tự kiểm tra lại.');}}
  else{st='✓ '+(r.version||'CLI')+' · '+t('Đã đăng nhập');cls='ok';}
  txt.append(el('small',cls,st));if(loginWatch&&loginWatch.k===k&&loginWatch.url&&!(r&&r.signed_in)){let a=el('a','',t('Mở trang đăng nhập ↗'));a.href=loginWatch.url;a.target='_blank';a.rel='noopener';txt.append(a);}
  row.append(el('span','w-mark '+cls,cls==='ok'?'✓':cls==='bad'?'!':'…'),txt);
  if(act){let b=el('button','primary small',act[0]);b.type='button';b.onclick=()=>guard(act[1]);row.append(b);}box.append(row);}
 let pdf=status&&status.pdf;if(pdf){let row=el('div','w-row'),txt=el('div');txt.append(el('strong','',t('PyMuPDF (cắt hình từ PDF)')),el('small',pdf.pymupdf?'ok':'',pdf.pymupdf?pdf.pymupdf:t('Chưa cài · cần để đưa hình và bảng của bài báo vào slide')));row.append(el('span','w-mark '+(pdf.pymupdf?'ok':''),pdf.pymupdf?'✓':'○'),txt);if(!pdf.pymupdf){let b=el('button','outline small',t('Cài ngay'));b.type='button';b.onclick=()=>guard(()=>installPdf(b));row.append(b);}box.append(row);}
 let ready=aiReady();$('wState').textContent=!checked()?t('Đang kiểm tra Claude Code và Codex trên máy này...'):ready?t('Đã kết nối. Bạn có thể bắt đầu.'):t('Chưa có AI nào sẵn sàng. Cài và đăng nhập một trong hai bằng nút bên dưới; chỉ cần một.');
 $('wEnter').disabled=!ready;$('wSkip').classList.toggle('hidden',ready);
 if(checked()){if(wasReady===false&&ready&&view==='welcome'){toast(t('Kết nối thành công. Đang vào Studio…'));setTimeout(enterStudio,1500);}wasReady=ready;}}
function enterStudio(){localStorage.setItem('panda-welcomed','1');if(loginWatch){clearInterval(loginWatch.timer);loginWatch=null;}navigate('home');}
async function wInstall(k){installs[k]={running:true,log:''};renderWelcome();renderChecks();await api('/api/install-cli',{target:k});
 while(true){await new Promise(z=>setTimeout(z,2000));let r=await api('/api/install-cli?target='+k);installs[k]=r;renderWelcome();renderChecks();if(!r.running)break;}
 await runCheck(k);if(checks[k]&&checks[k].installed&&!checks[k].signed_in)await wLogin(k);}
async function wLogin(k){let r=await api('/api/login',{target:k});if(loginWatch)clearInterval(loginWatch.timer);loginWatch={k,url:r.url||null,until:Date.now()+600000};
 if(r.url)window.open(r.url,'_blank','noopener');
 loginWatch.timer=setInterval(async()=>{if(Date.now()>loginWatch.until){clearInterval(loginWatch.timer);loginWatch=null;renderWelcome();return;}await runCheck(k);if(checks[k]&&checks[k].signed_in){clearInterval(loginWatch.timer);loginWatch=null;renderWelcome();}},4000);renderWelcome();}
async function installPdf(b){b.disabled=true;b.textContent=t('Đang cài… (1–2 phút)');try{let r=await api('/api/install-pdf',{});if(r.ok)toast(t('Đã cài PyMuPDF')+' '+r.version);else toast(t('Không cài được PyMuPDF:')+' '+((r.log||'').trim().split('\n').pop()||t('Hãy dùng Sao chép lệnh và chạy trong Terminal.')));}finally{await loadStatus();}}
async function loadStatus(){status=await api('/api/status');renderStatus();renderWelcome();syncPerm();}
// Helper programs the skills use (studio/install_tools.py): what this computer has, and a one-click
// install where Studio can run the official installer itself; otherwise the command and a download page.
const TOOL_INFO={python:['Thư viện Python cho skill','đọc và ghi PowerPoint, Word, Excel, PDF; vẽ biểu đồ'],node:['Node.js','khung Bamboo và bản nháp PowerPoint'],pptxgenjs:['pptxgenjs','thư viện Node dựng file PowerPoint'],libreoffice:['LibreOffice','chuyển PPTX và DOCX sang PDF và ảnh để kiểm tra slide'],pandoc:['Pandoc','chuyển bản thảo giữa Markdown và Word'],latex:['LaTeX','slide Beamer và poster LaTeX (PDF)'],tesseract:['Tesseract OCR','đọc chữ trên ảnh lâm sàng để che thông tin người bệnh'],git:['Git','Claude Code trên Windows chạy lệnh qua Git Bash']};
let tools=null,toolWatch=null;
async function loadTools(){let before=tools;tools=await api('/api/tools');
 for(let x of tools.tools){let old=before&&before.tools.find(o=>o.id===x.id);if(old&&old.running&&!x.running){let n=t((TOOL_INFO[x.id]||[x.id])[0]);toast(x.installed?t('Đã cài')+' '+n+'.':t('Chưa cài được')+' '+n+'. '+t('Dùng Sao chép lệnh hoặc trang tải.'));}}
 renderTools();let busy=tools.tools.some(x=>x.running);
 if(busy&&!toolWatch)toolWatch=setInterval(()=>loadTools().catch(()=>{}),2500);if(!busy&&toolWatch){clearInterval(toolWatch);toolWatch=null;}}
function renderTools(){let box=$('tools');if(!box||!tools)return;box.replaceChildren();
 for(let x of tools.tools){let [name,why]=TOOL_INFO[x.id]||[x.id,''],act=null,text,state;
  if(x.installed){state='ok';text=t(why)+' · '+x.where;}
  else if(x.running){state='';text=t('Đang cài… có thể mất vài phút.')+' '+((x.log||'').split('\n').pop()||'').slice(0,140);}
  else{state='bad';text=(x.ok===false?t('Cài không thành công:')+' '+((x.log||'').split('\n').pop()||'').slice(0,140):t('Chưa cài'))+' · '+t(why);
   if(x.missing&&x.missing.length)text+=' · '+t('còn thiếu:')+' '+x.missing.join(', ');
   if(x.needs)text+=' · '+t('cài Node.js trước');
   act=el('div','row-actions');
   if(x.command){let cp=el('button','outline small',t('Sao chép lệnh'));cp.type='button';cp.title=x.command;cp.onclick=()=>copyText(x.command);act.append(cp);}
   if(x.url&&!x.auto){let a=el('a','outline small',t('Trang tải ↗'));a.href=x.url;a.target='_blank';a.rel='noopener';act.append(a);}
   if(x.auto){let b=el('button','primary small',t('Cài'));b.type='button';b.onclick=()=>guard(()=>installTool(x.id));act.append(b);}}
  diagRow(box,state,t(name),text,act);}}
async function installTool(id){await api('/api/install-tool',{target:id});await loadTools();}
const CHECK={claude:'stClaude',codex:'stCodex',local:'stLocal'};let checks={};
function checkText(k,r){if(!r)return t('Chưa kiểm tra');if(r.busy)return t('Đang kiểm tra...');if(k==='local')return r.reachable?r.label+': '+r.models.length+' '+t('model sẵn sàng'):t('Không kết nối được server. Hãy mở phần mềm và bật server.');if(!r.installed)return t('Chưa cài CLI');return (r.version||'CLI')+' · '+(r.signed_in?t('Đã đăng nhập')+(r.method?' ('+r.method+')':''):t('Chưa đăng nhập'));}
function renderChecks(){for(let [k,id] of Object.entries(CHECK)){let r=checks[k];$(id).textContent=checkText(k,r);$(id).className=r&&!r.busy?((k==='local'?r.reachable:r.installed&&r.signed_in)?'ok':'bad'):'';let lb=document.querySelector('[data-login="'+k+'"]');if(lb)lb.classList.toggle('hidden',!!(r&&!r.busy&&(r.installed&&r.signed_in||!r.installed)));let ib=document.querySelector('[data-install="'+k+'"]');if(ib){let job=installs[k];ib.classList.toggle('hidden',!(r&&!r.busy&&!r.installed)&&!(job&&job.running));ib.disabled=!!(job&&job.running);ib.textContent=job&&job.running?t('Đang cài…'):t('Cài')+' '+PROGRAMS[k];}let fp=document.querySelector('[data-fixpath="'+k+'"]');if(fp){let need=!!(r&&!r.busy&&r.installed&&r.windows&&!r.on_path);fp.classList.toggle('hidden',!need);if(need)$(id).textContent+=' · '+t('Terminal chưa tìm thấy lệnh này (chưa có trong PATH).');}}}
async function fixPath(k){try{let r=await api('/api/fix-path',{target:k});toast(t('Đã thêm vào PATH:')+' '+r.added+'. '+t('Mở cửa sổ Terminal mới để dùng.'));await runCheck(k);}catch(e){toast(e.message);}}
async function runCheck(k){checks[k]={busy:true};renderChecks();try{let body={target:k};if(k==='local'){let sv=$('setupLocalServer').value;body.server=sv;body.url=localStorage.getItem('panda-local-url-'+sv)||LOCAL_URLS[sv];}checks[k]=await api('/api/check',body);}catch(e){checks[k]=null;toast(e.message);}renderChecks();renderWelcome();}
function checkAll(){loadStatus().catch(e=>toast(e.message));['claude','codex','local'].forEach(k=>runCheck(k));}
async function login(k){let b=document.querySelector('[data-login="'+k+'"]');b.disabled=true;$(CHECK[k]).textContent=t('Đang mở trang đăng nhập...');try{let r=await api('/api/login',{target:k});if(r.url){let a=el('a','',t('Mở trang đăng nhập ↗'));a.href=r.url;a.target='_blank';a.rel='noopener';$(CHECK[k]).replaceChildren(document.createTextNode(t('Đăng nhập trong trình duyệt rồi bấm Kiểm tra.')+' '),a);}else $(CHECK[k]).textContent=t('Đăng nhập trong trình duyệt rồi bấm Kiểm tra.');}catch(e){toast(e.message);renderChecks();}finally{b.disabled=false;}}
function claudeModel(){let v=$('model').value;return v==='custom'?$('claudeModelId').value.trim():v;}
let codexLoaded=false;async function loadCodexModels(){if(codexLoaded)return;codexLoaded=true;let r=await api('/api/codex-models'),list=$('codexModels');list.replaceChildren();for(let m of r.models){let o=el('option');o.value=m;list.append(o);}$('codexModel').dataset.def=r.default||'';codexNote();}
function codexNote(){let d=$('codexModel').dataset.def;$('codexModelNote').textContent=d?t('Để trống để dùng model trong cấu hình Codex:')+' '+d:t('Để trống để dùng model trong cấu hình Codex.');}
function diagRow(box,state,title,text,action){let row=el('div','w-row'),txt=el('div');txt.append(el('strong','',title),el('small',state==='ok'?'ok':state==='bad'?'bad':'',text));row.append(el('span','w-mark '+state,state==='ok'?'✓':state==='bad'?'!':'○'),txt);if(action)row.append(action);box.append(row);return row;}
function renderStatus(){if(!status)return;let c=$('connection');c.replaceChildren(el('i'),document.createTextNode(status.cli||status.codex?[status.cli?'Claude':null,status.codex?'Codex':null].filter(Boolean).join(' + ')+' CLI':t('Chưa kết nối AI')));c.classList.toggle('ok',status.cli||status.codex);$('version').textContent='v'+status.version;
 let diag=$('diagnostics');diag.replaceChildren();
 let avail=update&&update.available;diagRow(diag,avail?'bad':update?'ok':'',t('Phiên bản Studio'),'v'+status.version+' · '+(avail?t('có bản {v}').replace('{v}','v'+update.latest)+' — '+t('bấm Cập nhật ở trên'):update&&update.latest?t('mới nhất'):t('chưa kiểm tra được bản mới')));
 diagRow(diag,'ok','Python',status.python+' · '+t('dùng để chạy Studio và các công cụ kiểm tra'));
 // PyMuPDF crops the figures and tables of source PDFs onto slides; "Cài ngay" runs pip for this Python (user site).
 let pdf=status.pdf||{},act=null;if(!pdf.pymupdf){act=el('div','row-actions');let b=el('button','primary small',t('Cài ngay'));b.title=pdf.install||'';b.onclick=()=>guard(()=>installPdf(b));let cp=el('button','outline small',t('Sao chép lệnh'));cp.title=pdf.install||'';cp.onclick=()=>copyText(pdf.install||'python -m pip install pymupdf');act.append(cp,b);}
 diagRow(diag,pdf.pymupdf?'ok':'bad',t('PyMuPDF (cắt hình từ PDF)'),pdf.pymupdf?t('Đã cài')+' '+pdf.pymupdf:t('Chưa cài')+' · '+(pdf.pypdf?t('chỉ liệt kê được chú thích'):t('cần để đưa hình và bảng của bài báo vào slide')),act);
 let cpw=el('button','outline small',t('Sao chép'));cpw.onclick=()=>copyText(status.workspace);diagRow(diag,'ok',t('Thư mục dự án'),status.workspace,cpw);}
async function loadProjects(){projects=await api('/api/projects');let b=$('projects');b.replaceChildren();$('projectCount').textContent=projects.length||'';for(let p of projects.slice(0,8)){let a=el('button',project&&p.id===project.id?'active':'',p.name);a.title=p.name;a.onclick=()=>guard(()=>openProject(p.id));b.append(a);}if(projects.length>8){let m=el('button','more',t('Xem tất cả')+' ('+projects.length+')');m.dataset.view='manage';b.append(m);}if(!projects.length)b.append(el('div','no-project',t('Chưa có dự án.')));}
function renderChat(){let box=$('chat');box.replaceChildren();if(!project||!project.messages.length){let e=el('div','empty-chat');e.append(el('h3','',t('Chào bạn, tôi là Panda.')),el('p','',t('Thêm tài liệu nguồn ở bên phải và mô tả việc cần làm. Với slide và poster, Panda hỏi ngôn ngữ, định dạng và phong cách một lần trước khi chạy.')));box.append(e);}else project.messages.forEach((m,i)=>addMessage(m.role,m.text,i===project.messages.length-1));}
// Assistant replies are Markdown. Render a safe subset (headings, tables, lists, bold, code) by building
// DOM nodes from text; nothing from the reply is ever parsed as HTML.
function mdInline(s){const f=document.createDocumentFragment(),re=/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]\n]+\]\((?:<[^>\n]+>|[^)\s]+)\))/g;let i=0,m;while((m=re.exec(s))){if(m.index>i)f.append(s.slice(i,m.index));const t=m[0];if(t[0]==='['){const lm=/^\[([^\]]+)\]\((.+)\)$/.exec(t),href=lm[2].replace(/^<|>$/g,'');if(/^https?:\/\//i.test(href)){const a=el('a','',lm[1]);a.href=href;a.target='_blank';a.rel='noopener';f.append(a);}else{const p=projectPath(href);if(p){const b=el('button','link-btn',lm[1]);b.type='button';b.title=p;b.onclick=()=>guard(()=>previewFile(p));f.append(b);}else f.append(lm[1]);}}else f.append(t[0]==='`'?el('code','',t.slice(1,-1)):el('strong','',t.slice(2,-2)));i=m.index+t.length;}if(i<s.length)f.append(s.slice(i));return f;}
function markdown(text){const root=el('div','md'),L=String(text).split('\n'),row=/^\s*\|.*\|\s*$/,item=/^\s*([-*]|\d+\.)\s+/,head=/^(#{1,4})\s+(.*)/,rule=/^\s*(---+|\*\*\*+)\s*$/;
 for(let i=0;i<L.length;){const l=L[i];
  if(row.test(l)&&i+1<L.length&&/^\s*\|[\s:|-]+\|\s*$/.test(L[i+1])){const t=el('table');let k=0;while(i<L.length&&row.test(L[i])){if(k!==1){const tr=el('tr');for(const c of L[i].trim().slice(1,-1).split('|')){const td=el(k?'td':'th');td.append(mdInline(c.trim()));tr.append(td);}t.append(tr);}k++;i++;}const w=el('div','md-table');w.append(t);root.append(w);continue;}
  const h=l.match(head);if(h){const e=el('h'+(h[1].length+2));e.append(mdInline(h[2]));root.append(e);i++;continue;}
  if(item.test(l)){const list=el(/^\s*\d+\./.test(l)?'ol':'ul');while(i<L.length&&item.test(L[i])){const li=el('li');li.append(mdInline(L[i].replace(item,'')));list.append(li);i++;}root.append(list);continue;}
  if(rule.test(l)){root.append(el('hr'));i++;continue;}
  if(!l.trim()){i++;continue;}
  const p=el('p');let first=true;while(i<L.length&&L[i].trim()&&!head.test(L[i])&&!row.test(L[i])&&!item.test(L[i])&&!rule.test(L[i])){if(!first)p.append(el('br'));p.append(mdInline(L[i]));first=false;i++;}root.append(p);}
 return root;}
function addMessage(role,text,last){let box=$('chat');box.querySelector('.empty-chat')?.remove();box.querySelectorAll('.next-steps').forEach(x=>x.remove());let d=el('div','message '+(role==='user'?'user':role==='assistant'?'assistant':'status'));let qs=role==='assistant'?parseQuestions(text):null;if(qs&&qs.loose&&!last)qs=null;d.append(el('span','who',role==='user'?t('Bạn'):role==='assistant'?'Panda Agent':t('Trạng thái')),role==='assistant'?markdown(stripQuestions(text)):el('div','',text));if(qs){let b=el('button','outline small ask-open',t('Trả lời các câu hỏi')+' ('+qs.questions.length+')');b.onclick=()=>openAsk(qs);d.append(b);}else if(role==='assistant'&&last&&!runId)d.append(nextSteps());box.append(d);box.scrollTop=box.scrollHeight;return d;}
async function downloadFile(f){try{let r=await fetch('/api/file?pid='+encodeURIComponent(project.id)+'&path='+encodeURIComponent(f.path),{headers:{'X-Panda-Token':token}});if(!r.ok){let j=await r.json();throw Error(j.error||'Download failed');}let u=URL.createObjectURL(await r.blob()),a=el('a');a.href=u;a.download=f.path.split('/').pop();a.click();setTimeout(()=>URL.revokeObjectURL(u),10000);}catch(e){toast(e.message);}}
function listFiles(box,items,empty,short){box.replaceChildren();for(let f of items){let row=el('div','file-row'),d=el('div'),dir=f.path.includes('/')?f.path.slice(0,f.path.lastIndexOf('/')):'';let name=el('strong','',short?f.path.split('/').pop():f.path);name.title=f.path;d.append(name,el('small','',((f.size||0)/1024).toFixed(1)+' KB · '+(short?(dir||t('thư mục dự án')):t(f.source?'Tệp nguồn':'Tệp dự án'))));let b=el('button','',t('Tải ↓'));b.onclick=()=>downloadFile(f);row.append(d,b);box.append(row);}if(!items.length)box.append(el('p','muted',empty||t('Chưa có tệp.')));}
function renderFiles(){let f=project?.files||[];let src=f.filter(x=>x.source),out=project?.deliverables||[];listFiles($('sources'),src);listFiles($('outputs'),out,t('Chưa có file kết quả.'),true);listFiles($('allFiles'),f);$('sourceCount').textContent=src.length;$('fileProject').textContent=project?t('Dự án:')+' '+project.name:t('Chưa chọn dự án');}
async function loadProject(id,change){if(change&&runId&&project?.id!==id)throw Error(t('Hãy đợi hoặc dừng lượt chạy hiện tại trước khi đổi dự án.'));project=await api('/api/project/'+id);$('chatProject').textContent=project.name;sessionLine();renderJobLine();if(project.provider||project.session)$('provider').value=project.provider||'claude';if(project.local){$('localServer').value=project.local.server;$('localUrl').value=project.local.url;$('localModel').value=project.local.model;}providerNote();renderFiles();if(change||!runId)renderChat();await loadProjects();if(project.active&&!runId)startPolling(project.active);}
let renaming=null;
function showProjectDialog(p){renaming=p||null;$('projectDialogTitle').textContent=t(p?'Đổi tên dự án':'Tạo dự án mới');$('createProject').textContent=t(p?'Lưu tên':'Tạo dự án');$('projectName').value=p?p.name:'';$('projectDialog').showModal();$('projectName').focus();$('projectName').select();}
async function createProject(){let n=$('projectName').value.trim();if(!n){toast(t('Nhập tên dự án.'));return;}
 if(renaming){let r=await api('/api/project/rename',{pid:renaming.id,name:n});$('projectDialog').close();if(project&&project.id===r.id){project.name=r.name;$('chatProject').textContent=r.name;renderFiles();}await loadProjects();if(view==='manage')await renderManage();toast(t('Đã đổi tên dự án.'));return;}
 let p=await api('/api/projects',{name:n});$('projectDialog').close();await loadProject(p.id,true);navigate('agent');}
// Project management: list with search and sort, rename, open folder, trash with restore and permanent delete.
let pmList=[],trashList=[];
async function openProject(id){await loadProject(id,true);navigate('agent');}
function fmtBytes(b){b=b||0;if(b<1024)return b+' B';if(b<1048576)return (b/1024).toFixed(0)+' KB';if(b<1073741824)return (b/1048576).toFixed(1)+' MB';return (b/1073741824).toFixed(2)+' GB';}
function fmtDate(sec,withTime){if(!sec)return '–';let d=new Date(sec*1000),loc=LANG==='vi'?'vi-VN':'en-GB',o={day:'2-digit',month:'2-digit',year:'numeric'};if(withTime){let today=new Date();today.setHours(0,0,0,0);let diff=Math.round((today-new Date(d).setHours(0,0,0,0))/864e5),hm=d.toLocaleTimeString(loc,{hour:'2-digit',minute:'2-digit'});if(diff===0)return t('Hôm nay')+' '+hm;if(diff===1)return t('Hôm qua')+' '+hm;}return d.toLocaleDateString(loc,o);}
function askConfirm(title,text,yes){return new Promise(res=>{let dlg=$('confirmDialog');$('confirmTitle').textContent=title;$('confirmText').textContent=text;$('confirmYes').textContent=yes;let done=v=>{dlg.onclose=null;if(dlg.open)dlg.close();res(v);};$('confirmYes').onclick=()=>done(true);$('confirmNo').onclick=()=>done(false);dlg.onclose=()=>done(false);dlg.showModal();$('confirmNo').focus();});}
async function renderManage(){[pmList,trashList]=await Promise.all([api('/api/projects?full=1'),api('/api/trash')]);drawManage();}
function actBtn(label,fn,cls){let b=el('button','text-btn'+(cls?' '+cls:''),t(label));b.type='button';b.onclick=e=>{e.stopPropagation();guard(fn);};return b;}
function drawManage(){$('pmWhere').textContent=status?.workspace||'';let q=$('pmSearch').value.trim().toLowerCase(),key=$('pmSort').value;
 let rows=pmList.filter(p=>!q||p.name.toLowerCase().includes(q));
 rows.sort((a,b)=>key==='name'?a.name.localeCompare(b.name,LANG):(b[key]||0)-(a[key]||0));
 let body=$('pmRows');body.replaceChildren();
 for(let p of rows){let tr=el('tr',project&&project.id===p.id?'current':''),name=el('td','pm-name'),open=el('button','pm-open',p.name);open.type='button';open.title=t('Mở dự án');open.onclick=()=>guard(()=>openProject(p.id));name.append(open);
  if(project&&project.id===p.id)name.append(el('span','pm-flag',t('đang mở')));if(p.active)name.append(el('span','pm-flag run',t('đang chạy')));
  let acts=el('td','pm-acts');acts.append(actBtn('Đổi tên',()=>showProjectDialog(p)),actBtn('Mở thư mục',()=>revealProject(p)));let del=actBtn('Xóa',()=>trashProject(p),'danger-text');if(p.active){del.disabled=true;del.title=t('Dừng lượt chạy trước khi xóa.');}acts.append(del);
  tr.append(name,el('td','',fmtDate(p.updated,true)),el('td','',fmtDate(p.created)),el('td','num',String(p.files??'')),el('td','num',fmtBytes(p.size)),acts);body.append(tr);}
 if(!rows.length){let tr=el('tr','empty'),td=el('td','',t(pmList.length?'Không có dự án nào khớp.':'Chưa có dự án. Bấm “Dự án mới” để bắt đầu.'));td.colSpan=6;tr.append(td);body.append(tr);}
 let tb=$('trashRows');tb.replaceChildren();$('trashCount').textContent=trashList.length?'('+trashList.length+')':'';$('emptyTrash').disabled=!trashList.length;
 for(let p of trashList){let tr=el('tr'),acts=el('td','pm-acts');acts.append(actBtn('Khôi phục',()=>restoreProject(p)),actBtn('Xóa vĩnh viễn',()=>purgeProject(p),'danger-text'));tr.append(el('td','pm-name',p.name),el('td','',fmtDate(p.deleted,true)),el('td','num',String(p.files??'')),el('td','num',fmtBytes(p.size)),acts);tb.append(tr);}
 if(!trashList.length){let tr=el('tr','empty'),td=el('td','',t('Thùng rác trống.'));td.colSpan=5;tr.append(td);tb.append(tr);}}
function forgetCurrent(){project=null;$('chatProject').textContent=t('Chưa chọn dự án');sessionLine();renderChat();renderFiles();}
async function trashProject(p){if(runId&&project?.id===p.id)throw Error(t('Dừng lượt chạy trước khi xóa.'));
 let ok=await askConfirm(t('Xóa dự án?'),'“'+p.name+'”: '+(p.files??0)+' '+t('tệp')+', '+fmtBytes(p.size)+'. '+t('Dự án được chuyển vào thùng rác; bạn có thể khôi phục lại.'),t('Chuyển vào thùng rác'));if(!ok)return;
 await api('/api/project/delete',{pid:p.id});if(project?.id===p.id)forgetCurrent();await loadProjects();await renderManage();toast(t('Đã chuyển vào thùng rác:')+' '+p.name);}
async function restoreProject(p){await api('/api/trash/restore',{pid:p.id});await loadProjects();await renderManage();toast(t('Đã khôi phục:')+' '+p.name);}
async function purgeProject(p){let ok=await askConfirm(t('Xóa vĩnh viễn?'),'“'+p.name+'”: '+(p.files??0)+' '+t('tệp')+', '+fmtBytes(p.size)+'. '+t('Thư mục dự án bị xóa khỏi máy và không thể khôi phục.'),t('Xóa vĩnh viễn'));if(!ok)return;await api('/api/trash/purge',{pid:p.id});await renderManage();toast(t('Đã xóa vĩnh viễn:')+' '+p.name);}
async function emptyTrash(){if(!trashList.length)return;let n=trashList.length,ok=await askConfirm(t('Dọn thùng rác?'),n+' '+t('dự án trong thùng rác bị xóa khỏi máy và không thể khôi phục.'),t('Xóa vĩnh viễn'));if(!ok)return;await api('/api/trash/purge',{all:true});await renderManage();toast(t('Đã dọn thùng rác.'));}
async function revealProject(p){let r=await api('/api/project/reveal',{pid:p.id});if(!r.opened){await copyText(r.path);toast(t('Không mở được trình quản lý tệp. Đã sao chép đường dẫn:')+' '+r.path);}}

// Before the first turn of a slide or poster job, ask language, format, style and colour in one
// dialog, so the agent does not build a whole deck in a look the user did not want.
const briefs={};let briefMode='start';
const DECK_SKILLS=new Set(['medical-deck','presentation-bamboo','pptx-deck-building','html-deck-building','beamer-deck-building','pptx-posters','latex-posters','deck-planning','deck-grilling','template-matching','paper-to-deck']);
const DECK_WORDS=/slide|deck|presentation|journal club|poster|pptx|powerpoint|beamer|thuyết trình|trình chiếu|bài nói|bài giảng/i;
const COLORS=[['#1F6F5C','Xanh tre'],['#167C80','Xanh ngọc'],['#3153A6','Xanh dương'],['#8E3B46','Đỏ rượu'],['#B5651D','Cam đất'],['#4B4F58','Xám than']];
// After a finished turn, offer the next job as buttons. A button only fills the prompt box, so the
// user can read and edit it first; a change of language, format or style is written into the text,
// because the server applies Studio's settings on the first turn of a session only.
const WRITE_WORDS=/manuscript|bản thảo|bài báo|paper|abstract|luận văn|thesis|imrad|đề cương|protocol|reviewer|case report|ca lâm sàng/i;
const NEXT={deck:[['Đổi ngôn ngữ, định dạng hoặc phong cách',''],['Kiểm tra số liệu và trích dẫn','Kiểm tra lại mọi số liệu và trích dẫn trên slide với nguồn, sửa chỗ sai và liệt kê các thay đổi.'],['Rút gọn chữ, thêm ghi chú người nói','Rút gọn chữ trên các slide dày, chuyển phần giải thích xuống ghi chú người nói, giữ nguyên số liệu.'],['Làm poster từ nội dung này','Làm scientific poster từ nội dung bài này, dùng lại hình và số liệu đã kiểm chứng.']],
 write:[['Kiểm tra trước khi nộp','Kiểm tra bản thảo trước khi nộp: yêu cầu của tạp chí, trích dẫn, số liệu khớp với bảng và checklist báo cáo. Liệt kê việc còn thiếu.'],['Viết abstract','Viết abstract có cấu trúc từ bản thảo này, đúng giới hạn số từ của tạp chí hoặc hội nghị.'],['Làm slide từ bài viết này','Làm bộ slide thuyết trình từ bản thảo này.']],
 any:[['Làm bước tiếp theo','Làm bước tiếp theo trong kế hoạch.'],['Tóm tắt kết quả và việc còn lại','Tóm tắt ngắn những gì đã làm, file kết quả nằm ở đâu và việc còn lại.'],['Kiểm tra lại số liệu và nguồn','Kiểm tra lại số liệu và nguồn trong kết quả vừa làm, sửa chỗ sai.']]};
function jobKind(){let first=(project?.messages||[]).find(m=>m.role==='user'),text=first?first.text:'',sk=$('skill').value;if(DECK_SKILLS.has(sk)||briefs[project?.id]?.asked||DECK_WORDS.test(text))return 'deck';if(WRITE_WORDS.test(text)||/writing|manuscript|abstract|thesis|reviewer|submission|protocol|case-report/.test(sk))return 'write';return 'any';}
function nextSteps(){let box=el('div','next-steps');box.append(el('span','next-label',t('Việc tiếp theo')));for(let [label,text] of NEXT[jobKind()]){let b=el('button','next-btn',t(label));b.type='button';b.onclick=()=>{if(!text){if(project)openBrief('change');return;}$('prompt').value=t(text);$('prompt').focus();};box.append(b);}return box;}
function needsBrief(p){return project&&!project.session&&!(project.messages||[]).length&&!briefs[project.id]&&(DECK_SKILLS.has(p.skill)||(p.skill==='auto'&&DECK_WORDS.test(p.prompt)));}
function radio(name,value,checked){let i=el('input');i.type='radio';i.name=name;i.value=value;i.checked=checked;return i;}
function radios(box,name,items,cur){box.replaceChildren(...items.map(([v,l])=>{let lab=el('label','opt');lab.append(radio(name,v,v===cur),el('span','',t(l)));return lab;}));if(!box.querySelector('input:checked'))box.querySelector('input').checked=true;}
function picked(name){let i=document.querySelector('input[name="'+name+'"]:checked');return i?i.value:'';}
function styleAccent(){let th=data.bamboo.themes[picked('bs')];$('briefFollow').style.background=th?'#'+th.accent:'#1F6F5C';}
function openBrief(mode){
  briefMode=mode||'start';$('briefOk').textContent=t(briefMode==='change'?'Đưa vào khung chat':'Bắt đầu');$('briefSkip').textContent=t(briefMode==='change'?'Hủy':'Để Panda hỏi sau');
  radios($('briefLang'),'bl',[['Vietnamese','Tiếng Việt'],['English','English'],['Bilingual','Song ngữ']],$('language').value);
  radios($('briefFormat'),'bf',[['PPTX','PowerPoint (sửa được)'],['HTML','HTML (hiệu ứng, bút trình chiếu)'],['PDF','PDF (Beamer)'],['Auto','Để Panda đề xuất']],$('format').value==='Auto'?'PPTX':$('format').value);
  let box=$('briefStyles');box.replaceChildren();
  let add=(v,label,cols)=>{let lab=el('label','style-opt');let strip=el('span','strip');for(let c of cols){let i=el('i');i.style.background=c;strip.append(i);}lab.append(radio('bs',v,v===$('theme').value),strip,el('span','',label));box.append(lab);};
  add('','Để Panda chọn',['#f1f5f2','#c9d8cf','#8aa597']);
  for(let [id,th] of Object.entries(data.bamboo.themes))add(id,th.label,['#'+th.bg,'#'+th.accent,'#'+th.ink]);
  add('__own',t('Mẫu của tôi (đã tải lên)'),['#ffffff','#d9dee3','#8a939c']);
  if(!box.querySelector('input:checked'))box.querySelector('input').checked=true;
  box.onchange=styleAccent;
  let cb=$('briefColors');cb.replaceChildren();
  let sw=(v,label,color)=>{let lab=el('label','swatch');lab.title=t(label);let i=el('i');if(color)i.style.background=color;lab.append(radio('bc',v,v===''),i,el('span','',t(label)));cb.append(lab);return i;};
  sw('','Theo phong cách').id='briefFollow';
  for(let [c,n] of COLORS)sw(c,n,c);
  let custom=el('input');custom.type='color';custom.id='briefCustom';custom.value='#2C8D6A';
  let lab=el('label','swatch');lab.append(radio('bc','custom',false),custom,el('span','',t('Màu khác')));cb.append(lab);
  custom.oninput=()=>{lab.querySelector('input').checked=true;};
  styleAccent();$('briefDialog').showModal();
}
function closeBrief(choice){if(briefMode==='change'){$('briefDialog').close();return;}briefs[project.id]=choice;$('briefDialog').close();guard(send);}
function confirmBrief(){
  $('language').value=picked('bl');$('format').value=picked('bf');
  let st=picked('bs');$('theme').value=st==='__own'?'':st;
  let c=picked('bc');renderJobLine();
  if(briefMode==='change'){let lab=n=>{let i=document.querySelector('input[name="'+n+'"]:checked');return i?i.closest('label').textContent.trim():'';};
    $('prompt').value=t('Làm lại sản phẩm theo lựa chọn mới, giữ nguyên nội dung và số liệu đã kiểm chứng.')+'\n- '+t('Ngôn ngữ')+': '+lab('bl')+'\n- '+t('Định dạng')+': '+lab('bf')+'\n- '+t('Phong cách')+': '+lab('bs')+'\n- '+t('Màu chủ đạo')+': '+(c==='custom'?$('briefCustom').value.toUpperCase():lab('bc')+(c?' '+c:''));
    $('briefDialog').close();$('prompt').focus();return;}
  closeBrief({asked:true,own_template:st==='__own',accent:c==='custom'?$('briefCustom').value:c});
}

// Panda's questions as a form: a fenced panda-questions block (see studio/asking.py), or failing
// that, numbered "Q1 ..." questions with a "Recommended:" / "Đề xuất:" line.
const QBLOCK=/```panda-questions[^\n]*\n([\s\S]*?)```/;
function stripQuestions(text){return String(text).replace(QBLOCK,'').replace(/\n{3,}/g,'\n\n').trim();}
function cleanQ(s){return String(s||'').replace(/\*\*/g,'').replace(/`/g,'').trim();}
function option(o){if(o&&typeof o==='object')return {label:cleanQ(o.label||o.value).slice(0,160),detail:cleanQ(o.detail||o.description).slice(0,300)};return {label:cleanQ(o).slice(0,160),detail:''};}
function parseQuestions(text){
  let m=QBLOCK.exec(String(text));
  if(m){try{let d=JSON.parse(m[1]);let qs=(d.questions||[]).filter(q=>q&&(q.question||q.label)).slice(0,8).map((q,i)=>({id:String(q.id||('Q'+(i+1))).slice(0,12),label:cleanQ(q.label).slice(0,80),question:cleanQ(q.question||q.label).slice(0,900),options:Array.isArray(q.options)?q.options.map(option).filter(o=>o.label).slice(0,8):[],recommended:cleanQ(q.recommended).slice(0,400),multi:!!q.multi}));
    // Context is Markdown the pop-up shows above the questions; without it, the message itself.
    if(qs.length)return {title:cleanQ(d.title).slice(0,160),context:String(d.context||'').slice(0,12000)||stripQuestions(text),questions:qs};}catch(e){}}
  let qs=[],cur=null;const Q=/^\s*(?:❓\s*)?(?:\*\*)?\s*Q(\d{1,2})\s*[·.:)\-–]\s*([^*\n:.]{1,60}?)\s*(?:\*\*)?\s*[.:]\s*(?:\*\*)?\s*(.*)$/,R=/^\s*(?:➡️\s*)?(?:\*\*)?\s*(?:Recommended|Đề xuất|Khuyến nghị|Gợi ý)\s*(?:\*\*)?\s*[:：]\s*(?:\*\*)?\s*(.*)$/i;
  for(let line of String(text).split('\n')){let a=Q.exec(line),b;if(a){cur={id:'Q'+a[1],label:cleanQ(a[2]),question:cleanQ(a[3]),options:[],recommended:'',multi:false};qs.push(cur);}else if(cur&&(b=R.exec(line)))cur.recommended=cleanQ(b[1]);else if(cur&&line.trim()&&!/^\s*(---|```)/.test(line)&&!cur.recommended)cur.question=(cur.question+' '+cleanQ(line)).trim();else if(cur&&/^#{1,4}\s/.test(line))cur=null;}
  qs=qs.filter(q=>q.question||q.label).slice(0,8);
  if(qs.length>=2)return {title:'',context:'',questions:qs};
  return looseQuestion(text);
}
// No block: a message whose last paragraph asks something still gets the pop-up, with the whole
// message as context and the choices it lists (or agree / change) as one-click answers.
function looseQuestion(text){
  let body=stripQuestions(text),paras=body.split(/\n\s*\n/).map(x=>x.trim()).filter(Boolean);if(!paras.length)return null;
  let i=paras.length-1;if(!/[?？]/.test(paras[i])){if(i>0&&/[?？]/.test(paras[i-1])&&/^\s*([-*]|\d+[.)]|[A-Fa-f][.)])\s+/m.test(paras[i]))i--;else return null;}
  let ask=paras[i],sent=ask.split(/(?<=[.!?？])\s+/).filter(x=>/[?？]/.test(x)).pop()||ask;
  let after=(paras[i+1]||'').split('\n'),before=(paras[i-1]||'').split('\n'),item=/^\s*(?:[-*]|\d+[.)]|[A-Fa-f][.)])\s+(.+)$/;
  let pick=lines=>lines.map(l=>(l.match(item)||[])[1]).filter(Boolean).map(x=>cleanQ(x));
  let opts=pick(after.length>1?after:ask.split('\n'));if(opts.length<2)opts=pick(before);
  opts=opts.length>=2&&opts.length<=6&&opts.every(o=>o.length<=160)?opts.map(o=>{let [l,...d]=o.split(/\s[—–:]\s|:\s/);return {label:l.slice(0,160),detail:d.join(' — ').slice(0,300)};}):[{label:t('Đồng ý, tiếp tục'),detail:''},{label:t('Đồng ý tất cả, làm tiếp các phần còn lại'),detail:''}];
  return {title:t('Panda cần bạn quyết định'),context:paras.slice(0,i).join('\n\n'),questions:[{id:'Q1',label:'',question:cleanQ(sent).slice(0,900),options:opts,recommended:opts[0].label,multi:false}],loose:true};
}
let askSet=null;
function oneClick(set){return set.questions.length===1&&set.questions[0].options.length&&!set.questions[0].multi;}
function openAsk(set){
  askSet=set;$('askTitle').textContent=set.title||t('Panda cần bạn trả lời');
  let ctx=$('askContext');ctx.replaceChildren();if(set.context&&set.context.trim()){ctx.append(markdown(set.context));ctx.classList.remove('hidden');}else ctx.classList.add('hidden');
  let quick=oneClick(set);$('askHint').textContent=t(quick?'Bấm một lựa chọn để gửi ngay, hoặc chọn Khác để ghi ý kiến.':'Chọn đề xuất của Panda hoặc ghi câu trả lời riêng. Các câu trả lời được gửi lại thành một tin nhắn.');
  $('askAll').classList.toggle('hidden',quick);
  let box=$('askList');box.replaceChildren();
  set.questions.forEach((q,i)=>{let f=el('fieldset','ask-q');f.dataset.i=i;if(set.questions.length>1||q.label)f.append(el('legend','',(set.questions.length>1?q.id+(q.label?' · ':''):'')+q.label));if(q.question)f.append(el('p','ask-text',q.question));
    if(q.options.length){let seg=el('div','choices');let type=q.multi?'checkbox':'radio';let rec=q.recommended.toLowerCase();
      for(let o of q.options){let isRec=!!rec&&(o.label.toLowerCase()===rec||(!q.multi&&rec.startsWith(o.label.toLowerCase())));
        if(quick){let b=el('button','choice'+(isRec?' recommended':''));b.type='button';b.append(el('strong','',o.label));if(o.detail)b.append(el('small','',o.detail));if(isRec)b.append(el('em','',t('Đề xuất')));b.onclick=()=>guard(()=>sendChoice(q,o.label));seg.append(b);continue;}
        let lab=el('label','choice'+(isRec?' recommended':''));let inp=el('input');inp.type=type;inp.name='ask'+i;inp.value=o.label;inp.checked=isRec;let d=el('span');d.append(el('strong','',o.label));if(o.detail)d.append(el('small','',o.detail));lab.append(inp,d);if(isRec)lab.append(el('em','',t('Đề xuất')));seg.append(lab);}
      f.append(seg);
      let other=el('div','ask-other');let oi=el('input');oi.type=type;oi.name='ask'+i;oi.value='__other';if(quick)oi.className='hidden';let free=el('textarea','ask-free');free.rows=2;free.placeholder=t('Khác: ghi điều bạn muốn thay đổi hoặc câu trả lời riêng');free.oninput=()=>{oi.checked=true;};other.append(oi,free);
      if(quick){let sb=el('button','outline small',t('Gửi ý kiến này'));sb.type='button';sb.onclick=()=>guard(()=>{if(!free.value.trim())throw Error(t('Ghi ý kiến trước khi gửi.'));return sendChoice(q,free.value.trim());});other.append(sb);}
      f.append(other);if(!quick&&!seg.querySelector('input:checked')&&q.recommended){oi.checked=true;free.value=q.recommended;}
    }else{let ta=el('textarea','ask-free');ta.rows=2;ta.value=q.recommended;ta.placeholder=t('Câu trả lời của bạn');f.append(ta);if(q.recommended)f.append(el('small','muted',t('Đã điền sẵn đề xuất của Panda.')));}
    box.append(f);});
  $('askSend').classList.toggle('hidden',quick);
  $('askDialog').showModal();$('askDialog').querySelector('.dialog-inner').scrollTop=0;let first=$('askList').querySelector('.choice');if(first)first.focus({preventScroll:true});
}
function sendChoice(q,val){$('prompt').value=(askSet.loose?'':q.id+(q.label?' ('+q.label+')':'')+': ')+val;$('askDialog').close();return send();}
function askAnswers(){
  return askSet.questions.map((q,i)=>{let f=document.querySelector('.ask-q[data-i="'+i+'"]');let free=f.querySelector('.ask-free');let val;
    if(q.options.length){let picked=[...f.querySelectorAll('input:checked')].map(x=>x.value==='__other'?free.value.trim():x.value).filter(Boolean);val=picked.join('; ');}else val=free.value.trim();
    return {q,val};});
}
function acceptAll(){askSet.questions.forEach((q,i)=>{let f=document.querySelector('.ask-q[data-i="'+i+'"]');let free=f.querySelector('.ask-free');if(!q.options.length){free.value=q.recommended;return;}let hit=[...f.querySelectorAll('input')].find(x=>x.value.toLowerCase()===q.recommended.toLowerCase());if(hit)hit.checked=true;else if(q.recommended){f.querySelector('input[value="__other"]').checked=true;free.value=q.recommended;}});}
function sendAsk(){
  let ans=askAnswers(),missing=ans.filter(a=>!a.val);
  if(missing.length)throw Error(t('Chưa trả lời:')+' '+missing.map(a=>a.q.id).join(', '));
  $('prompt').value=ans.map(a=>a.q.id+(a.q.label?' ('+a.q.label+')':'')+': '+a.val).join('\n');
  $('askDialog').close();return send();
}
// Links in replies: web links open in a new tab; a file of this project opens in a preview.
function projectPath(href){let h=decodeURIComponent(String(href).replace(/^<|>$/g,'').replace(/^file:\/\//,'')).replace(/\\/g,'/');if(project){let k=h.indexOf('/'+project.id+'/');if(k>=0)return h.slice(k+project.id.length+2);}return /^(\/|[A-Za-z]:)/.test(h)||h.includes('..')?null:h.replace(/^\.\//,'');}
async function previewFile(path){if(!project)return;let r=await fetch('/api/file?pid='+encodeURIComponent(project.id)+'&path='+encodeURIComponent(path),{headers:{'X-Panda-Token':token}});if(!r.ok){let j=await r.json().catch(()=>({}));throw Error(j.error||t('Không mở được tệp.'));}
  if(!/\.(md|txt|csv|json|tex|bib|html?)$/i.test(path)){await downloadFile({path});return;}
  let text=await r.text();$('fileTitle').textContent=path;let b=$('fileBody');b.replaceChildren(/\.md$/i.test(path)?markdown(text):el('pre','',text.slice(0,200000)));$('fileDialog').showModal();}
function payload(){return {pid:project?.id,provider:$('provider').value,prompt:$('prompt').value.trim(),skill:$('skill').value,format:$('format').value,language:$('language').value,model:claudeModel(),codex_model:$('codexModel').value.trim(),scenario:$('scenario').value.trim().toUpperCase(),theme:$('theme').value,spec:$('spec').value,local_server:$('localServer').value,local_url:$('localUrl').value.trim(),local_model:$('localModel').value.trim(),permissions:$('permMode').value,...(briefs[project?.id]||{})};}
async function copyText(text){try{await navigator.clipboard.writeText(text);toast(t('Đã sao chép.'));}catch{let a=el('textarea');a.value=text;document.body.append(a);a.select();document.execCommand('copy');a.remove();toast(t('Đã sao chép.'));}}
function setRun(active){$('runbar').classList.toggle('hidden',!active);$('send').disabled=active;$('reset').disabled=active;$('terminal').disabled=active;$('provider').disabled=active;['localServer','localUrl','localModel','loadModels','model','claudeModelId','codexModel','permMode'].forEach(i=>$(i).disabled=active);}
async function send(){if(runId)return;if(!project){showProjectDialog();return;}let p=payload();if(!p.prompt)throw Error(t('Nhập nội dung yêu cầu.'));if(p.provider==='local'&&!p.local_model)throw Error(t('Chọn hoặc gõ tên model trên máy.'));if(needsBrief(p)){openBrief();return;}let r=await api('/api/run',p);addMessage('user',p.prompt);$('prompt').value='';$('runState').textContent=t('Đang kết nối AI...');startPolling(r.id);}
function hhmmss(at){let d=at?new Date(at*1000):new Date();return d.toTimeString().slice(0,8);}
function renderApprovals(pending){let b=$('approvals');let ids=pending.map(v=>v.id).join(',');if(b.dataset.ids===ids)return;b.dataset.ids=ids;b.replaceChildren();for(let v of pending){let box=el('div','approval');box.append(el('h3','',t('Yêu cầu cấp quyền:')+' '+v.tool),el('p','',t('Xem toàn bộ tham số trước khi cho phép. Quyết định này không phải duyệt nội dung nghiên cứu. Yêu cầu tự từ chối nếu hết thời gian.')),el('pre','',JSON.stringify(v.input,null,2)));let acts=el('div','actions');for(let [name,decision,style] of [['Từ chối','deny','outline'],['Cho phép một lần','allow','primary']]){let but=el('button',style,t(name));but.onclick=()=>guard(async()=>{acts.querySelectorAll('button').forEach(x=>x.disabled=true);try{await api('/api/decision',{run:runId,id:v.id,decision});await poll();}catch(e){acts.querySelectorAll('button').forEach(x=>x.disabled=false);throw e;}});acts.append(but);}box.append(acts);b.append(box);}}
async function poll(){if(!runId||pollBusy)return;pollBusy=true;try{let r=await api('/api/run/'+runId+'?since='+cursor);cursor=r.next;for(let e of r.events){if(e.kind==='assistant')addMessage('assistant',e.text,true);}renderProgress(r);renderApprovals(r.pending);if(r.status!=='running'){clearInterval(pollTimer);clearInterval(clock.timer);runId=null;setRun(false);renderApprovals([]);await loadProject(r.pid,false);if(r.status==='completed'){let last=[...(project?.messages||[])].reverse().find(m=>m.role==='assistant');let qs=last&&parseQuestions(last.text);if(qs)openAsk(qs);}if(r.status==='error')toast(t('Lỗi:')+' '+r.error);else toast(t(r.status==='completed'?'Lượt chạy đã kết thúc.':'Đã dừng lượt chạy.'));}}catch(e){$('runNow').textContent=t('Kết nối:')+' '+e.message;}finally{pollBusy=false;}}
// Live progress: stage from STATUS.md (or the agent's to-do list), what it is doing right now, a clock.
let clock={base:0,at:0,timer:null};
const ACT={write:'Đang ghi',read:'Đang đọc',run:'Đang chạy lệnh','search-files':'Đang tìm trong file',skill:'Đang dùng skill',web:'Đang tra cứu',agent:'Subagent đang làm',plan:'Cập nhật danh sách việc',tool:'Đang dùng công cụ'};
const COMPOSE={Write:'Đang soạn',Edit:'Đang sửa',MultiEdit:'Đang sửa',Bash:'Đang chuẩn bị lệnh',PowerShell:'Đang chuẩn bị lệnh',text:'Đang viết trả lời',thinking:'Đang suy nghĩ'};
function fmtTime(s){s=Math.max(0,s|0);let m=Math.floor(s/60),h=Math.floor(m/60);return (h?h+':'+String(m%60).padStart(2,'0'):m)+':'+String(s%60).padStart(2,'0');}
function fmtSize(n){return n<1000?n+' '+t('ký tự'):(n/1000).toFixed(1)+' KB';}
function tickClock(){$('runClock').textContent=fmtTime(clock.base+(Date.now()-clock.at)/1000);}
// Time left, rounded the way a person would say it: "<1 min", "~4 min", "~1 h 20 min".
function left(sec,key){let m=Math.round(sec/60),v=sec<60?'<1 '+t('phút'):m<90?m+' '+t('phút'):Math.floor(m/60)+' '+t('giờ')+(m%60>=10?' '+Math.round(m%60/10)*10+' '+t('phút'):'');return t(key).replace(sec<60?'~{m}':'{m}',v);}
function renderProgress(r){let p=r.progress||{},state;clock.base=p.elapsed||0;clock.at=Date.now();tickClock();
 if(r.pending.length)state=t('Đang chờ bạn cấp quyền...');else if(p.stage){let g=p.stage;state=t('Bước')+' '+g.n+'/'+p.stages.length+': '+g.name+(g.total?' ('+g.count+'/'+g.total+')':'')+(g.state==='blocked'?' · '+t('đang chờ bạn'):p.stage_eta!=null?' · '+left(p.stage_eta,'bước này còn ~{m}'):'');}else state=t('Agent đang xử lý...');
 $('runState').textContent=state;let pct=p.percent;$('runMeter').classList.toggle('busy',pct==null);$('runFill').style.width=(pct==null?30:Math.max(3,pct))+'%';$('runPct').textContent=pct==null?(p.steps?p.steps+' '+t('bước'):''):pct+'%'+(p.eta!=null&&!r.pending.length?' · '+left(p.eta,'còn ~{m}'):'');
 let now='';if(p.composing){let c=p.composing;now=t(COMPOSE[c.tool]||'Đang chuẩn bị')+(c.target?' '+c.target:(COMPOSE[c.tool]?'':' '+c.tool))+(c.chars>200?' · '+fmtSize(c.chars):'');}else if(p.last){now=t(ACT[p.last.kind]||'Đang dùng công cụ')+(p.last.target?' '+p.last.target:'');}
 if(p.idle>45&&!r.pending.length)now+=(now?' · ':'')+t('mô hình đang xử lý, chưa có phản hồi mới')+' '+fmtTime(p.idle);
 $('runNow').textContent=now;
 let box=$('runStages');box.replaceChildren();let items=p.stages&&p.stages.length?p.stages.map(s=>[s.state,s.name]):(p.todos||[]).map(x=>[{completed:'done',in_progress:'doing'}[x.status]||'todo',x.content]);
 for(let [st,name] of items){let li=el('li',st);li.append(el('span','mark',{done:'✓',doing:'●',blocked:'!',todo:'○'}[st]||'○'),document.createTextNode(' '+name));box.append(li);}box.classList.toggle('hidden',!items.length);}
function startPolling(id){runId=id;cursor=0;setRun(true);clearInterval(clock.timer);clock={base:0,at:Date.now(),timer:setInterval(tickClock,1000)};clearInterval(pollTimer);pollTimer=setInterval(poll,750);poll();}
async function upload(){if(!project){showProjectDialog();$('upload').value='';return;}if(runId)throw Error(t('Hãy đợi lượt chạy kết thúc trước khi thêm tài liệu.'));for(let f of $('upload').files){if(f.size>25*1024*1024){toast(f.name+' '+t('vượt quá 25 MB.'));continue;}let url=await new Promise((resolve,reject)=>{let rd=new FileReader();rd.onload=()=>resolve(rd.result);rd.onerror=reject;rd.readAsDataURL(f);});await api('/api/upload',{pid:project.id,name:f.name,data:url.split(',')[1]});} $('upload').value='';await loadProject(project.id,false);toast(t('Đã thêm tài liệu nguồn.'));}
function noteText(){const v=$('provider').value;engineLabel();$('permBox').classList.toggle('hidden',v==='codex');permNote();$('claudeModelBox').classList.toggle('hidden',v!=='claude');$('codexModelBox').classList.toggle('hidden',v!=='codex');$('claudeModelId').classList.toggle('hidden',$('model').value!=='custom');if(v==='codex')guard(loadCodexModels);$('localBox').classList.toggle('hidden',v!=='local');$('providerNote').textContent=t(v==='codex'?'Codex: workspace-write, không nâng quyền.':v==='local'?'Claude Code chạy với mô hình trên máy bạn: không tốn token, nhưng yếu hơn ở việc dài nhiều bước. Luôn đọc kỹ kế hoạch và báo cáo kiểm tra.':'Claude: quyền công cụ theo cấu hình Claude.');}
function providerNote(){noteText();if($('provider').value==='local'&&!$('localUrl').value)localDefaults();}
function sessionLine(){engineLabel();if(!project){$('sessionStatus').textContent=t('Tạo dự án để bắt đầu');return;}const n={codex:'Codex',local:'LLM'}[project.provider]||'Claude';$('sessionStatus').textContent=project.session?t('Phiên')+' '+n+' '+t('có thể tiếp tục'):t('Sẵn sàng mở phiên mới');}
function localDefaults(){const s=localStorage.getItem('panda-local-server')||'ollama';$('localServer').value=s;$('localUrl').value=localStorage.getItem('panda-local-url-'+s)||LOCAL_URLS[s];$('localModel').value=localStorage.getItem('panda-local-model-'+s)||'';guard(loadModels);}
async function loadModels(){const s=$('localServer').value,u=$('localUrl').value.trim();if(!u){$('localState').textContent='';return;}$('localState').textContent=t('Đang hỏi server...');
let r=await api('/api/local-models?server='+encodeURIComponent(s)+'&url='+encodeURIComponent(u));$('localUrl').value=r.url;
let list=$('localModels');list.replaceChildren();for(const m of r.models){let o=el('option');o.value=m;list.append(o);}
if(!$('localModel').value&&r.models.length)$('localModel').value=r.models[0];
$('localState').textContent=!r.reachable?t('Không kết nối được server. Hãy mở phần mềm và bật server, rồi bấm Tải danh sách.'):r.models.length?r.label+': '+r.models.length+' '+t('model sẵn sàng'):t('Server chạy nhưng chưa có model nào. Tải một model trong phần mềm đó trước.');}
function rememberLocal(){const s=$('localServer').value;localStorage.setItem('panda-local-server',s);localStorage.setItem('panda-local-url-'+s,$('localUrl').value.trim());localStorage.setItem('panda-local-model-'+s,$('localModel').value.trim());}
function onLangChange(){$('crumb').textContent=t(names[view]);renderWPerm();noteText();showPick();renderChecks();if($('codexModel').dataset.def!==undefined)codexNote();sessionLine();if(data){renderHome();renderBamboo();renderJobLine();}if(view==='manage')drawManage();renderStatus();renderFiles();if(!runId)renderChat();guard(loadProjects);if($('provider').value==='local'&&$('localState').textContent)guard(loadModels);}
function bind(){$('provider').onchange=providerNote;$('permMode').onchange=()=>guard(()=>setPerm($('permMode').value));document.querySelectorAll('#langSwitch button').forEach(b=>b.onclick=()=>setLang(b.dataset.lang));$('localServer').onchange=()=>{const s=$('localServer').value;$('localUrl').value=localStorage.getItem('panda-local-url-'+s)||LOCAL_URLS[s];$('localModel').value=localStorage.getItem('panda-local-model-'+s)||'';localStorage.setItem('panda-local-server',s);guard(loadModels);};$('loadModels').onclick=()=>guard(async()=>{await loadModels();rememberLocal();});$('localUrl').onchange=()=>guard(async()=>{await loadModels();rememberLocal();});$('localModel').onchange=rememberLocal;document.addEventListener('click',e=>{let b=e.target.closest('[data-view]');if(b)navigate(b.dataset.view);});$('newProject').onclick=$('pmNew').onclick=()=>{if(runId)toast(t('Hãy kết thúc lượt chạy hiện tại.'));else showProjectDialog();};$('pmSearch').oninput=drawManage;$('pmSort').onchange=drawManage;$('emptyTrash').onclick=()=>guard(emptyTrash);$('cancelProject').onclick=()=>$('projectDialog').close();$('createProject').onclick=()=>guard(createProject);$('projectName').onkeydown=e=>{if(e.key==='Enter')guard(createProject);};$('mobileMenu').onclick=()=>document.querySelector('.sidebar').classList.toggle('open');$('send').onclick=()=>guard(send);$('prompt').onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();guard(send);}};$('upload').onchange=()=>guard(upload);$('refreshFiles').onclick=()=>guard(async()=>{if(project)await loadProject(project.id,false);});$('openFolder').onclick=()=>guard(async()=>{if(!project)throw Error(t('Chọn dự án trước.'));await revealProject(project);});$('stop').onclick=()=>guard(async()=>{if(runId)await api('/api/stop',{run:runId});});$('terminal').onclick=()=>guard(async()=>{if(!project)throw Error(t('Chọn dự án trước.'));let r=await api('/api/terminal',{pid:project.id,provider:$('provider').value,model:claudeModel(),codex_model:$('codexModel').value.trim(),permissions:$('permMode').value});await copyText(r.command);toast(t('Đã sao chép lệnh. Dán vào Terminal để mở phiên AI. Đóng Terminal trước khi quay lại Studio.'));});$('reset').onclick=()=>guard(async()=>{if(!project)return;if(confirm(t('Mở phiên mới? Lịch sử hiển thị trong Studio sẽ bị xóa, nhưng file dự án được giữ nguyên.'))){delete briefs[project.id];await api('/api/reset',{pid:project.id});await loadProject(project.id,false);}});$('bambooSearch').oninput=renderBamboo;$('bambooTheme').onchange=renderBamboo;document.querySelectorAll('#bambooTabs button').forEach(b=>b.onclick=()=>{if(bbTab===b.dataset.tab)return;bbTab=b.dataset.tab;$('bambooSearch').value='';renderBamboo();});$('bambooGroup').onchange=()=>{bbF[{types:'job',recipes:'rjob',posters:'pgroup'}[bbTab]]=$('bambooGroup').value;renderBamboo();};$('bambooTalk').onchange=()=>{bbF.talk=$('bambooTalk').value;renderBamboo();};$('check').onclick=()=>{checkAll();checkUpdate(true);loadTools().catch(e=>toast(e.message));};$('toolsCheck').onclick=()=>guard(loadTools);$('updateBtn').onclick=()=>guard(runUpdate);document.querySelectorAll('[data-check]').forEach(b=>b.onclick=()=>runCheck(b.dataset.check));document.querySelectorAll('[data-login]').forEach(b=>b.onclick=()=>login(b.dataset.login));document.querySelectorAll('[data-install]').forEach(b=>b.onclick=()=>guard(()=>wInstall(b.dataset.install)));document.querySelectorAll('[data-fixpath]').forEach(b=>b.onclick=()=>fixPath(b.dataset.fixpath));$('setupLocalServer').onchange=()=>runCheck('local');$('closeLayout').onclick=()=>$('layoutDialog').close();$('briefOk').onclick=confirmBrief;$('askSend').onclick=()=>guard(sendAsk);$('closeFile').onclick=()=>$('fileDialog').close();$('wEnter').onclick=enterStudio;$('wSkip').onclick=enterStudio;$('askAll').onclick=acceptAll;$('askChat').onclick=()=>{$('askDialog').close();$('prompt').focus();};$('briefSkip').onclick=()=>closeBrief({});$('pickType').onchange=()=>{$('pickGroup').value='';$('pickJob').value='';renderPicker();};$('pickJob').onchange=renderPicker;$('pickSearch').oninput=renderPicker;$('pickGroup').onchange=renderPicker;$('pickTheme').onchange=renderPicker;$('scenario').oninput=showPick;$('theme').onchange=showPick;$('model').onchange=()=>{noteText();localStorage.setItem('panda-claude-model',$('model').value);};$('claudeModelId').onchange=()=>localStorage.setItem('panda-claude-model-id',$('claudeModelId').value.trim());$('codexModel').onchange=()=>localStorage.setItem('panda-codex-model',$('codexModel').value.trim());}
async function init(){bind();navigate('welcome');try{data=await api('/api/catalog');fillSelects();renderHome();{let v=location.hash.slice(1);if(v&&v!=='welcome'&&names[v])navigate(v);}await loadStatus();checkUpdate();setInterval(checkUpdate,30*60*1000);Promise.all([runCheck('claude'),runCheck('codex')]).then(()=>{if(localStorage.getItem('panda-welcomed')&&aiReady()&&view==='welcome')navigate('home');});await loadProjects();if(projects.length)await loadProject(projects[0].id,true);}catch(e){toast(t('Không kết nối được Studio:')+' '+e.message);}}
init();
