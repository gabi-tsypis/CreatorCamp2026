import network
import time
import json
import asyncio

from microdot import Microdot
from microdot.websocket import with_websocket

import tonkalib
import robot

import wifi_config

SAFETY_TIMEOUT_MS = 500


class Link:
    connected = False
    last_seen_ms = 0

link = Link()


#WIFI
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(wifi_config.SSID, wifi_config.PASSWORD)
        for _ in range(30):
            if wlan.isconnected():
                break
            time.sleep(1)
    if wlan.isconnected():
        ip = wlan.ifconfig()[0]
        print("Connected. Pico IP address:", ip)
        print("Open this in your laptop browser:  http://%s" % ip)
        return ip
    else:
        raise RuntimeError("Wi-Fi failed. Check SSID/password.")


# WEB SERVER
app = Microdot()

#Status Page
DEBUG_PAGE = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Robot Controller Status</title>
  <style>
    body { font-family: sans-serif; text-align: center; padding-top: 60px; }
    #status { font-size: 2.5em; font-weight: bold; padding: 30px; border-radius: 16px; display: inline-block; }
    .off { background: #f8d7da; color: #842029; }
    .on  { background: #d1e7dd; color: #0f5132; }
    .hint { color: #666; margin-top: 30px; }
  </style>
</head>
<body>
  <div id="status" class="off">No controller</div>
  <div class="hint">Plug in the 8BitDo controller and press any button.</div>
  <div class="hint"><a href="/">Go to kids page</a></div>

<script>
let ws = new WebSocket("ws://" + location.host + "/ws");
let padIndex = null;

function setStatus(connected) {
  let el = document.getElementById("status");
  if (connected) { el.textContent = "Controller connected"; el.className = "on"; }
  else { el.textContent = "No controller"; el.className = "off"; }
}

window.addEventListener("gamepadconnected", (e) => { padIndex = e.gamepad.index; setStatus(true); });
window.addEventListener("gamepaddisconnected", (e) => { padIndex = null; setStatus(false); });

// Standard Gamepad mapping button indices.
function readPad() {
  if (padIndex === null) return;
  let gp = navigator.getGamepads()[padIndex];
  if (!gp) return;

  let b = gp.buttons;
  let ax = gp.axes;
  let state = {
    a: b[0].pressed, b: b[1].pressed, x: b[2].pressed, y: b[3].pressed,
    lb: b[4].pressed, rb: b[5].pressed,
    lt: b[6].pressed, rt: b[7].pressed,
    select: b[8].pressed, start: b[9].pressed,
    up: b[12].pressed, down: b[13].pressed, left: b[14].pressed, right: b[15].pressed,
    lx: ax[0] || 0, ly: ax[1] || 0, rx: ax[2] || 0, ry: ax[3] || 0
  };

  if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(state));
}

// Send controller state ~30x per second.
setInterval(readPad, 33);
</script>
</body>
</html>"""

#Kid's Control Page 
PAGE = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Robot Controller</title>
  <style>
    :root {
      --body: #2a2d33;
      --panel: #1e2126;
      --btn: #3a3f47;
      --btn-press: #5a6270;
      --text: #e8e8e8;
      --y: #f2c94c;
      --x: #4a90e2;
      --b: #eb5757;
      --a: #27ae60;
    }
    * { box-sizing: border-box; -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; }
    html, body { margin: 0; padding: 0; background: #14161a; color: var(--text);
                 font-family: system-ui, sans-serif; height: 100%; }
    body { display: flex; flex-direction: column; align-items: center; padding: 12px; }
    h1 { margin: 0 0 8px 0; font-size: 1.1em; opacity: 0.7; }
    .hint { font-size: 0.85em; opacity: 0.6; margin-top: 12px; }
    .hint a { color: #8ab4f8; }

    .controller {
      background: var(--body);
      border-radius: 24px;
      padding: 16px;
      display: grid;
      grid-template-rows: auto auto;
      gap: 12px;
      box-shadow: 0 8px 24px rgba(0,0,0,0.4);
      max-width: 720px;
      width: 100%;
    }
    .shoulders { display: flex; justify-content: space-between; padding: 0 20px; }
    .shoulder-stack { display: flex; flex-direction: column; gap: 4px; align-items: center; }
    .trigger {
      width: 80px; height: 34px; border-radius: 6px 6px 2px 2px;
      background: var(--panel); color: var(--text); border: none;
      font-weight: bold; font-size: 0.85em;
    }
    .shoulder {
      width: 100px; height: 34px; border-radius: 10px 10px 4px 4px;
      background: var(--btn); color: var(--text); border: none;
      font-weight: bold; font-size: 0.9em;
    }

    .body {
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      gap: 16px;
      align-items: center;
    }
    .left-cluster, .right-cluster {
      display: flex; flex-direction: column; align-items: center; gap: 16px;
    }
    .center-cluster {
      display: flex; flex-direction: column; align-items: center; gap: 10px;
      padding: 20px 8px;
    }

    /* D-pad */
    .dpad {
      display: grid;
      grid-template-columns: 44px 44px 44px;
      grid-template-rows: 44px 44px 44px;
      gap: 2px;
    }
    .dpad-btn { background: var(--btn); color: var(--text); border: none;
                font-size: 1em; }
    .dpad-up    { grid-column: 2; grid-row: 1; border-radius: 8px 8px 0 0; }
    .dpad-left  { grid-column: 1; grid-row: 2; border-radius: 8px 0 0 8px; }
    .dpad-right { grid-column: 3; grid-row: 2; border-radius: 0 8px 8px 0; }
    .dpad-down  { grid-column: 2; grid-row: 3; border-radius: 0 0 8px 8px; }

    /* Face buttons */
    .face {
      display: grid;
      grid-template-columns: 44px 44px 44px;
      grid-template-rows: 44px 44px 44px;
      gap: 6px;
    }
    .face-btn { border: none; color: white; font-weight: bold; font-size: 1.1em;
                border-radius: 50%; width: 44px; height: 44px; }
    .face-y { grid-column: 2; grid-row: 1; background: var(--y); color: #333; }
    .face-x { grid-column: 1; grid-row: 2; background: var(--x); }
    .face-b { grid-column: 3; grid-row: 2; background: var(--b); }
    .face-a { grid-column: 2; grid-row: 3; background: var(--a); }

    /* Thumbsticks */
    .stick {
      width: 130px; height: 130px; border-radius: 50%;
      background: var(--panel);
      position: relative;
      touch-action: none;
      box-shadow: inset 0 4px 12px rgba(0,0,0,0.6);
    }
    .knob {
      width: 60px; height: 60px; border-radius: 50%;
      background: linear-gradient(145deg, #6a7280, #3a3f47);
      position: absolute; left: 35px; top: 35px;
      pointer-events: none;
      transition: transform 0.15s ease-out;
      box-shadow: 0 3px 8px rgba(0,0,0,0.5);
    }
    .stick.dragging .knob { transition: none; }

    /* Center buttons */
    .small { background: var(--btn); color: var(--text); border: none;
             padding: 6px 14px; border-radius: 12px; font-size: 0.8em; }

    /* Pressed state - applies to any button */
    .btn.pressed, button.pressed { background: var(--btn-press) !important;
                                   filter: brightness(1.25); transform: translateY(1px); }

    /* Prevent long-press context menu / callouts on mobile */
    button { touch-action: manipulation; }
  </style>
</head>
<body>
  <h1>Robot Controller</h1>

  <div class="controller">
    <div class="shoulders">
      <div class="shoulder-stack">
        <button class="btn trigger"  data-btn="lt">LT</button>
        <button class="btn shoulder" data-btn="lb">LB</button>
      </div>
      <div class="shoulder-stack">
        <button class="btn trigger"  data-btn="rt">RT</button>
        <button class="btn shoulder" data-btn="rb">RB</button>
      </div>
    </div>

    <div class="body">
      <div class="left-cluster">
        <div class="dpad">
          <button class="btn dpad-btn dpad-up"    data-btn="up">&#9650;</button>
          <button class="btn dpad-btn dpad-left"  data-btn="left">&#9668;</button>
          <button class="btn dpad-btn dpad-right" data-btn="right">&#9658;</button>
          <button class="btn dpad-btn dpad-down"  data-btn="down">&#9660;</button>
        </div>
        <div class="stick" data-stick="left"><div class="knob"></div></div>
      </div>

      <div class="center-cluster">
        <button class="btn small" data-btn="select">SELECT</button>
        <button class="btn small" data-btn="start">START</button>
      </div>

      <div class="right-cluster">
        <div class="face">
          <button class="btn face-btn face-y" data-btn="y">Y</button>
          <button class="btn face-btn face-x" data-btn="x">X</button>
          <button class="btn face-btn face-b" data-btn="b">B</button>
          <button class="btn face-btn face-a" data-btn="a">A</button>
        </div>
        <div class="stick" data-stick="right"><div class="knob"></div></div>
      </div>
    </div>
  </div>

  <div class="hint"><a href="/debug">Go to status page</a></div>

<script>
// Local controller state. Same shape the debug page produces.
let state = {
  a: false, b: false, x: false, y: false,
  lb: false, rb: false, lt: false, rt: false,
  select: false, start: false,
  up: false, down: false, left: false, right: false,
  lx: 0, ly: 0, rx: 0, ry: 0
};

// ---- Hold-to-press buttons -----------------------------------
document.querySelectorAll("[data-btn]").forEach(el => {
  const key = el.dataset.btn;
  const press = (e) => {
    e.preventDefault();
    state[key] = true;
    el.classList.add("pressed");
    // capture so if the finger slides off, we still get the pointerup
    if (e.pointerId !== undefined) el.setPointerCapture(e.pointerId);
  };
  const release = () => {
    state[key] = false;
    el.classList.remove("pressed");
  };
  el.addEventListener("pointerdown", press);
  el.addEventListener("pointerup", release);
  el.addEventListener("pointercancel", release);
  el.addEventListener("contextmenu", (e) => e.preventDefault());
});

// ---- Virtual thumbsticks -------------------------------------
document.querySelectorAll("[data-stick]").forEach(base => {
  const knob = base.querySelector(".knob");
  const side = base.dataset.stick;                // "left" or "right"
  const xKey = side === "left" ? "lx" : "rx";
  const yKey = side === "left" ? "ly" : "ry";
  let activePointer = null;

  const radius = () => (base.clientWidth - knob.clientWidth) / 2;

  const track = (clientX, clientY) => {
    const rect = base.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    let dx = clientX - cx;
    let dy = clientY - cy;
    const r = radius();
    const dist = Math.hypot(dx, dy);
    if (dist > r) { dx = dx * r / dist; dy = dy * r / dist; }
    knob.style.transform = "translate(" + dx + "px, " + dy + "px)";
    state[xKey] = dx / r;
    state[yKey] = dy / r;
  };

  const release = () => {
    activePointer = null;
    base.classList.remove("dragging");
    knob.style.transform = "translate(0px, 0px)";
    state[xKey] = 0;
    state[yKey] = 0;
  };

  base.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    activePointer = e.pointerId;
    base.setPointerCapture(e.pointerId);
    base.classList.add("dragging");
    track(e.clientX, e.clientY);
  });
  base.addEventListener("pointermove", (e) => {
    if (e.pointerId !== activePointer) return;
    track(e.clientX, e.clientY);
  });
  base.addEventListener("pointerup", (e) => {
    if (e.pointerId !== activePointer) return;
    release();
  });
  base.addEventListener("pointercancel", release);
});

// ---- WebSocket ------------------------------------------------
let ws = new WebSocket("ws://" + location.host + "/ws");
setInterval(() => {
  if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(state));
}, 33);
</script>
</body>
</html>"""

@app.route("/debug")
async def debug_index(request):
    return DEBUG_PAGE, 200, {"Content-Type": "text/html"}

@app.route("/")
async def index(request):
    return PAGE, 200, {"Content-Type": "text/html"}

@app.route("/ws")
@with_websocket
async def ws(request, ws):
    link.connected = True
    link.last_seen_ms = time.ticks_ms()
    print("Controller bridge connected.")
    try:
        while True:
            msg = await ws.receive()
            if msg is None:
                break
            try:
                data = json.loads(msg)
                tonkalib.controller.update(data)
                link.last_seen_ms = time.ticks_ms()
            except (ValueError, TypeError):
                pass  # ignore any malformed packet
    finally:
        link.connected = False
        print("Controller bridge disconnected.")


# ROBOT CONTROL LOOP
async def robot_loop():
    while True:
        now = time.ticks_ms()
        stale = time.ticks_diff(now, link.last_seen_ms) > SAFETY_TIMEOUT_MS

        if link.connected and not stale:
            # Everything is healthy: run the kids' code.
            robot.loop()
        else:
            tonkalib.led.off()
            tonkalib.robot.stop()

        await asyncio.sleep_ms(20)  # ~50 Hz


# INITALIZATION
async def main():
    connect_wifi()
    asyncio.create_task(robot_loop())
    print("Starting web server on port 80...")
    await app.start_server(port=80)


asyncio.run(main())
