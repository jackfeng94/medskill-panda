#!/usr/bin/env node
'use strict';
// Native editable PowerPoint wireframes; no invented chart points or clinical data.
const fs=require('fs'), path=require('path');
const PptxGenJS=require('pptxgenjs');
const bamboo=JSON.parse(fs.readFileSync(path.join(__dirname,'../references/bamboo.json'),'utf8'));
const args={};for(let i=2;i<process.argv.length;i+=2){if(!process.argv[i].startsWith('--')||!process.argv[i+1])throw Error('Expected --key value');args[process.argv[i].slice(2)]=process.argv[i+1];}
const scenario=bamboo.scenarios.find(s=>s.id===(args.id||'S002').toUpperCase());if(!scenario)throw Error('Unknown scenario ID');
const variant=(args.variant||'A').toUpperCase();if(!scenario.variants.includes(variant))throw Error('Unsupported variant for '+scenario.id);
const lang=args.lang||'en';if(!['vi','en'].includes(lang))throw Error('Use --lang vi or en');
const content=args.content?JSON.parse(fs.readFileSync(args.content,'utf8')):{slides:[]};if(!Array.isArray(content.slides)||content.slides.length>scenario.slides)throw Error('Content must contain slides array of at most '+scenario.slides+' items');
function regions(p){return p.regions.map((r,i)=>variant==='B'?{...r,x:1-r.x-r.w}:variant==='C'?{...r,x:0,y:i===0?.02:.70,w:1,h:i===0?.62:.24}:r);}
const pptx=new PptxGenJS();pptx.layout='LAYOUT_WIDE';pptx.author='Medskill Panda Bamboo';pptx.subject='Editable layout template; not clinical evidence';pptx.title=lang==='vi'?scenario.vi:scenario.en;
const style=args.style||scenario.theme||'academic';const theme=bamboo.themes[style];if(!theme)throw Error('Unknown style '+style+'; choose '+Object.keys(bamboo.themes).join(', '));
const C={navy:theme.ink,teal:theme.accent,slate:theme.muted,pale:theme.panel,border:theme.border,white:theme.bg};
function text(slide,s,x,y,w,h,opt={}){slide.addText(String(s),{x,y,w,h,fontFace:'Arial',fontSize:15,color:C.navy,margin:0,breakLine:false, valign:'mid',...opt});}
for(let i=0;i<scenario.sequence.length;i++){
 const key=scenario.sequence[i],p=bamboo.patterns[key],slide=pptx.addSlide(),d=content.slides[i]||{};slide.background={color:C.white};
 const title=d.title||((lang==='vi'?scenario.vi:scenario.en)+(scenario.slides>1?' · '+(i+1)+'/'+scenario.slides:''));
 text(slide,scenario.id+'  /  '+variant+'  /  '+p.label,0.58,0.22,12.15,0.27,{fontSize:12,bold:true,color:C.teal});
 text(slide,title,0.58,0.56,12.15,0.76,{fontSize:27,bold:true,fit:'shrink'});
 if(theme.mode==='side'){slide.addShape(pptx.ShapeType.rect,{x:.25,y:.55,w:.085,h:.78,line:{color:C.teal,transparency:100},fill:{color:C.teal}});}else if(theme.mode==='rule'){slide.addShape(pptx.ShapeType.line,{x:0.58,y:1.38,w:12.17,h:0,line:{color:C.teal,width:1.3}});}else{slide.addShape(pptx.ShapeType.line,{x:.58,y:1.38,w:1.3,h:0,line:{color:C.teal,width:1.8}});}
 for(const r of regions(p)){
  const x=.58+12.17*r.x,y=1.55+5.15*r.y,w=12.17*r.w,h=5.15*r.h;
  slide.addShape(pptx.ShapeType.rect,{x,y,w,h,line:{color:C.border,width:1,dashType:'dash'},fill:{color:C.pale}});
  const pad=.12, labelH=Math.min(.38,h*.36), small=h<1;
  text(slide,r.label,x+pad,y+.06,w-2*pad,labelH,{fontSize:small?12:14,bold:true,color:C.slate,fit:'shrink'});
  const actual=d.slots&&Object.prototype.hasOwnProperty.call(d.slots,r.key)?d.slots[r.key]:null;
  const body=actual===null?(lang==='vi'?'[Thêm nội dung / hình gốc]':'[Insert source content / figure]'):String(actual);
  if(h-labelH-.14>.17)text(slide,body,x+pad,y+labelH+.09,w-2*pad,h-labelH-.16,{fontSize:actual===null?(small?11:16):(small?12:19),color:actual===null?C.slate:C.navy,italic:actual===null,valign:'mid',align:actual===null?'center':'left',fit:'shrink'});
 }
 const foot=(lang==='vi'?'KHUNG MẪU · Không phải dữ liệu nghiên cứu':'TEMPLATE · Not research data')+(d.citation?'  |  '+d.citation:'');
 text(slide,foot,.58,6.99,11.75,.25,{fontSize:10,color:C.slate,fit:'shrink'});text(slide,String(i+1),12.4,6.99,.35,.25,{fontSize:10,color:C.slate,align:'right'});
 slide.addNotes('Layout '+scenario.id+' / '+key+' / variant '+variant+' / style '+style+'\n'+theme.guidance+'\n'+scenario.guidance+'\nReplace placeholder regions with verified source content. '+(d.citation||''));
}
pptx.writeFile({fileName:path.resolve(args.out||'medical-template.pptx')}).catch(e=>{console.error(e);process.exitCode=1;});
