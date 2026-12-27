/* An invented room, to show what a room file needs. It is not anyone's home.
   Sizes are in metres here and turned into engine units (M metres each) by u().
   A room measured from video would use its reconstruction units instead, with its own scale.
   From inside, wall positions run left to right. */
const u=metres=>metres/M,W=u(3.4),D=u(2.8),x0=-W/2,x1=W/2,z0=-D/2,z1=D/2
/* ---------- floor and walls: wall(from, to, inward normal, openings, details) ---------- */
const floor=add(S,new T.PlaneGeometry(W,D),K.floor,0,0,0,-Math.PI/2);floor.castShadow=false
box(S,W+1,.7,D+1,m('#7d6f62',.9),0,-.74,0,.03).castShadow=false
K.wall.color.set('#dfe3dc')
const sky=tex(256,256,(g,w,h)=>{const c=g.createLinearGradient(0,0,0,h);c.addColorStop(0,'#a9cbe4');c.addColorStop(.7,'#e9eef0');g.fillStyle=c;g.fillRect(0,0,w,h);g.fillStyle='#8aa27f';g.beginPath();g.ellipse(70,h+30,150,90,0,0,7);g.ellipse(220,h+40,130,85,0,0,7);g.fill()})
const L=u(.8),R=u(2),B=u(.95),TOP=u(2.05)
const east=wall([x1,z0],[x1,z1],[-1,0],[[L,R,B,TOP]],(g,z)=>win(g,z,L,R,B,TOP,[(L+R)/2],(B+TOP)/2,sky))
const south=wall([x1,z1],[x0,z1],[0,-1]),north=wall([x0,z0],[x1,z0],[0,1])
const west=wall([x0,z1],[x0,z0],[1,0],[],(g,z)=>{const c=D*.6,w=u(.76),h=u(2.03);box(g,w+1,h+.5,.12,K.trim,c,0,z*.04,.03);box(g,w,h,.12,K.white,c,.05,z*.09,.03);add(g,new T.SphereGeometry(.2,20,14),K.brass,c+w/2-.5,u(.95),z*.35)})
/* ---------- furniture: item(name, note, x, z, turn, build), origin on the floor at its centre ---------- */
const bed=item('Daybed','Single daybed with a striped cover.',x1-u(1.03),z1-u(.52),Math.PI,g=>{const w=u(2),d=u(.95)
 for(const x of[-1,1])box(g,.35,u(.75),d,K.birch,x*(w/2-.2),0,0,.08)
 box(g,w-.4,u(.2),d-.2,K.birch,0,u(.12),0,.05);box(g,w-.8,u(.2),d-.3,m('#fff',.95,{map:stripes(3,3)}),0,u(.32),0,.35);pillow(g,K.linen,3,2.4,1.1,-w/2+2,u(.6),0,0,Math.PI/2,0)})
item('Desk','Plain desk with a lamp.',x1-u(.32),z0+u(.75),Math.PI/2,g=>{const w=u(1.1),d=u(.58),t=u(.74) // the person sits at -z
 box(g,w,.2,d,K.birch,0,t-.2,0,.03);for(const x of[-1,1])for(const z of[-1,1])box(g,.25,t-.2,.25,K.white,x*(w/2-.25),0,z*(d/2-.25),.03)
 cyl(g,.45,.1,K.black,1.7,t,.6);cyl(g,.06,1.6,K.black,1.7,t,.6);add(g,new T.ConeGeometry(.65,.8,40,1,true),K.shade,1.7,t+1.9,.6);box(g,1.5,.3,1.1,K.red,-1.3,t,.3,.03)})
item('Desk chair','Simple wooden chair.',x1-u(.95),z0+u(.75),Math.PI/2,g=>{const s=u(.42),h=u(.45)
 box(g,s,.2,s,K.oak,0,h-.2,0,.05);for(const x of[-1,1])for(const z of[-1,1])box(g,.18,z<0?u(.85):h-.1,.18,K.oak,x*(s/2-.12),0,z*(s/2-.12),.04);box(g,s-.2,.9,.12,K.oak,0,u(.62),-s/2+.12,.05)})
item('Bookcase','Low oak bookcase.',x0+u(.75),z0+u(.18),0,g=>{const w=u(.9),d=u(.3),h=u(1.1)
 for(const x of[-1,1])box(g,.15,h,d,K.oak,x*(w/2-.08),0,0,.02);for(let i=0;i<4;i++)box(g,w-.2,.15,d-.05,K.oak,0,i*(h-.15)/3,0,.02);box(g,w-.2,h-.1,.06,K.oak,0,.05,-d/2+.05,0)
 for(let r=0;r<3;r++)for(let i=0;i<9;i++)box(g,.3,1.1+((i*7+r)%4)*.12,1.1,m(['#b4532f','#2f4a52','#d9a441','#e8dfcf'][(i+r)%4],.8),-w/2+.5+i*.4,.15+r*(h-.15)/3,.05,.02)})
item('Rug','Woven rug.',-u(.35),0,0,g=>{box(g,u(1.5),.08,u(1.1),K.sofa,0,0,0,.03).castShadow=false})
/* ---------- what the engine needs to know ---------- */
const hills=tex(300,400,(g,w,h)=>{g.fillStyle='#f0e2cb';g.fillRect(0,0,w,h);g.fillStyle='#d8763f';g.beginPath();g.arc(205,120,46,0,7);g.fill();[['#7f9a86',230],['#4f7467',290],['#2d4b49',340]].forEach(([c,y],i)=>{g.fillStyle=c;g.beginPath();g.ellipse(i%2?80:230,y+90,230,110,0,0,7);g.fill()})})
const ROOM={
 r:12,                       // half-size of the shadowed area; must reach past the walls
 wide:1.2,                   // how far the outside view backs off on a narrow screen
 sun:[-9,36,-11],
 scale:'This is an invented room.',
 views:{                     // one per button in room.json: outside camera and target, then where you stand and look inside
  home:{name:'Example room',p:[-32,32,-34],t:[0,4.2,.5],eye:[-u(1.2),8.4,-u(.6)],look:[.8,-.24,.45]},
  desk:{name:'Desk and window',p:[-32,32,34],t:[0,4.2,-.5],eye:[-u(1.2),8.4,u(.6)],look:[.8,-.24,-.4]}},
 area:[x0+.4,x1-.4,z0+.4,z1-.4], // how far a piece can be dragged: x from, to, z from, to
 free:[x0+.2,x1-.2,z0+.2,z1-.2], // where a new piece may be placed
 mid:[0,0],                  // and where to start looking
 hang:[south,east,north],    // walls for new pictures, best first
 solid:[],                   // fixed blocks to check fit against: {name,y0,y1,q:[[x,z] x 4]}
 kind:{Daybed:'bed',Desk:'desk','Desk chair':'deskchair',Bookcase:'shelf',Rug:'rug'}, // what each piece can be swapped for
 top:{Desk:u(.74)},          // height of a surface that things stand on
 back:['Desk'],              // pieces whose front faces -z
 ignore:/^$/,                // ids left out of fit checks
 lit:[['desk',1.7,u(.74)+1.7,.6,46]], // evening lights: item id, position in the item, strength
 art:[{id:'hills',name:'Hills',note:'Drawn in code.',pic:hills,ar:.75,w:u(.45),frame:K.blackM,wall:south,u:W*.55,y:u(1.25)}]}
