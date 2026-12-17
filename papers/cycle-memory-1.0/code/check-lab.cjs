// Purely local unit tests for the calculator, independent of a browser.
const fs=require("node:fs"),assert=require("node:assert/strict"),path=require("node:path"),vm=require("node:vm");
const html=fs.readFileSync(path.resolve(__dirname,"../Transfer-lab.html"),"utf8");
const elements={};for(const m of html.matchAll(/\bid="([a-z]+)"/gi))elements[m[1]]={};
for(const [i,v] of Object.entries({h:1,delay:.01,pairs:2,rounding:0}))elements[i].value=v;
const context={document:{getElementById:k=>elements[k]}};
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],context);
const model=context.model;
assert.equal(elements.ps.textContent,'100.0000%');
assert.equal(elements.pf.textContent,'73.0065%');
elements.pick.onclick();assert.equal(elements.pairs.value,3);
elements.reset.onclick();
elements.rounding.value=64;
context.show();assert.equal(elements.ps.textContent,"99.9884%");
assert.equal(elements.check.textContent,'Hex bytes · A4 24 A4 24');
let tested=0;
for(let k=5;k<=80;k++)for(let m=1;m<=16;m++){
 let M=model(k/20,.01,m,0);
 assert.ok(Math.abs(1-M.points.at(-1)[1])<1e-12);
 let B=model(k/20,.01,m,64);
 assert.ok(B.bytes.every(b=>b>=0&&b<=255&&(b&127)>0));
 assert.ok(B.points.every(([,p,q,r])=>Math.min(p,q,r)>=0&&p+r<=1+1e-12&&q<=1+1e-12));
 tested++;
}
console.log(tested,"pairs of exact and rounded settings verified");
