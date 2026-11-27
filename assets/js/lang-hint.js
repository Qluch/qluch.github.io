/* Подсказка на русских страницах: если браузер на испанском, каталанском
   или английском, сверху появляется плашка со ссылкой на версию на этом языке.
   Никого никуда не перекидывает. Закрыли или перешли — больше не показывается. */
(function () {
  var me = document.currentScript;
  if (!me || document.documentElement.lang !== "ru") return;

  var KEY = "qluch-lang-hint";
  try { if (localStorage.getItem(KEY)) return; } catch (e) { /* без памяти — просто покажем */ }

  var langs = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""])
    .map(function (l) { return String(l).toLowerCase().split("-")[0]; });
  // если среди языков браузера есть языки нашей основной аудитории — подсказка не нужна
  var ours = ["ru", "uk", "be", "kk", "ky", "uz", "tg", "hy", "ka", "az", "ro", "tk"];
  if (langs.some(function (l) { return ours.indexOf(l) !== -1; })) return;

  var texts = {
    es: ["Esta web también está disponible en español", "Ver en español →", "Cerrar"],
    ca: ["Aquest web també està disponible en català", "Veure-ho en català →", "Tanca"],
    en: ["This website is also available in English", "View in English →", "Close"]
  };
  var code = langs[0];
  if (!texts[code]) return;
  var href = me.getAttribute("data-" + code);
  if (!href) return;

  function remember() { try { localStorage.setItem(KEY, "1"); } catch (e) {} }

  var t = texts[code];
  var bar = document.createElement("div");
  bar.className = "lang-hint";
  bar.setAttribute("lang", code);
  bar.innerHTML = '<div class="wrap"><span>' + t[0] + '</span> <a href="' + href + '" hreflang="' + code + '">' + t[1] +
    '</a><button type="button" aria-label="' + t[2] + '">✕</button></div>';
  bar.querySelector("a").addEventListener("click", remember);
  bar.querySelector("button").addEventListener("click", function () { remember(); bar.remove(); });

  var header = document.querySelector(".site-header");
  if (header && header.parentNode) header.parentNode.insertBefore(bar, header.nextSibling);
})();
