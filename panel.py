# panel.py
import time
from flask import Blueprint, request, render_template_string, session, redirect, url_for

import engine

ADMIN_PASSWORD = "saif8271"

admin_bp = Blueprint("admin_bp", __name__)
_set_fixed_callback = None  # bot.py se link hoga


def init_panel(set_fixed_callback):
    global _set_fixed_callback
    _set_fixed_callback = set_fixed_callback


# ---------- LOGIN PAGE ----------

LOGIN_TEMPLATE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Fun Control Panel – Login</title>
  <style>
    body {background:#020617;font-family:Arial,sans-serif;color:#f1f5f9;
          display:flex;align-items:center;justify-content:center;
          min-height:100vh;margin:0;}
    .box{background:#0f172a;width:340px;padding:24px;border-radius:18px;
         box-shadow:0 0 25px rgba(0,0,0,0.4);}
    h1{text-align:center;font-size:20px;margin-bottom:10px;}
    label{display:block;margin-top:12px;font-size:14px;}
    input{width:100%;margin-top:4px;padding:8px;border-radius:10px;
          border:1px solid #1e293b;background:#020617;color:#e2e8f0;
          font-size:14px;}
    button{margin-top:16px;width:100%;padding:10px;
           background:linear-gradient(135deg,#22c55e,#0ea5e9);
           border:none;border-radius:999px;color:#0f172a;font-size:15px;
           font-weight:600;cursor:pointer;}
    .msg{margin-top:10px;font-size:13px;text-align:center;}
    .error{color:#f87171;}
  </style>
</head>
<body>
  <div class="box">
    <h1>Fun Control Panel</h1>
    <p style="font-size:13px;text-align:center;">Owner login only.</p>
    <form method="post">
      <label>Password
        <input type="password" name="password" placeholder="Admin password">
      </label>
      <button type="submit">Login</button>
      {% if message %}
        <div class="msg error">{{ message }}</div>
      {% endif %}
    </form>
  </div>
</body>
</html>
"""


# ---------- DASHBOARD PAGE (screenshot style) ----------

DASH_TEMPLATE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Fun Control Panel</title>
  <style>
    body{background:#020617;font-family:Arial,sans-serif;color:#e5e7eb;
         margin:0;padding:20px;}
    .container{max-width:900px;margin:0 auto;}
    .card{background:#0f172a;border-radius:18px;padding:18px 20px;
          margin-bottom:16px;box-shadow:0 0 25px rgba(0,0,0,0.4);}
    h1{font-size:22px;text-align:center;margin:8px 0 4px;}
    .subtitle{font-size:13px;text-align:center;color:#94a3b8;margin-bottom:12px;}
    label{font-size:13px;display:block;margin-top:10px;}
    select,input[type="text"]{
      width:100%;margin-top:4px;padding:7px;border-radius:10px;
      border:1px solid #1e293b;background:#020617;color:#e5e7eb;font-size:13px;
    }
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));
          gap:12px;}
    .game-box{background:#020617;border-radius:14px;padding:10px 12px;
              border:1px solid #1e293b;}
    .game-title{font-size:14px;margin-bottom:6px;color:#e5e7eb;}
    button{margin-top:14px;padding:10px 16px;
           background:linear-gradient(135deg,#22c55e,#0ea5e9);
           border:none;border-radius:999px;color:#020617;font-size:14px;
           font-weight:600;cursor:pointer;}
    .top-row{display:flex;justify-content:space-between;align-items:center;}
    .logout{background:transparent;border-radius:999px;border:1px solid #f97316;
            color:#f97316;padding:6px 12px;font-size:12px;cursor:pointer;}
    .msg{margin-top:10px;font-size:13px;}
    .ok{color:#4ade80;}
    .error{color:#f87171;}
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <div class="top-row">
        <div>
          <h1>Fun Control Panel</h1>
          <div class="subtitle">
            Fixed values sirf <b>next round / next command</b> ke liye lagte hain,<br>
            uske baad system automatically random ho jata hai.
          </div>
        </div>
        <form method="post" style="margin:0;">
          <input type="hidden" name="action" value="logout">
          <button class="logout" type="submit">Logout</button>
        </form>
      </div>
    </div>

    <form method="post">
      <input type="hidden" name="action" value="save">

      <div class="card">
        <h2 style="font-size:16px;margin:0 0 6px;">🎯 Target</h2>
        <label>
          Apply to:
          <select name="target">
            <option value="auto" {% if target == 'auto' %}selected{% endif %}>
              Auto 60-sec round
            </option>
            <option value="single" {% if target == 'single' %}selected{% endif %}>
              Single commands (/wingo, /k3, /dice, /footballfiesta, /basketball ...)
            </option>
          </select>
        </label>
        <p class="subtitle" style="margin-top:6px;">
          Auto = next combined 60-sec result message.<br>
          Single = sirf manual commands ke liye.
        </p>
      </div>

      <div class="card">
        <h2 style="font-size:16px;margin:0 0 8px;">🎮 Games – Fixed value selector</h2>
        <div class="grid">
          <!-- WINGO -->
          <div class="game-box">
            <div class="game-title">🎨 Wingo</div>
            <label>Number (0–9)</label>
            <select name="WINGO">
              <option value="">(no change)</option>
              {% for n in range(0,10) %}
                <option value="{{n}}">{{n}}</option>
              {% endfor %}
            </select>
          </div>

          <!-- K3 -->
          <div class="game-box">
            <div class="game-title">🎲 K3 (sum 3–18)</div>
            <label>Total (empty = no change)</label>
            <select name="K3">
              <option value="">(no change)</option>
              {% for n in range(3,19) %}
                <option value="{{n}}">{{n}}</option>
              {% endfor %}
            </select>
          </div>

          <!-- DRAGON TIGER -->
          <div class="game-box">
            <div class="game-title">🐉 Dragon vs Tiger</div>
            <label>Result</label>
            <select name="DRAGONTIGER">
              <option value="">(no change)</option>
              <option value="DRAGON 🐉">DRAGON 🐉</option>
              <option value="TIGER 🐯">TIGER 🐯</option>
              <option value="TIE ⚖️">TIE ⚖️</option>
            </select>
          </div>

          <!-- BRAWL PIRATES -->
          <div class="game-box">
            <div class="game-title">🏴‍☠️ Brawl Pirates</div>
            <label>Result</label>
            <select name="BRAWLPIRATES">
              <option value="">(no change)</option>
              <option value="TREASURE 💰">TREASURE 💰</option>
              <option value="COMBO ⚔️">COMBO ⚔️</option>
              <option value="SKULL ☠️">SKULL ☠️</option>
            </select>
          </div>

          <!-- 5D -->
          <div class="game-box">
            <div class="game-title">🔢 5D</div>
            <label>Exact 5-digit (e.g. 54823)</label>
            <input type="text" name="FIVED" maxlength="5" placeholder="empty = no change">
          </div>

          <!-- COLOR GAME -->
          <div class="game-box">
            <div class="game-title">🎨 Color Game</div>
            <label>Color</label>
            <select name="COLORGAME">
              <option value="">(no change)</option>
              <option value="💚 GREEN">💚 GREEN</option>
              <option value="♥️ RED">♥️ RED</option>
              <option value="💙 BLUE">💙 BLUE</option>
            </select>
          </div>

          <!-- FOOTBALL -->
          <div class="game-box">
            <div class="game-title">⚽ Football</div>
            <label>Result</label>
            <select name="FOOTBALL">
              <option value="">(no change)</option>
              <option value="⚽ GOAL">⚽ GOAL</option>
              <option value="❌ MISS">❌ MISS</option>
            </select>
          </div>

          <!-- DICE -->
          <div class="game-box">
            <div class="game-title">🎲 Dice (1–6)</div>
            <label>Face value</label>
            <select name="DICE">
              <option value="">(no change)</option>
              {% for n in range(1,7) %}
                <option value="{{n}}">{{n}}</option>
              {% endfor %}
            </select>
          </div>

          <!-- COINFLIP -->
          <div class="game-box">
            <div class="game-title">🪙 Coin Flip</div>
            <label>Side</label>
            <select name="COINFLIP">
              <option value="">(no change)</option>
              <option value="HEADS 🪙">HEADS 🪙</option>
              <option value="TAILS 🪙">TAILS 🪙</option>
            </select>
          </div>

          <!-- BASKETBALL -->
          <div class="game-box">
            <div class="game-title">🏀 Basketball</div>
            <label>Result</label>
            <select name="BASKETBALL">
              <option value="">(no change)</option>
              <option value="🏀 GOAL">🏀 GOAL</option>
              <option value="❌ MISS">❌ MISS</option>
            </select>
          </div>
        </div>
      </div>

      <div class="card">
        <button type="submit">Save</button>
        {% if message %}
          <div class="msg {{ 'error' if error else 'ok' }}">{{ message }}</div>
        {% endif %}
      </div>
    </form>
  </div>
</body>
</html>
"""


@admin_bp.route("/saif786panel", methods=["GET", "POST"])
def control_panel():
    global _set_fixed_callback

    if _set_fixed_callback is None:
        return "Panel not linked to bot.", 500

    # logout
    if request.method == "POST" and request.form.get("action") == "logout":
        session.clear()
        return redirect(url_for("admin_bp.control_panel"))

    # login
    if not session.get("logged_in", False):
        message = ""
        if request.method == "POST":
            pw = request.form.get("password", "")
            if pw == ADMIN_PASSWORD:
                session["logged_in"] = True
                session["login_ts"] = time.time()
                return redirect(url_for("admin_bp.control_panel"))
            else:
                message = "❌ Wrong password"
        return render_template_string(LOGIN_TEMPLATE, message=message)

    # 24h session expiry
    if time.time() - session.get("login_ts", 0) > 24 * 3600:
        session.clear()
        return render_template_string(
            LOGIN_TEMPLATE, message="Session expired. Please login again."
        )

    message = ""
    error = False
    target = "auto"

    if request.method == "POST" and request.form.get("action") == "save":
        target = request.form.get("target", "auto")
        overrides = {}

        def add_k3(val: str):
            if not val:
                return
            try:
                t = int(val)
                overrides["K3"] = engine.k3_result_from_total(t)
            except ValueError:
                pass

        def add_dice(val: str):
            if not val:
                return
            try:
                d = int(val)
                overrides["DICE"] = engine.dice_result_from_value(d)
            except ValueError:
                pass

        # WINGO
        w_val = request.form.get("WINGO", "")
        if w_val != "":
            try:
                num = int(w_val)
                overrides["WINGO"] = engine.wingo_result_from_number(num)
            except ValueError:
                pass

        # K3
        add_k3(request.form.get("K3", ""))

        # DRAGON TIGER
        dt = request.form.get("DRAGONTIGER", "")
        if dt:
            overrides["DRAGONTIGER"] = dt

        # BRAWL PIRATES
        bp = request.form.get("BRAWLPIRATES", "")
        if bp:
            overrides["BRAWLPIRATES"] = bp

        # 5D
        fived = request.form.get("FIVED", "").strip()
        if fived:
            overrides["FIVED"] = fived

        # COLOR GAME
        cg = request.form.get("COLORGAME", "")
        if cg:
            overrides["COLORGAME"] = cg

        # FOOTBALL
        fb = request.form.get("FOOTBALL", "")
        if fb:
            overrides["FOOTBALL"] = fb

        # DICE
        add_dice(request.form.get("DICE", ""))

        # COINFLIP
        cf = request.form.get("COINFLIP", "")
        if cf:
            overrides["COINFLIP"] = cf

        # BASKETBALL
        bb = request.form.get("BASKETBALL", "")
        if bb:
            overrides["BASKETBALL"] = bb

        try:
            _set_fixed_callback(target, overrides)
            if overrides:
                if target == "auto":
                    message = "✔ Next AUTO 60-sec round fixed successfully."
                else:
                    message = "✔ Next SINGLE commands fixed successfully."
            else:
                message = "✔ No values selected. System random hi rahega."
        except Exception as exc:
            message = f"❌ Error: {exc}"
            error = True

    return render_template_string(
        DASH_TEMPLATE,
        message=message,
        error=error,
        target=target,
    )
