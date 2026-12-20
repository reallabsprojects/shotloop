const ink='#0C0D10',paper='#F8F5EC',blue='#1049EB',yellow='#FFDF36',gray='#C1C3C5';
const g=(x,y,k,v,attr='')=>'<g transform="translate('+x+' '+y+') scale('+k+')" '+attr+'>'+v+'</g>'
const circ=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
const rect=(x,y,w,h,c,more='')=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" '+more+'/>'
const path=(d,c,more='')=>'<path fill="'+c+'" fill-rule="evenodd" d="'+d+'" '+more+'/>'
const arc='M172 101 C236 45 336 4 418 4 C535 4 596 57 596 137 C596 222 527 304 406 339 C461 299 493 249 493 208 C493 154 447 124 369 124 C321 124 269 139 221 157Z'
const leaf=(c,r=false)=>path(arc,c,r?'transform="rotate(180 300 250)"':'')
const eye=(c=ink,d=blue)=>leaf(c)+leaf(c,true)+circ(300,250,84,d)
const icon=(x,y,w,c=ink,d=blue)=>g(x,y,w/600,eye(c,d))
const lockO='M0 126 C0 82.4 33.6 49 78 49 C122.4 49 156 82.4 156 126 C156 169.6 122.4 203 78 203 C33.6 203 0 169.6 0 126Z M45.5 126 C45.5 144.5 59.4 159.5 78 159.5 C96.6 159.5 110.5 144.5 110.5 126 C110.5 107.5 96.6 92.5 78 92.5 C59.4 92.5 45.5 107.5 45.5 126Z'
const en=(c=ink)=>[
path('M0 176 L24 145 C40 157 59 165 79 165 C90 165 96 162 96 156 C96 149 88 147 67 143 C32 137 12 128 12 100 C12 69 37 49 77 49 C99 49 121 55 140 66 L120 99 C105 90 91 86 77 86 C66 86 60 89 60 95 C60 101 68 103 89 107 C124 113 145 123 145 151 C145 184 118 203 78 203 C50 203 23 195 0 176Z',c),
path('M154 0 H202 V66 C212 55 228 49 244 49 C279 49 301 71 301 107 V199 H253 V118 C253 102 244 93 228 93 C213 93 202 104 202 121 V199 H154Z',c),
g(309,0,1,path(lockO,c)),
path('M466 53 H488 V23 L536 13 V53 H570 V93 H536 V139 C536 153 543 159 558 159 C563 159 568 158 572 157 L574 198 C566 200 557 201 548 201 C509 201 488 184 488 150 V93 H466Z',c),
path('M583 0H631V199H583Z',c),
g(640,0,1,path(lockO,c)),g(803,0,1,path(lockO,c)),
path('M967 53H1013V65 C1024 55 1038 49 1056 49 C1097 49 1128 82 1128 126 C1128 170 1097 203 1056 203 C1040 203 1026 198 1015 188 V250 H967Z M1013 126 C1013 145 1027 160 1046.5 160 C1066 160 1080 145 1080 126 C1080 107 1066 92 1046.5 92 C1027 92 1013 107 1013 126Z',c)].join('')
const bowl='M10 110 L58 120 C53 131 51 142 51 151 C51 168 60 175 78 175 H167 V79 H216 V218 H74 C25 218 2 194 2 153 C2 137 5 123 10 110Z'
const fa=(c=ink)=>[
path(bowl,c), circ(87,255,21,c),circ(140,255,21,c),circ(113.5,299,21,c),
path('M313 79 H384 V175 H451 V13 H501 V218 H383 C381 263 352 287 296 287 C278 287 259 283 242 276 L257 236 C269 241 282 244 296 244 C317 244 330 236 333 218 H307 C266 218 240 192 240 150 C240 109 268 79 313 79Z M316 122 C299 122 289 133 289 150 C289 166 298 175 313 175 H335 V122Z',c),
g(527,0,1,path(bowl,c)),circ(604,68,21,c),circ(657,68,21,c),
path('M771 13 H821 V175 H878 V103 H927 V175 H951 C969 175 977 167 977 150 V103 H1026 V147 C1026 166 1036 175 1053 175 H1079 V79 H1128 V218 H1059 C1032 218 1013 211 1000 195 C987 211 970 218 944 218 H771Z',c),
circ(970,66,21,c),circ(1023,66,21,c),circ(996.5,22,21,c)].join('')
const english=(x,y,w,c=ink)=>g(x,y,w/1128,en(c))
const persian=(x,y,w,c=ink)=>g(x,y,w/1128,fa(c))
const hEn=(c=ink,d=blue)=>icon(0,0,360,c,d)+english(422,43,1128,c)
const hFa=(c=ink,d=blue)=>persian(0,0,1128,c)+icon(1190,9,360,c,d)
const vEn=(c=ink,d=blue)=>icon(264,0,600,c,d)+english(0,554,1128,c)
const vFa=(c=ink,d=blue)=>icon(264,0,600,c,d)+persian(0,546,1128,c)
const svg=(w,h,data,name='Shotloop')=>'<svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="'+name+'">\n<title>'+name+'</title>\n'+data+'\n</svg>'

const clamp=(v)=>Math.max(0,Math.min(1,v))
const phase=(f,start,end)=>clamp((f-start)/(end-start))
const ease=t=>1-Math.pow(1-t,3)
const curve=t=>t*t*t*(t*(t*6-15)+10)
const dynEye=(time,primary,spot)=>{
  const part=(progress,flip)=>progress>0?'<g transform="translate(300 250) rotate('+((flip?180:0)-79*(1-ease(progress)))+') scale('+ease(progress)+') translate(-300 -250)">'+leaf(primary)+'</g>':''
  return part(phase(time,5,14),false)+part(phase(time,14,23),true)+circ(300,250,84*ease(phase(time,-1,5)),spot)
}
const frames=240
const render=(f)=>{
 const idx=curve(phase(f,32,55))
 const transition=curve(phase(f,117,141))
 const after=f>=129, bg=after?paper:blue,fg=after?ink:paper,ac=after?blue:yellow
 const offset=after?0:1-idx
 const scale=.94*(1+.26*offset)
 const ty=540-151*idx
 const cx=960
 const code=g(cx-300*scale,ty-250*scale,scale,dynEye(f,fg,ac))
 let word=after?persian(429.84,675,1060.32,fg):english(429.84,675+130*(1-idx),1060.32,fg)
 let masked='<defs><clipPath id="w"><rect x="280" y="648" width="1360" height="'+Math.max(0,idx*362)+'"/></clipPath></defs><g clip-path="url(#w)">'+word+'</g>'
 const radius=after?1260*(1-transition)*2:1260*transition*2
 const wipe=f>=117&&f<=141?circ(cx,ty,radius,yellow):''
 return svg(1920,1080,rect(0,0,1920,1080,bg)+code+masked+wipe,'Shotloop')
}
// Shotloop • 4 seconds • 60 fps • silent bilingual studio signature
// Run with Node.js and FFmpeg including its librsvg decoder. Writes a new file.
const fs=require('node:fs'),pathAPI=require('node:path'),os=require('node:os')
const {execFileSync}=require('node:child_process')
const target=pathAPI.resolve(process.argv[2]||'Shotloop-Intro.mp4')
if(fs.existsSync(target))throw Error('Choose a new target file')
const dir=fs.mkdtempSync(pathAPI.join(os.tmpdir(),'shotloop-'))
try {
 for(let n=0;n<frames;n++)fs.writeFileSync(pathAPI.join(dir,String(n).padStart(3,'0')+'.svg'),render(n))
 execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-n','-framerate','60','-i',pathAPI.join(dir,'%03d.svg'),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','4','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-metadata','title=Shotloop | Real Labs','-movflags','+faststart',target],{stdio:'inherit'})
} finally {
 fs.rmSync(dir,{recursive:true,force:true})
}
