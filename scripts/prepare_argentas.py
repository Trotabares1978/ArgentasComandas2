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

replace_once(
    "function load(){try{var d=JSON.parse(localStorage.getItem(KEY));if(d&&Array.isArray(d.products)&&Array.isArray(d.orders)){var migrated=!Number(d.stateVersion)||Number(d.stateVersion)<4;d.orders.forEach(function(o){if(o.status==='pendiente')o.status='recibido';if(!Number(o.statusUpdatedAt))o.statusUpdatedAt=Number(o.updatedAt||o.createdAt)||Date.now();if(!o.day){var dt=new Date(Number(o.createdAt)||Date.now());o.day=dt.getFullYear()+'-'+String(dt.getMonth()+1).padStart(2,'0')+'-'+String(dt.getDate()).padStart(2,'0')}if(migrated&&o.status!=='entregada'&&o.status!=='cancelada'&&o.status!=='oculta')o.status='recibido'});d.stateVersion=4;return d}}catch(e){}return{products:defaults,orders:[],nextOrder:1,stateVersion:4,updatedAt:Date.now()}}",
    "function load(){var raw=localStorage.getItem(KEY);if(raw===null)return{products:defaults,orders:[],nextOrder:1,stateVersion:4,updatedAt:Date.now()};var d;try{d=JSON.parse(raw)}catch(e){alert('Base local ilegible: se bloqueó el inicio para evitar sobrescribir datos. No borres los datos de la aplicación y contactá soporte.');throw new Error('Base local ilegible: se bloqueó el inicio para evitar sobrescribir datos')}if(!d||!Array.isArray(d.products)||!Array.isArray(d.orders)){alert('Esquema local inesperado: inicio bloqueado. Los datos se conservaron sin modificar.');throw new Error('Esquema local inesperado: inicio bloqueado')}var migrated=!Number(d.stateVersion)||Number(d.stateVersion)<4;d.orders.forEach(function(o){if(o.status==='pendiente')o.status='recibido';if(!Number(o.statusUpdatedAt))o.statusUpdatedAt=Number(o.updatedAt||o.createdAt)||Date.now();if(!o.day){var dt=new Date(Number(o.createdAt)||Date.now());o.day=dt.getFullYear()+'-'+String(dt.getMonth()+1).padStart(2,'0')+'-'+String(dt.getDate()).padStart(2,'0')}if(migrated&&o.status!=='entregada'&&o.status!=='cancelada'&&o.status!=='oculta')o.status='recibido'});d.stateVersion=4;return d}",
    "Fail closed on malformed local database",
)


(assets/"index.html").write_text(html,encoding="utf-8")
print(f"Argentas 232 canónico preparado: {len(html)} caracteres desde {len(parts)} partes")
