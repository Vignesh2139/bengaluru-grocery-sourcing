const fs=require("node:fs");
const vm=require("node:vm");
const assert=require("node:assert/strict");
const s=fs.readFileSync(require("node:path").join(__dirname,"template.html"),"utf8");
const prices=(date,market,price,vegetable="Tomato",variety="Local",grade="FAQ")=>({date,market,price,vegetable,variety,grade});
const fixture={baselineByVegetable:{Tomato:"City APMC",Onion:"Farm APMC"},destination:"Majestic, Bengaluru",capacity:500,markets:[{market:"City APMC",district:"Bengaluru Urban",transport:100,baseline:true},{market:"Farm APMC",district:"Kolar",transport:500},{market:"Hill APMC",district:"Kolar",transport:250}],prices:[
 prices("2026-01-01","City APMC",23), prices("2026-01-01","Farm APMC",20),
 prices("2026-01-02","City APMC",24), prices("2026-01-02","Farm APMC",20),
 prices("2026-01-03","City APMC",20),
 prices("2026-01-02","City APMC",50,"Tomato","Hybrid"), prices("2026-01-02","Hill APMC",48,"Tomato","Hybrid"), prices("2026-01-02","Hill APMC",49,"Tomato","Hybrid"),
 prices("2026-01-01","City APMC",15,"Onion"),prices("2026-01-01","Farm APMC",10,"Onion"),
]};
class El {
 constructor(){ this.children=[];this.listeners={};this.textContent="";this.value="";this.style={setProperty(){}}; }
 replaceChildren(...c){this.children=c;if(c.length&&c[0].value!==undefined&&c[0].isOption)this.value=c[0].value;}
 append(...c){this.children.push(...c);}
 addEventListener(k,v){this.listeners[k]=v;}
 setAttribute(){}
}
const el=new Map();
const get=id=>{if(!el.has(id)) el.set(id,new El());return el.get(id)};
get("dataset").textContent=JSON.stringify(fixture);
class Option{constructor(label,value){this.label=label;this.value=value;this.isOption=true}}
const document={getElementById:get,createElement:()=>new El(),createElementNS:()=>new El(),createTextNode:v=>v};
const src=s.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
vm.runInNewContext(src,{document,Option,Intl,Date});
const change=(id,value,event="change")=>{get(id).value=value;get(id).listeners[event]()};
assert.equal(get("date").value,"2026-01-02");
assert.equal(get("winner").textContent,"Tie");
assert.match(get("switch").textContent,/above 100 kg/);
assert.match(get("missing").textContent,/Hill APMC/);
change("chart-market","Farm APMC");
assert.equal(get("legend").children.length,1);
assert.equal(get("ranks").children.length,2);
change("chart-market","");
assert.equal(get("ranks").children.length,2);
change("quantity","50","input");
assert.equal(get("winner").textContent,"City APMC");
assert.equal(get("total").textContent,"₹1,300");
change("quantity","200","input");
assert.equal(get("winner").textContent,"Farm APMC");
assert.equal(get("total").textContent,"₹4,500");
assert.match(get("history").textContent,/1 of 1/);
assert.match(get("history").textContent,/₹200/);
change("date","2026-01-03");
assert.equal(get("winner").textContent,"No comparison");
change("series",JSON.stringify(["Hybrid","FAQ"]));
assert.equal(get("coverage").textContent,"1 / 3");
assert.match(get("missing").textContent,/Hill APMC/);
change("vegetable","Onion");
change("quantity","100","input");
assert.equal(get("winner").textContent,"Farm APMC");
assert.ok(get("chart").children.length); assert.match(get("history").textContent,/dates with both Farm APMC/);
console.log("PASS: report-date fallback; same-day ranking; tie; quantity switch; landed cost; historical savings; exact varieties; conflict rejection; crop change; chart generation.");
