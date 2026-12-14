(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var script = $("cue-script"), wpmIn = $("cue-wpm"), wpmOut = $("cue-wpm-out"), brackets = $("cue-brackets"),
      wordsOut = $("cue-words"), timeOut = $("cue-time"), charsOut = $("cue-chars"), targets = $("cue-targets"),
      mirror = $("cue-mirror"), size = $("cue-size"), preview = $("cue-preview");
  var TARGETS = [[30, "30 seconds"], [60, "1 minute"], [180, "3 minutes"], [300, "5 minutes"]];
  var WORD = /[0-9A-Za-zÀ-ɏͰ-ϿЀ-ӿ֐-׿؀-ۿऀ-ॿ぀-ヿ一-鿿가-힯]/;

  function countWords(text) {
    if (brackets.checked) text = text.replace(/\[[^\]]*\]/g, " ");
    var parts = text.split(/\s+/), n = 0;
    for (var i = 0; i < parts.length; i++) if (WORD.test(parts[i])) n++;
    return n;
  }

  function fmt(seconds) {
    seconds = Math.round(seconds);
    var m = Math.floor(seconds / 60), s = seconds % 60;
    return m + ":" + (s < 10 ? "0" : "") + s;
  }

  function update() {
    var text = script.value, wpm = Number(wpmIn.value) || 150, words = countWords(text);
    wpmOut.textContent = wpm;
    wordsOut.textContent = words.toLocaleString();
    charsOut.textContent = text.length.toLocaleString();
    timeOut.textContent = fmt(words / wpm * 60);
    var rows = "";
    for (var i = 0; i < TARGETS.length; i++) {
      var need = Math.round(wpm * TARGETS[i][0] / 60), diff = words - need, note;
      if (!words) note = "";
      else if (Math.abs(diff) <= Math.max(3, need * 0.05)) note = "About right";
      else if (diff > 0) note = "Cut about " + diff.toLocaleString() + " words";
      else note = "Add about " + (-diff).toLocaleString() + " words";
      rows += "<tr><th scope=\"row\">" + TARGETS[i][1] + "</th><td>" + need.toLocaleString() + "</td><td>" + note + "</td></tr>";
    }
    targets.innerHTML = rows; // only numbers and fixed text, never the script itself
    preview.textContent = text.trim() ? text : "Your script will show here.";
  }

  function look() {
    preview.classList.toggle("mirror", mirror.checked);
    preview.style.fontSize = size.value + "px";
  }

  script.addEventListener("input", update);
  wpmIn.addEventListener("input", update);
  brackets.addEventListener("change", update);
  mirror.addEventListener("change", look);
  size.addEventListener("input", look);
  update();
  look();
})();
