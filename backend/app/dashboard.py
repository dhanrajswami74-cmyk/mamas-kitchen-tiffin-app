"""Owner dashboard HTML served at /dashboard (PIN protected)."""
DASHBOARD_HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mama's Kitchen - Owner Dashboard</title>
<style>
body{font-family:Inter,system-ui,sans-serif;background:#faf6ef;color:#1d2b22;margin:0}
header{background:#173d2a;color:#fff;padding:18px 24px}header h1{margin:0;font-size:22px}
main{max-width:1100px;margin:auto;padding:24px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px}
.card{background:#fff;border-radius:14px;padding:18px;box-shadow:0 2px 10px rgba(0,0,0,.06)}
.card b{font-size:28px;display:block}.card span{color:#667}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;margin-top:18px}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid #eee;font-size:14px}th{background:#173d2a;color:#fff}
button{background:#c65d2e;color:#fff;border:0;border-radius:8px;padding:6px 10px;cursor:pointer;margin-right:4px}
input{padding:10px;border-radius:8px;border:1px solid #ccc}
</style></head><body>
<header><h1>Mama's Kitchen - Owner Dashboard</h1></header><main>
<div id="login"><p>Enter admin PIN:</p><input id="pin" type="password">
<button onclick="load()">Open Dashboard</button></div>
<div id="app" style="display:none">
<div class="cards" id="cards"></div>
<h2>Recent Orders</h2><div id="orders"></div>
<h2>Menu</h2><div id="menu"></div></div></main>
<script>
let PIN="";
async function api(path,opts={}){opts.headers={...(opts.headers||{}),"X-Admin-Pin":PIN,"Content-Type":"application/json"};
 const r=await fetch(path,opts); if(!r.ok) throw new Error(await r.text()); return r.json();}
async function load(){PIN=document.getElementById("pin").value;
 try{const s=await api("/admin/stats");document.getElementById("login").style.display="none";
 document.getElementById("app").style.display="block";
 document.getElementById("cards").innerHTML=
  [["Total Orders",s.total_orders],["Today's Orders",s.today_orders],
   ["Revenue Estimate (Rs.)",s.revenue_estimate],["Pending",s.pending],
   ["Confirmed",s.confirmed],["Delivered",s.delivered]]
  .map(x=>`<div class="card"><b>${x[1]}</b><span>${x[0]}</span></div>`).join("");
 const orders=await api("/orders");
 document.getElementById("orders").innerHTML="<table><tr><th>ID</th><th>Customer</th><th>Area</th><th>Meal</th><th>Qty</th><th>Plan</th><th>Status</th><th>Update</th></tr>"+
  orders.map(o=>`<tr><td>${o.id}</td><td>${o.customer_name}<br>${o.phone}</td><td>${o.area}</td><td>${o.meal_type}</td><td>${o.quantity}</td><td>${o.plan_type}</td><td>${o.status}</td>
  <td>${["confirmed","delivered","paid"].map(st=>`<button onclick="setStatus(${o.id},'${st}')">${st}</button>`).join("")}</td></tr>`).join("")+"</table>";
 const menu=await fetch("/menu").then(r=>r.json());
 document.getElementById("menu").innerHTML="<table><tr><th>Item</th><th>Type</th><th>Price (Rs.)</th></tr>"+
  menu.map(m=>`<tr><td>${m.name}</td><td>${m.category}</td><td>${m.price}${m.is_sample_price?" (sample)":""}</td></tr>`).join("")+"</table>";
 }catch(e){alert("Wrong PIN or server error");}}
async function setStatus(id,status){await api(`/orders/${id}/status`,{method:"PATCH",body:JSON.stringify({status})});load();}
</script></body></html>"""
