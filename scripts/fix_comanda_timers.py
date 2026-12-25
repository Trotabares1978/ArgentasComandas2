from pathlib import Path

path = Path("app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")

old_alarm_state = "var comandaAlarmed20={},comandaAlarmed30={};"
new_alarm_state = """var comandaAlarmed20={},comandaAlarmed30={},COMANDA_ALARM_KEY='argentas_comanda_alerts_v1';
try{var savedComandaAlarms=JSON.parse(localStorage.getItem(COMANDA_ALARM_KEY)||'null');if(savedComandaAlarms&&typeof savedComandaAlarms==='object'){comandaAlarmed20=savedComandaAlarms.alarm20||{};comandaAlarmed30=savedComandaAlarms.alarm30||{}}}catch(e){}
function saveComandaAlarmState(){try{localStorage.setItem(COMANDA_ALARM_KEY,JSON.stringify({alarm20:comandaAlarmed20,alarm30:comandaAlarmed30}))}catch(e){}}"""
if new_alarm_state not in html:
    if html.count(old_alarm_state) != 1:
        raise SystemExit(f"Expected one comanda alarm-state anchor, found {html.count(old_alarm_state)}")
    html = html.replace(old_alarm_state, new_alarm_state, 1)

old_save = "  if(changed)renderOrders();\n}"
new_save = "  if(changed){saveComandaAlarmState();renderOrders();}\n}"
if new_save not in html:
    if html.count(old_save) != 1:
        raise SystemExit(f"Expected one comanda alarm persistence anchor, found {html.count(old_save)}")
    html = html.replace(old_save, new_save, 1)

old_default = """':o.status==='preparando'?'<div class="ac-order-alarm"><div>'+prepClock+'</div></div>':'<div class="ac-order-alarm"><div><span class="small">TIEMPO DE COMANDA</span></div></div>';"""
new_default = """':o.status==='preparando'?'<div class="ac-order-alarm"><div>'+prepClock+'</div></div>':'<div class="ac-order-alarm"><div><span class="small">TIEMPO DE COMANDA</span>'+prepClock+'</div></div>';"""
if new_default not in html:
    if html.count(old_default) != 1:
        raise SystemExit(f"Expected one comanda timer-render anchor, found {html.count(old_default)}")
    html = html.replace(old_default, new_default, 1)

checks = {
    "timer is rendered for ordinary received orders": new_default in html,
    "20/30-minute alert state is restored from local storage": "localStorage.getItem(COMANDA_ALARM_KEY)" in html,
    "alert state is persisted after a threshold fires": "saveComandaAlarmState();renderOrders();" in html,
    "20-minute visual threshold remains": "alarmAge>=20*60*1000" in html,
    "30-minute visual threshold remains": "alarmAge>=30*60*1000" in html,
    "live timer continues updating each second": "setInterval(updatePrepTimers,1000)" in html,
}
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("Comanda timer regression guards failed: " + ", ".join(failed))

path.write_text(html, encoding="utf-8")
print(f"Comanda timer and persistent 20/30-minute alerts applied; {len(checks)} regression guards passed.")
