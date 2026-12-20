// Shared engine: text-on-screen reel with avatar, yellow subtitles, canvas illustrations
const W=1080,H=1920,MAIN=document.getElementById('c').getContext('2d');let g=MAIN;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t,prog=(t,a,d)=>clamp((t-a)/d);
const eo=t=>1-Math.pow(1-clamp(t),3),eio=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2},eback=t=>{t=clamp(t);const c1=1.9,c3=c1+1;return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2)};
const RED='#E2402F',INK='#1C1A19',GREY='#8E877C',CREAM='#F3EEE4',SUBY='#ffe21a',GREEN='#2E9E5B',BLUE='#2F80ED',NAVY='#1B2340',GOLD='#E8A93A';
const R=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r);}
const CACHE={};function mk(k,w,h,fn){if(!CACHE[k]){const c=document.createElement('canvas');c.width=w;c.height=h;const og=g;g=c.getContext('2d');fn();g=og;CACHE[k]=c;}return CACHE[k];}
function paper(){g.drawImage(mk('paper',W,H,()=>{g.fillStyle=CREAM;g.fillRect(0,0,W,H);g.fillStyle='rgba(60,45,30,0.13)';for(let x=20;x<W;x+=40)for(let y=20;y<H;y+=40){g.beginPath();g.arc(x,y,2.2,0,7);g.fill();}
 for(let i=0;i<4000;i++){g.fillStyle=`rgba(120,90,60,${R(i)*0.05})`;g.fillRect(R(i+1)*W,R(i+2)*H,2,2);}}),0,0);}
function night(t){const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#0E1430');gr.addColorStop(1,'#283a6b');g.fillStyle=gr;g.fillRect(0,0,W,H);
 for(let i=0;i<90;i++){g.fillStyle=`rgba(255,255,255,${0.25+0.5*Math.abs(Math.sin(t*1.5+i))})`;g.beginPath();g.arc(R(i)*W,R(i+7)*1100,1.2+R(i+3)*2.4,0,7);g.fill();}}
function snow(t,n=70,a=0.8){for(let i=0;i<n;i++){const sp=40+R(i)*70;const y=((R(i+5)*H+t*sp)%(H+40))-20;const x=R(i+9)*W+Math.sin(t*0.8+i)*24;g.fillStyle=`rgba(255,255,255,${a*(0.4+R(i+2)*0.6)})`;g.beginPath();g.arc(x,y,2+R(i+4)*5,0,7);g.fill();}}
function card(x,y,w,h,r=34,fill='#fff'){g.save();g.shadowColor='rgba(0,0,0,0.16)';g.shadowBlur=40;g.shadowOffsetY=16;g.fillStyle=fill;rr(x,y,w,h,r);g.fill();g.restore();}
function txt(s,x,y,font,col=INK,align='left'){g.font=font;g.fillStyle=col;g.textAlign=align;g.textBaseline='alphabetic';g.fillText(s,x,y);g.textAlign='left';}
function pop(t,t0,x,y,fn,d=0.32){if(t<t0)return;const k=eback(prog(t,t0,d));g.save();g.translate(x,y);g.scale(k,k);g.globalAlpha=clamp(prog(t,t0,0.1));fn();g.restore();}
function slideIn(t,t0,fn,dy=60,d=0.35){if(t<t0)return;const k=prog(t,t0,d);g.save();g.globalAlpha=clamp(k*2);g.translate(0,(1-eo(k))*dy);fn();g.restore();}
function stamp(s,x,y,t,t0,rot=-0.07,size=50,col=RED){if(t<t0)return;const k=prog(t,t0,0.16);const sc=lerp(1.8,1,eo(k));g.save();g.translate(x,y);g.rotate(rot);g.scale(sc,sc);g.globalAlpha=clamp(k*3);
 g.font=`900 ${size}px Inter`;const w=g.measureText(s).width+48;g.fillStyle='rgba(255,255,255,0.95)';rr(-w/2,-size*0.78,w,size*1.56,12);g.fill();g.strokeStyle=col;g.lineWidth=6;g.stroke();g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';g.fillText(s,0,3);g.restore();}
function pill(s,x,y,t,t0,{col=INK,fill='#fff',size=36}={}){if(t<t0)return;const k=eback(prog(t,t0,0.3));g.save();g.font=`800 ${size}px Inter`;const w=g.measureText(s).width+size*1.4;g.translate(x,y);g.scale(k,k);
 g.fillStyle=fill;rr(-w/2,-size*0.9,w,size*1.8,size*0.9);g.fill();g.strokeStyle=col;g.lineWidth=4;g.stroke();g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';g.fillText(s,0,2);g.restore();}
function tag(s,col=GREY,y=130){g.save();g.font='700 32px "DejaVu Sans Mono"';g.fillStyle=col;g.fillText(s,72,y);g.restore();}
// ---- yellow subtitles: SUBS=[[t0,t1,'text', size?]] ----
function subs(T){for(const [a,b,s,sz] of SUBS){if(T<a||T>=b)continue;const size=sz||92,lh=size*1.1;g.font=`900 ${size}px "Inter Display"`;
  const ws=s.split(' ');const gap=size*0.3;const LW=ln=>ln.split(' ').reduce((a,w)=>a+g.measureText(w).width,0)+gap*(ln.split(' ').length-1);
  const lines=[];let cur='';for(const w of ws){const tr=cur?cur+' '+w:w;if(LW(tr)>930&&cur){lines.push(cur);cur=w;}else cur=tr;}lines.push(cur);
  const y0=SUBY0-(lines.length-1)*lh/2;let wi=0;const step=Math.min(0.12,(b-a-0.3)/ws.length);
  lines.forEach((ln,li)=>{let x=540-LW(ln)/2;for(const w of ln.split(' ')){const t0=a+wi*step;wi++;const wpx=g.measureText(w).width;if(T<t0){x+=wpx+gap;continue;}
    const k=prog(T,t0,0.18);const sc=lerp(0.55,1,eback(k));const out=prog(T,b-0.12,0.12);g.save();g.globalAlpha=clamp(k*2)*(1-out);g.translate(x+wpx/2,y0+li*lh);g.scale(sc,sc);
    g.textAlign='center';g.lineJoin='round';g.lineWidth=size*0.2;g.strokeStyle='#14110f';g.strokeText(w,0,0);g.fillStyle=SUBY;g.fillText(w,0,0);g.restore();x+=wpx+gap;}});}}
let SUBY0=1180;
// ---- avatar ----
const PZ={};
function poseAt(t){let p=POSES[0][1];for(const [a,k] of POSES)if(t>=a)p=k;return p;}
function avatar(t){if(HIDE_AV&&HIDE_AV(t))return;const pz=poseAt(t);const img=PZ[pz];const S=0.5,AW=1254*S;const X=W-AW+70,Y=H-AW+30;
 let lastSw=0;for(const [a] of POSES)if(t>=a)lastSw=a;const sw=eback(prog(t,lastSw,0.35));const bob=Math.sin(t*2.1)*6;
 g.save();g.translate(X+AW/2,Y+AW);g.scale(lerp(0.92,1,sw),lerp(0.92,1,sw));g.translate(-X-AW/2,-Y-AW+bob);g.drawImage(img,X,Y,AW,AW);g.restore();}
let HIDE_AV=null;
function render(T){g=MAIN;let cur=null;for(const s of SC){if(T>=s[0]&&T<s[1])cur=s;}
 if(cur){const [a,b,fn]=cur;fn(T,T-a);const kin=1-eo(prog(T,a,0.25));if(kin>0&&a>0){g.fillStyle=`rgba(243,238,228,${kin})`;g.fillRect(0,0,W,H);}}
 avatar(T);subs(T);
 g.fillStyle='rgba(28,26,25,0.15)';g.fillRect(0,0,W,10);g.fillStyle=RED;g.fillRect(0,0,W*clamp(T/DUR),10);}
window.ready=(async()=>{const ld=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s;});
 for(const k of ['base','surprise','phone','point','wave'])PZ[k]=await ld('../cut_'+k+'.png');
 for(const f of ['900 76px "Inter Display"','900 40px Inter','800 40px Inter','700 40px Inter','600 40px Inter','700 30px "DejaVu Sans Mono"','64px "Noto Color Emoji"'])await document.fonts.load(f,'Абв😀');return 1;})();
