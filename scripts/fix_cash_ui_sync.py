from pathlib import Path

path = Path("app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")

anchor = 'window.addEventListener("argentas-sales-sync",h);return()=>window.removeEventListener("argentas-sales-sync",h)},[]),q.useEffect(()=>{try{let d=n.map'
patch = '''window.addEventListener("argentas-sales-sync",h);return()=>window.removeEventListener("argentas-sales-sync",h)},[]),q.useEffect(()=>{let refreshCaja=()=>{try{var cashRaw=localStorage.getItem("argentas_cash");if(cashRaw!==null){var cashValue=JSON.parse(cashRaw);if(cashValue&&typeof cashValue==="object"&&!Array.isArray(cashValue))l(cashValue)}var expensesRaw=localStorage.getItem("argentas_expenses");if(expensesRaw!==null){var expensesValue=JSON.parse(expensesRaw);if(Array.isArray(expensesValue))i(expensesValue)}var closuresRaw=localStorage.getItem("argentas_closures");if(closuresRaw!==null){var closuresValue=JSON.parse(closuresRaw);if(Array.isArray(closuresValue))p(closuresValue)}}catch(e){console.warn("No se pudo refrescar Caja sincronizada",e)}};window.addEventListener("argentas-caja-sync",refreshCaja);return()=>window.removeEventListener("argentas-caja-sync",refreshCaja)},[]),q.useEffect(()=>{try{let d=n.map'''

if 'window.addEventListener("argentas-caja-sync",refreshCaja)' in html:
    print("Cash UI synchronization listener already installed")
elif html.count(anchor) == 1:
    html = html.replace(anchor, patch, 1)
else:
    raise SystemExit(f"Expected unique React sales-sync anchor, found {html.count(anchor)}; refusing to patch blindly")

# Caja open/close must carry a monotonic version so every device can resolve
# the shared state deterministically (recordVersion reads updatedAt).
open_old = 'H8=()=>{l({isOpen:!0,initialCash:u.initialCash,openedAt:new Date().toISOString()})'
open_new = 'H8=()=>{l({isOpen:!0,initialCash:u.initialCash,openedAt:new Date().toISOString(),updatedAt:Date.now()})'
close_old = 'l({isOpen:!1,initialCash:u.initialCash,openedAt:null})'
close_new = 'l({isOpen:!1,initialCash:u.initialCash,openedAt:null,updatedAt:Date.now()})'
for old_value, new_value, label in [(open_old, open_new, "open"), (close_old, close_new, "close")]:
    if html.count(new_value) == 1:
        continue
    if html.count(old_value) != 1:
        raise SystemExit(f"Expected one Caja {label} state anchor, found {html.count(old_value)}")
    html = html.replace(old_value, new_value, 1)

if 'window.addEventListener("argentas-caja-sync",refreshCaja)' not in html:
    raise SystemExit("Caja cross-device refresh listener is missing")
if open_new not in html:
    raise SystemExit("Caja open timestamp guard failed")
if close_new not in html:
    raise SystemExit("Caja close timestamp guard failed")

path.write_text(html, encoding="utf-8")
print("Caja open/close now carry updatedAt and refresh React state after remote sync")
