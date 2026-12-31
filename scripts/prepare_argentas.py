from pathlib import Path

root=Path(__file__).resolve().parents[1]
source=root/"source"; assets=root/"app"/"src"/"main"/"assets"; assets.mkdir(parents=True,exist_ok=True)
parts=sorted(source.glob("argentas-original-*.part"))
if not parts: raise SystemExit("No se encontraron partes de Argentas original")
html="".join(p.read_text(encoding="utf-8") for p in parts)
# Desde la base canónica 232, las partes ya contienen el HTML final completo.
# No volver a inyectar bridges/overlays antiguos: eso degradaría la versión 232.
if "</body>" not in html:
    raise SystemExit("Argentas 232 no contiene </body>")

def replace_once(old, new, label):
    global html
    count = html.count(old)
    if count == 0 and new in html:
        print(label + ": already applied")
        return
    if count != 1:
        raise SystemExit(f"{label}: expected one exact anchor, found {count}; refusing to patch")
    html = html.replace(old, new, 1)
    print(label + ": patched")

replace_once(
    "console.error('Argentas Supabase: rechazo de phx_join:',reason);state('DESCONECTADO','Supabase rechazó la suscripción: '+reason);return",
    "console.error('Argentas Supabase: rechazo de phx_join:',reason);state('DESCONECTADO','Supabase rechazó la suscripción: '+reason);schedule();try{if(ws)ws.close()}catch(e){}return",
    "Retry after Supabase join rejection",
)
replace_once(
    "console.error('Argentas Supabase: error del canal:',systemReason);state('DESCONECTADO','Error del canal Supabase: '+systemReason);return",
    "console.error('Argentas Supabase: error del canal:',systemReason);state('DESCONECTADO','Error del canal Supabase: '+systemReason);schedule();try{if(ws)ws.close()}catch(e){}return",
    "Retry after Supabase channel error",
)

def replace_once(old,new,label):
    global html
    count=html.count(old)
    if count==0 and new in html:
        print(label+": already applied")
        return
    if count!=1:
        raise SystemExit(f"{label}: expected one exact anchor, found {count}; refusing to patch")
    html=html.replace(old,new,1)
    print(label+": patched")

# If Realtime rejects the channel join, report it and force a clean reconnect.
# Scheduling before closing ensures onclose does not create a duplicate retry timer.
replace_once(
    "console.error('Argentas Supabase: rechazo de phx_join:',reason);state('DESCONECTADO','Supabase rechazó la suscripción: '+reason);return",
    "console.error('Argentas Supabase: rechazo de phx_join:',reason);state('DESCONECTADO','Supabase rechazó la suscripción: '+reason);schedule();try{if(ws)ws.close()}catch(e){}return",
    "Retry after Supabase join rejection",
)
replace_once(
    "console.error('Argentas Supabase: error del canal:',systemReason);state('DESCONECTADO','Error del canal Supabase: '+systemReason);return",
    "console.error('Argentas Supabase: error del canal:',systemReason);state('DESCONECTADO','Error del canal Supabase: '+systemReason);schedule();try{if(ws)ws.close()}catch(e){}return",
    "Retry after Supabase channel error",
)


# Add the beer product and image mapping to the generated app bundle.
replace_once(
    '''{id:"e2",name:"Lata de Gaseosa",category:"Extras",price:2000,cost:900,desc:"Lata 354ml",active:!0,featured:!1},{id:"pi1"''',
    '''{id:"e2",name:"Lata de Gaseosa",category:"Extras",price:2000,cost:900,desc:"Lata 354ml",active:!0,featured:!1},{id:"e3",name:"Lata de cerveza 500 cc",category:"Extras",price:3000,cost:1500,desc:"Lata de cerveza 500 cc",active:!0,featured:!1},{id:"pi1"''',
    "Beer product in default catalog",
)
replace_once(
    '''e2:{id:"e2",baseImg:d7},pi1:''',
    '''e2:{id:"e2",baseImg:d7},e3:{id:"e3",baseImg:"cerveza-500cc.webp"},pi1:''',
    "Beer product image mapping",
)
replace_once(
    '''(k.category==="Milanesas"||k.category==="Pizzas")&&!B.has(k.id)''',
    '''(k.category==="Milanesas"||k.category==="Pizzas"||k.id==="e3")&&!B.has(k.id)''',
    "Migrate beer into existing product catalogs",
)


replace_once(
    "var ws=null,joined=false,reconnectTimer=null,heartbeatTimer=null,closing=false,lastRecoveryAt=0;",
    "var ws=null,joined=false,reconnectTimer=null,heartbeatTimer=null,closing=false,lastRecoveryAt=0,recoveryInFlight=false;",
    "Track in-flight recovery polling",
)

# Keep the live board fresh even when a Realtime INSERT notification is delayed.
replace_once(
    "async function recoverRecent(){\\ntry{",
    "async function recoverRecent(){\\nif(recoveryInFlight)return;recoveryInFlight=true;\\ntry{",
    "Prevent overlapping recovery polls",
)
replace_once(
    "}catch(e){console.warn('Argentas Supabase recovery error',e)}\\n}\\nfunction stopHeartbeat()",
    "}catch(e){console.warn('Argentas Supabase recovery error',e)}finally{recoveryInFlight=false}\\n}\\nfunction stopHeartbeat()",
    "Release recovery poll lock",
)
replace_once(
    "setTimeout(connect,50);",
    "setInterval(function(){if(joined&&!closing)recoverRecent()},3000);\\nsetTimeout(connect,50);",
    "Poll recent commands as Realtime fallback",
)
replace_once(
    "pending?'SINCRONIZANDO':'SINCRONIZADO'",
    "pending?'SINCRONIZANDO':'CONECTADO'",
    "Do not label transport connectivity as full synchronization",
)

# Show a live elapsed clock for every order, and a separate preparation clock once preparation starts.
replace_once(
    "function updatePrepTimers(){document.querySelectorAll('[data-prep-timer]').forEach(function(el){var id=el.getAttribute('data-prep-timer'),o=db.orders.find(function(x){return x&&String(x.id)===String(id)});if(o&&o.status==='preparando'&&Number(o.preparingAt)>0)el.textContent=formatPrepElapsed(Date.now()-Number(o.preparingAt))})}setInterval(updatePrepTimers,1000);",
    "function updatePrepTimers(){document.querySelectorAll('[data-prep-timer]').forEach(function(el){var id=el.getAttribute('data-prep-timer'),o=db.orders.find(function(x){return x&&String(x.id)===String(id)});if(o&&o.status==='preparando'&&Number(o.preparingAt)>0)el.textContent=formatPrepElapsed(Date.now()-Number(o.preparingAt))});document.querySelectorAll('[data-order-timer]').forEach(function(el){var id=el.getAttribute('data-order-timer'),o=db.orders.find(function(x){return x&&String(x.id)===String(id)});if(o&&Number(o.createdAt)>0)el.textContent=formatPrepElapsed(Date.now()-Number(o.createdAt))})}setInterval(updatePrepTimers,1000);",
    "Update live order and preparation clocks",
)
replace_once(
    "prepClock=o.status==='preparando'&&Number(o.preparingAt)>0?'<div class=\"ac-prep-clock\"><span class=\"small\">TIEMPO EN PREPARACIÓN</span><span class=\"ac-prep-time\" data-prep-timer=\"'+o.id+'\">'+formatPrepElapsed(prepElapsed)+'</span></div>':'',alarmHtml=alarm30?'<div class=\"ac-order-alarm alarm30\"><div><span class=\"big\">🚨 30 MINUTOS</span><span class=\"small\">DEMORADA · REVISAR</span>'+prepClock+'</div></div>':alarm20?'<div class=\"ac-order-alarm alarm20\"><div><span class=\"big\">⚠️ 20 MINUTOS</span><span class=\"small\">ATENCIÓN · REVISAR</span>'+prepClock+'</div></div>':o.status==='preparando'?'<div class=\"ac-order-alarm\"><div>'+prepClock+'</div></div>':'<div class=\"ac-order-alarm\"><div><span class=\"small\">TIEMPO DE COMANDA</span></div></div>'",
    "prepClock=o.status==='preparando'&&Number(o.preparingAt)>0?'<div class=\"ac-prep-clock\"><span class=\"small\">TIEMPO EN PREPARACIÓN</span><span class=\"ac-prep-time\" data-prep-timer=\"'+o.id+'\">'+formatPrepElapsed(prepElapsed)+'</span></div>':'',orderClock=Number(o.createdAt)>0?'<div class=\"ac-prep-clock\"><span class=\"small\">TIEMPO DE COMANDA</span><span class=\"ac-prep-time\" data-order-timer=\"'+o.id+'\">'+formatPrepElapsed(Date.now()-Number(o.createdAt))+'</span></div>':'',alarmHtml=alarm30?'<div class=\"ac-order-alarm alarm30\"><div><span class=\"big\">🚨 30 MINUTOS</span><span class=\"small\">DEMORADA · REVISAR</span>'+orderClock+prepClock+'</div></div>':alarm20?'<div class=\"ac-order-alarm alarm20\"><div><span class=\"big\">⚠️ 20 MINUTOS</span><span class=\"small\">ATENCIÓN · REVISAR</span>'+orderClock+prepClock+'</div></div>':o.status==='preparando'?'<div class=\"ac-order-alarm\"><div>'+orderClock+prepClock+'</div></div>':'<div class=\"ac-order-alarm\"><div>'+orderClock+'</div></div>'",
    "Render live clocks on all order cards",
)

(assets/"index.html").write_text(html,encoding="utf-8")
print(f"Argentas 232 canónico preparado: {len(html)} caracteres desde {len(parts)} partes")
