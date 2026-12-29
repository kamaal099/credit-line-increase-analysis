"""Standalone report. Only aggregate data goes into the browser."""
import json


def render(rows):
    return PAGE.replace('__ROWS__', json.dumps(rows))


PAGE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Credit line review | Taiwan 2005</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#142f3e;font:16px/1.5 system-ui}
main{max-width:980px;margin:auto;padding:4vw 5vw}small{font-weight:700;letter-spacing:2px;color:#12645b}
h1{font:normal clamp(34px,5vw,56px)/1.06 Georgia;margin:20px 0}
h2{font:normal 26px Georgia;margin:30px 0 12px}
section{background:white;padding:22px;border-top:3px solid #186c65}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
label{display:block}input{width:100%;accent-color:#16675d}output{float:right;font-weight:bold}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:10px 4px;border-bottom:1px solid #d8deda}
th:first-child,td:first-child{text-align:left} .scroll{overflow:auto}
b,a{color:#10665c}i{display:block;height:13px;margin:5px 0 12px;background:#197369}
.delay{background:#bc552c}footer{font-size:14px;margin-top:26px}
@media(max-width:600px){.grid{grid-template-columns:1fr}section{padding:12px}table{font-size:13px}}
</style><main>
<small>PORTFOLIO REVIEW &nbsp; / &nbsp; TAIWAN · SEP 2005</small>
<h1>What does a clean latest month miss?</h1>
<p id=lead></p>
<section><small>01 &nbsp; / &nbsp; NEXT-MONTH DEFAULT RATE</small>
<h2>Earlier delays separate risk in both usage bands</h2>
<div class=grid id=bars></div>
<p>Each bar uses the same 0–30% scale. Earlier delay means at least one positive repayment status from April through August. Both groups had status zero in September.</p></section>
<h2>How much extra credit would the policy offer?</h2>
<section><div class=grid>
<label>Moderate use <output id=mo></output><input id=m type=range min=1 max=15 value=5></label>
<label>High use <output id=ho></output><input id=h type=range min=1 max=15 value=10></label></div>
<div class=scroll><table><thead><tr><th>Scenario</th><th>Accounts</th><th>Defaults</th><th>Rate</th><th>Added NT$</th></tr></thead><tbody id=results></tbody></table></div>
<p id=note aria-live=polite></p><button onclick="m.value=5;h.value=10;update()">Restore 5% and 10%</button></section>
<h2>Before a pilot</h2>
<p>Review earlier delays separately. Check affordability and demand with current data. A larger offer changes available credit. These historical outcomes cannot tell us how much customers would draw or whether an increase would cause defaults.</p>
<details><summary>Screen definitions and full portfolio</summary>
<p>After excluding positive latest status, above-limit balances, negative status and negative bills, moderate use is above 30% through 60% of the limit. High use is above 60% through 100%.</p>
<table><thead><tr><th>Segment</th><th>Accounts</th><th>Defaults</th><th>Rate</th></tr></thead><tbody id=allrows></tbody></table></details>
<footer><a href="https://doi.org/10.24432/C55S3H">Yeh · UCI Default of Credit Card Clients</a> · CC BY 4.0 · Historical simulation</footer>
<script>
const rows=__ROWS__, candidates=rows.filter(r=>r[5]>0), clean=candidates.filter(r=>!r[1]), flagged=candidates.filter(r=>r[1]);
const sum=(a,k)=>a.reduce((s,r)=>s+r[k],0),fmt=n=>n.toLocaleString('en-US'),rate=a=>(100*sum(a,3)/sum(a,2)).toFixed(2)+'%';
const el=id=>document.getElementById(id),m=el('m'),h=el('h');
el('lead').innerHTML='Of '+fmt(sum(candidates,2))+' accounts in the original screen, '+fmt(sum(flagged,2))+' had an earlier delay. Their default rate was <b>'+rate(flagged)+'</b> compared with <b>'+rate(clean)+'</b> for the rest.';
for(const band of new Set(rows.map(r=>r[0]))){
 const group=rows.filter(r=>r[0]===band);
 el('allrows').innerHTML+='<tr><td>'+band+'</td><td>'+fmt(sum(group,2))+'</td><td>'+fmt(sum(group,3))+'</td><td>'+rate(group)+'</td></tr>';
 if(group[0][5])el('bars').innerHTML+='<div><h3>'+band+'</h3>'+group.map(r=>(r[1]?'Earlier delay':'No earlier delay')+' · '+rate([r])+'<i class="'+(r[1]?'delay':'')+'" style="width:'+parseFloat(rate([r]))/0.3+'%"></i>').join('')+'</div>';
}
function update(){
 el('mo').value=m.value+'%';el('ho').value=h.value+'%';
 const added=a=>a.reduce((s,r)=>s+r[4]*(r[0]==='High use'?h:m).value/100,0);
 el('results').innerHTML=[['Original screen',candidates],['No earlier delay',clean],['Set aside',flagged]].map(([name,a])=>'<tr><td>'+name+'</td><td>'+fmt(sum(a,2))+'</td><td>'+fmt(sum(a,3))+'</td><td>'+rate(a)+'</td><td>'+fmt(added(a))+'</td></tr>').join('');
 el('note').textContent='The extra check removes NT$'+fmt(added(flagged))+' from proposed limits. Adjusting offer sizes leaves membership and historical rates unchanged.';
}
m.oninput=h.oninput=update;update();
</script></main></html>"""
