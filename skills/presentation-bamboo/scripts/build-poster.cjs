#!/usr/bin/env node
'use strict';
// Editable one-page scientific poster wireframe. Never creates synthetic evidence.
const fs=require('fs'),path=require('path'),PptxGenJS=require('pptxgenjs');
const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,'../references',n),'utf8'));
const bamboo=read('bamboo.json'), posters=read('posters.json');
const args={};for(let i=2;i<process.argv.length;i+=2){if(!process.argv[i].startsWith('--')||!process.argv[i+1])throw Error('Expected --key value');args[process.argv[i].slice(2)]=process.argv[i+1];}
const s=posters.scenarios.find(r=>r.id===(args.id||'P010').toUpperCase());if(!s)throw Error('Unknown poster ID');
const p=posters.patterns[s.pattern],orientation=args.orientation||'portrait';if(!['portrait','landscape'].includes(orientation))throw Error('Use --orientation portrait or landscape');
const theme=bamboo.themes[args.style||s.theme];if(!theme)throw Error('Unknown style');
let mm=posters.sizes[args.size||'a0'];if(args.widthMm||args.heightMm){if(!args.widthMm||!args.heightMm)throw Error('Supply both --widthMm and --heightMm');mm=[Number(args.widthMm),Number(args.heightMm)];if((mm[0]>mm[1]?'landscape':'portrait')!==orientation&&mm[0]!==mm[1])throw Error('Orientation conflicts with custom dimensions');}else if(mm){mm=orientation==='landscape'?[mm[1],mm[0]]:mm.slice();}
if(!mm||!mm.every(v=>Number.isFinite(v)&&v>0))throw Error('Invalid size');
const scale=Number(args.scale||1);if(!Number.isFinite(scale)||scale<=0||scale>1)throw Error('Scale must be >0 and <=1');
const W=mm[0]*scale/25.4,H=mm[1]*scale/25.4;if(Math.max(W,H)>56||Math.min(W,H)<2)throw Error('PowerPoint canvas must be 2–56 inches; use an explicit proportional --scale and verify final print PDF size.');
const lang=args.lang||'en';if(!['en','vi'].includes(lang))throw Error('Use --lang en or vi');
const d=args.content?JSON.parse(fs.readFileSync(args.content,'utf8')):{};if(!d||typeof d!=='object'||Array.isArray(d))throw Error('Expected JSON object');if(d.slots&&Object.keys(d.slots).some(k=>!p.slots.includes(k)))throw Error('Invalid slot name for '+s.id);
const pptx=new PptxGenJS();pptx.defineLayout({name:'POSTER',width:W,height:H});pptx.layout='POSTER';pptx.author='Medskill Panda Bamboo';pptx.subject='Editable poster template; not research data';pptx.title=d.title||(lang==='vi'?s.vi:s.en);
const slide=pptx.addSlide();slide.background={color:theme.bg};const m=Math.min(W,H)*.035,g=m*.62,header=H*.16,footer=H*.085,bodyY=header+m*.45,bodyH=H-bodyY-footer-m*.4,bodyW=W-2*m;
const f=Math.min(W,H)/23.3858;const fsizes={title:Math.max(18*scale,65*f),author:Math.max(9*scale,28*f),heading:Math.max(9*scale,31*f),body:Math.max(8*scale,25*f),footer:Math.max(7*scale,19*f)};
function txt(text,x,y,w,h,opt={}){if(w<=0||h<=0)throw Error('Invalid text bounds');slide.addText(String(text),{x,y,w,h,fontFace:'Arial',color:theme.ink,fontSize:fsizes.body,margin:0,breakLine:false,fit:'shrink',valign:'top',...opt});}
function rect(x,y,w,h,c,line=c){slide.addShape(pptx.ShapeType.rect,{x,y,w,h,line:{color:line,width:.7},fill:{color:c}});}
rect(0,0,W,m*.24,theme.accent);
const title=d.title||(lang==='vi'?s.vi:s.en);
txt(title,m,m*.65,W-2*m,header*.56,{fontSize:fsizes.title,bold:true});
txt(d.authors||(lang==='vi'?'[Tác giả · Đơn vị · Hội nghị]':'[Authors · Affiliations · Conference]'),m,header*.68,W-2*m,header*.20,{fontSize:fsizes.author,color:theme.muted});
rect(m,header,W-2*m,m*.065,theme.accent);
for(let i=0;i<p.slots.length;i++){
 const k=p.slots[i],r=p[orientation][i],x=m+bodyW*r[0]/12+g*.5,y=bodyY+bodyH*r[1]/12+g*.5,w=bodyW*r[2]/12-g,h=bodyH*r[3]/12-g;
 const pad=m*.45,hh=Math.min(h*.30,Math.max(m*.60,fsizes.heading/72*2.4));
 rect(x,y,w,h,theme.panel,theme.border);rect(x,y,w,m*.065,theme.accent);
 const label=d.headings?.[k]||s.labels[k];txt(label,x+pad,y+pad*.55,w-2*pad,hh,{fontSize:fsizes.heading,bold:true,color:theme.accent});
 const val=d.slots?.[k];if(val!=null&&typeof val!=='string')throw Error('Slot '+k+' must be text; insert original images/charts in PowerPoint or use the native PPTX creation tool.');
 const placeholder=lang==='vi'?'[Thêm nội dung hoặc hình gốc]':'[Insert verified text or source figure]';
 const ty=y+pad*.55+hh+pad*.3,th=y+h-pad-ty;
 txt(val??placeholder,x+pad,ty,w-2*pad,th,{fontSize:fsizes.body,color:val==null?theme.muted:theme.ink,italic:val==null,align:val==null?'center':'left',valign:val==null?'mid':'top'});
}
const footerY=H-footer;rect(m,footerY,W-2*m,m*.06,theme.border);
const footerText=d.footer||(lang==='vi'?'[Tài liệu tham khảo · tài trợ · xung đột lợi ích · liên hệ]':'[References · Funding · Conflicts of interest · Contact]');
txt(footerText,m,footerY+m*.25,W-2*m,footer*.46,{fontSize:fsizes.footer,color:theme.muted});
const sizeLabel=`${mm[0].toFixed(1)} × ${mm[1].toFixed(1)} mm${scale!==1?' · artwork at '+scale*100+'%':''}`;
txt(`${s.id} / ${p.label} · ${sizeLabel} · ${lang==='vi'?'KHUNG MẪU – Không phải dữ liệu nghiên cứu':'TEMPLATE – Not research data'}`,m,H-footer*.37,W-2*m,footer*.25,{fontSize:fsizes.footer,color:theme.muted});
slide.addNotes(`Poster ${s.id}; ${s.guidance}\nIntended size: ${sizeLabel}. Output canvas: ${W.toFixed(4)} × ${H.toFixed(4)} in. Replace placeholders and template notice only after source verification. ${d.sources||''}`);
pptx.writeFile({fileName:path.resolve(args.out||'scientific-poster-template.pptx')}).catch(e=>{console.error(e);process.exitCode=1;});
