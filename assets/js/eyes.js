/* Живые глаза у персонажей на обложке.
   Зрачки следят за мышкой (на телефоне — сами оглядываются),
   персонажи моргают, а голубой и чёрный иногда приоткрывают глаза.
   Если в системе включено «уменьшение движения», ничего не двигается. */
(function () {
  var svg = document.querySelector("svg.lively");
  if (!svg) return;
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  // куда смотрят персонажи, как в макете (доля от возможного сдвига)
  var restGaze = { orange: [0.9, 0.3], olive: [0.7, 0], purple: [-0.4, -0.7], blue: [0, 0.2], black: [0, 0.2] };
  var chars = [].slice.call(svg.querySelectorAll(".ch"));
  var target = null;          // точка, куда смотрят все (в координатах svg)
  var idleTimer = null;

  function pupils(ch) { return [].slice.call(ch.querySelectorAll(".pupil")); }

  function setGaze(p, fx, fy) {
    var rx = +p.getAttribute("data-rx"), ry = +p.getAttribute("data-ry");
    p.style.transform = "translate(" + (fx * rx).toFixed(1) + "px," + (fy * ry).toFixed(1) + "px)";
  }

  // Глаза в кучку: курсор прямо между глаз. Персонаж смотрит на него
  // чуть больше секунды, потом «бррр» — трясёт головой, глаза разбегаются
  // и выравниваются, и дальше смотрит прямо, пока курсор не уйдёт.
  var state = new Map();      // ch -> { mode: normal | cross | brr | straight, timer }
  function st(ch) { if (!state.has(ch)) state.set(ch, { mode: "normal" }); return state.get(ch); }

  function brrr(ch) {
    var s = st(ch);
    s.mode = "brr";
    ch.classList.add("brr");
    var ps = pupils(ch).filter(function (p) { return p.closest(".eyes").style.opacity !== "0"; });
    var mx = ps.reduce(function (a, p) { return a + +p.getAttribute("cx"); }, 0) / (ps.length || 1);
    // кадры дрожания: зрачки разлетаются в разные стороны
    var frames = [[-1, -0.5], [1, 0.4], [-0.8, 0.6], [0.9, -0.5], [-0.6, 0.3], [0.5, -0.2], [0, 0]];
    frames.forEach(function (f, i) {
      setTimeout(function () {
        ps.forEach(function (p, j) {
          var side = +p.getAttribute("cx") < mx ? -1 : 1;   // левый глаз влево, правый вправо
          setGaze(p, f[0] * side, f[1] * (j ? -1 : 1));
        });
      }, i * 70);
    });
    setTimeout(function () {
      ch.classList.remove("brr");
      var eyes = ch.querySelector(".eyes:not(.closed):not(.peek)");
      if (eyes) { eyes.classList.add("blink"); setTimeout(function () { eyes.classList.remove("blink"); }, 140); }
      s.mode = "straight";
    }, frames.length * 70 + 120);
  }

  function lookAt(ch, x, y) {
    var ps = pupils(ch), s = st(ch);
    if (s.mode === "brr") return;
    var shown = ps.filter(function (p) { return p.closest(".eyes").style.opacity !== "0"; });
    if (shown.length === 2) {
      var ax = +shown[0].getAttribute("cx"), ay = +shown[0].getAttribute("cy");
      var bx = +shown[1].getAttribute("cx"), by = +shown[1].getAttribute("cy");
      var mx = (ax + bx) / 2, my = (ay + by) / 2;
      var half = Math.abs(bx - ax) / 2;
      var near = Math.max(half * 1.3, 40);
      var dm = Math.sqrt((x - mx) * (x - mx) + (y - my) * (y - my));
      if (s.mode === "straight") {
        if (dm < near * 1.5) { shown.forEach(function (p) { setGaze(p, 0, 0); }); return; }
        s.mode = "normal";
      } else if (dm < near) {
        shown.forEach(function (p) {
          var cx = +p.getAttribute("cx");
          setGaze(p, cx < mx ? 1 : -1, Math.max(-0.6, Math.min(0.6, (y - my) / near)));
        });
        if (s.mode !== "cross") {
          s.mode = "cross";
          s.timer = setTimeout(function () { if (s.mode === "cross") brrr(ch); }, 1300);
        }
        return;
      }
    }
    if (s.mode === "cross") { clearTimeout(s.timer); }
    if (s.mode !== "straight") s.mode = "normal";
    ps.forEach(function (p) {
      var cx = +p.getAttribute("cx"), cy = +p.getAttribute("cy");
      var dx = x - cx, dy = y - cy, d = Math.sqrt(dx * dx + dy * dy) || 1;
      var k = Math.min(1, d / 150);           // близко к глазу — сдвиг меньше
      setGaze(p, (dx / d) * k, (dy / d) * k);
    });
  }

  function rest(ch) {
    var g = restGaze[ch.getAttribute("data-ch")] || [0, 0];
    pupils(ch).forEach(function (p) { setGaze(p, g[0], g[1]); });
  }

  function update() {
    chars.forEach(function (ch) { target ? lookAt(ch, target.x, target.y) : rest(ch); });
  }

  // координаты мыши -> координаты внутри svg
  function toSvg(clientX, clientY) {
    var m = svg.getScreenCTM();
    if (!m) return null;
    var pt = svg.createSVGPoint();
    pt.x = clientX; pt.y = clientY;
    return pt.matrixTransform(m.inverse());
  }

  var raf = 0;
  window.addEventListener("pointermove", function (e) {
    if (e.pointerType && e.pointerType !== "mouse") return;
    target = toSvg(e.clientX, e.clientY);
    stopIdle();
    if (!raf) raf = requestAnimationFrame(function () { raf = 0; update(); });
  }, { passive: true });
  document.addEventListener("mouseleave", function () { target = null; update(); startIdle(); });

  // без мышки: иногда оглядываются и переглядываются
  function idleStep() {
    var r = Math.random();
    if (r < 0.35) target = null;
    else if (r < 0.7) {
      var other = chars[Math.floor(Math.random() * chars.length)].querySelector(".pupil");
      target = { x: +other.getAttribute("cx"), y: +other.getAttribute("cy") };
    } else {
      target = { x: 390 + Math.random() * 1200, y: 300 + Math.random() * 500 };
    }
    update();
    idleTimer = setTimeout(idleStep, 1800 + Math.random() * 2500);
  }
  function startIdle() { if (!idleTimer) idleTimer = setTimeout(idleStep, 1500); }
  function stopIdle() { clearTimeout(idleTimer); idleTimer = null; }

  // моргание
  function blinkLoop(ch) {
    var eyes = ch.querySelector(".eyes:not(.closed):not(.peek)");
    if (!eyes) return;
    setTimeout(function blink() {
      eyes.classList.add("blink");
      setTimeout(function () { eyes.classList.remove("blink"); }, 140);
      setTimeout(blink, 2500 + Math.random() * 4500);
    }, 800 + Math.random() * 3000);
  }

  // голубой и чёрный иногда приоткрывают глаза
  function peekLoop(ch) {
    var closed = ch.querySelector(".eyes.closed"), open = ch.querySelector(".eyes.peek");
    if (!closed || !open) return;
    setTimeout(function peek() {
      closed.style.opacity = 0; open.style.opacity = 1;
      setTimeout(function () { closed.style.opacity = 1; open.style.opacity = 0; }, 1300 + Math.random() * 900);
      setTimeout(peek, 6000 + Math.random() * 7000);
    }, 3000 + Math.random() * 5000);
  }

  chars.forEach(function (ch) { blinkLoop(ch); peekLoop(ch); });
  update();
  if (!window.matchMedia || !matchMedia("(hover: hover)").matches) startIdle();
})();
