(function () {
  "use strict";
  var MAX_SIDE = 1600;
  var $ = function (id) { return document.getElementById(id); };
  var fileIn = $("lg-file"), rowsIn = $("lg-rows"), colsIn = $("lg-cols"), squareIn = $("lg-square"),
      colorIn = $("lg-color"), opacityIn = $("lg-opacity"), widthIn = $("lg-width"), labelsIn = $("lg-labels"),
      viewIn = $("lg-view"), edgeIn = $("lg-edge"), status = $("lg-status"), canvas = $("lg-canvas"),
      dlBtn = $("lg-download"), printBtn = $("lg-print"), blankBtn = $("lg-blank");
  var ctx = canvas.getContext("2d");
  var source = null;   // canvas holding the scaled photo
  var base = null;     // canvas holding the photo after the chosen view filter
  var baseKey = "";

  function clampInt(el, lo, hi) {
    var v = parseInt(el.value, 10);
    if (isNaN(v)) v = lo;
    return Math.max(lo, Math.min(hi, v));
  }

  function colName(i) {
    var s = "";
    i += 1;
    while (i > 0) { var m = (i - 1) % 26; s = String.fromCharCode(65 + m) + s; i = Math.floor((i - 1) / 26); }
    return s;
  }

  function greyOf(data, n) {
    var g = new Float32Array(n);
    for (var i = 0, p = 0; i < n; i++, p += 4) g[i] = 0.299 * data[p] + 0.587 * data[p + 1] + 0.114 * data[p + 2];
    return g;
  }

  function applyView() {
    var key = viewIn.value + ":" + edgeIn.value;
    if (base && key === baseKey) return;
    baseKey = key;
    var w = source.width, h = source.height;
    base = document.createElement("canvas");
    base.width = w; base.height = h;
    var bctx = base.getContext("2d");
    bctx.drawImage(source, 0, 0);
    var view = viewIn.value;
    if (view === "original") return;
    var img = bctx.getImageData(0, 0, w, h), d = img.data, n = w * h, i, p, v;
    var g = greyOf(d, n);
    if (view === "contrast") {
      var hist = new Uint32Array(256);
      for (i = 0; i < n; i++) hist[Math.round(g[i])]++;
      var lo = 0, hi = 255, acc = 0;
      for (i = 0; i < 256; i++) { acc += hist[i]; if (acc >= n * 0.02) { lo = i; break; } }
      acc = 0;
      for (i = 255; i >= 0; i--) { acc += hist[i]; if (acc >= n * 0.02) { hi = i; break; } }
      var range = Math.max(1, hi - lo);
      for (i = 0; i < n; i++) {
        v = (g[i] - lo) / range;                       // stretch to 0..1
        v = Math.max(0, Math.min(1, v));
        v = v < 0.5 ? 2 * v * v : 1 - 2 * (1 - v) * (1 - v); // S-curve for punchier darks and lights
        g[i] = v * 255;
      }
    } else if (view === "edges") {
      var out = new Float32Array(n), k = Number(edgeIn.value) / 25;
      for (var y = 1; y < h - 1; y++) {
        for (var x = 1; x < w - 1; x++) {
          i = y * w + x;
          var gx = -g[i - w - 1] - 2 * g[i - 1] - g[i + w - 1] + g[i - w + 1] + 2 * g[i + 1] + g[i + w + 1];
          var gy = -g[i - w - 1] - 2 * g[i - w] - g[i - w + 1] + g[i + w - 1] + 2 * g[i + w] + g[i + w + 1];
          out[i] = Math.sqrt(gx * gx + gy * gy) * k * 0.25;
        }
      }
      for (i = 0; i < n; i++) g[i] = 255 - Math.min(255, out[i]); // dark lines on white
    }
    for (i = 0, p = 0; i < n; i++, p += 4) { v = g[i]; d[p] = v; d[p + 1] = v; d[p + 2] = v; }
    bctx.putImageData(img, 0, 0);
  }

  // Grid geometry for a w x h area: returns {xs:[...], ys:[...]} line positions including edges.
  function gridLines(w, h) {
    var rows = clampInt(rowsIn, 1, 40), cols, cw, ch, xs = [], ys = [], i;
    ch = h / rows;
    if (squareIn.checked) {
      cw = ch;
      cols = Math.max(1, Math.round(w / cw));
      cw = w / cols;               // stretch slightly so the columns fit the width exactly
      colsIn.value = cols;
    } else {
      cols = clampInt(colsIn, 1, 40);
      cw = w / cols;
    }
    for (i = 0; i <= cols; i++) xs.push(i * cw);
    for (i = 0; i <= rows; i++) ys.push(i * ch);
    return { xs: xs, ys: ys };
  }

  function drawGrid(c, w, h, color, alpha, lineW, labels) {
    var gl = gridLines(w, h), i;
    c.save();
    c.globalAlpha = alpha;
    c.strokeStyle = color;
    c.lineWidth = lineW;
    c.beginPath();
    for (i = 0; i < gl.xs.length; i++) { var x = Math.min(w - lineW / 2, Math.max(lineW / 2, gl.xs[i])); c.moveTo(x, 0); c.lineTo(x, h); }
    for (i = 0; i < gl.ys.length; i++) { var y = Math.min(h - lineW / 2, Math.max(lineW / 2, gl.ys[i])); c.moveTo(0, y); c.lineTo(w, y); }
    c.stroke();
    if (labels) {
      var fs = Math.max(12, Math.round(Math.min(w, h) / 40));
      c.font = "700 " + fs + "px system-ui, sans-serif";
      c.textBaseline = "top";
      c.fillStyle = color;
      for (i = 0; i < gl.xs.length - 1; i++) c.fillText(colName(i), gl.xs[i] + lineW + 4, lineW + 4);
      for (i = 0; i < gl.ys.length - 1; i++) {
        // the top-left cell already has its column letter, so row 1's number sits under it
        c.fillText(String(i + 1), lineW + 4, gl.ys[i] + lineW + 4 + (i === 0 ? fs + 2 : 0));
      }
    }
    c.restore();
  }

  function placeholder() {
    canvas.width = 800; canvas.height = 600;
    ctx.fillStyle = "#f2efe9";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    drawGrid(ctx, canvas.width, canvas.height, colorIn.value, Number(opacityIn.value) / 100,
      Number(widthIn.value), labelsIn.checked);
  }

  function render() {
    if (!source) { placeholder(); return; }
    applyView();
    canvas.width = source.width;
    canvas.height = source.height;
    ctx.drawImage(base, 0, 0);
    var scale = Math.max(1, source.width / 800);
    drawGrid(ctx, canvas.width, canvas.height, colorIn.value, Number(opacityIn.value) / 100,
      Number(widthIn.value) * scale, labelsIn.checked);
  }

  function loadFile(file) {
    if (!file) return;
    if (!/^image\//.test(file.type) && file.type !== "") { status.textContent = "That file doesn't look like an image."; return; }
    var url = URL.createObjectURL(file);
    var im = new Image();
    im.onload = function () {
      var s = Math.min(1, MAX_SIDE / Math.max(im.naturalWidth, im.naturalHeight));
      source = document.createElement("canvas");
      source.width = Math.max(1, Math.round(im.naturalWidth * s));
      source.height = Math.max(1, Math.round(im.naturalHeight * s));
      source.getContext("2d").drawImage(im, 0, 0, source.width, source.height);
      URL.revokeObjectURL(url);
      base = null; baseKey = "";
      render();
      dlBtn.disabled = false; printBtn.disabled = false;
      status.textContent = "Showing " + file.name + ". Change the grid or view below; nothing is uploaded.";
    };
    im.onerror = function () {
      URL.revokeObjectURL(url);
      status.textContent = "This browser couldn't open that image. Try a JPEG or PNG.";
    };
    im.src = url;
  }

  function download() {
    if (!source) return;
    canvas.toBlob(function (blob) {
      if (!blob) { status.textContent = "Sorry, this browser couldn't save the image."; return; }
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "drawing-grid.png";
      document.body.appendChild(a);
      a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    }, "image/png");
  }

  function printDataUrl(dataUrl) {
    var area = $("print-area");
    if (!area) {
      area = document.createElement("div");
      area.id = "print-area";
      document.body.appendChild(area);
    }
    area.innerHTML = "";
    var im = new Image();
    im.alt = "";
    im.onload = function () {
      document.body.classList.add("printing");
      window.print();
      setTimeout(function () { document.body.classList.remove("printing"); }, 500);
    };
    area.appendChild(im);
    im.src = dataUrl;
  }

  function printBlank() {
    // Same proportions as the photo (or A4 portrait if none), white paper, black grid.
    var w = 1240, h = source ? Math.round(1240 * source.height / source.width) : 1754;
    var c = document.createElement("canvas");
    c.width = w; c.height = h;
    var cx = c.getContext("2d");
    cx.fillStyle = "#fff";
    cx.fillRect(0, 0, w, h);
    drawGrid(cx, w, h, "#000000", 0.55, 2, labelsIn.checked);
    printDataUrl(c.toDataURL("image/png"));
  }

  fileIn.addEventListener("change", function () { loadFile(fileIn.files && fileIn.files[0]); });
  // Typing a column count switches off square cells; registered first so it runs before render().
  colsIn.addEventListener("input", function () { squareIn.checked = false; });
  [rowsIn, colsIn, squareIn, colorIn, opacityIn, widthIn, labelsIn, viewIn, edgeIn].forEach(function (el) {
    el.addEventListener("input", render);
    el.addEventListener("change", render);
  });
  dlBtn.addEventListener("click", download);
  printBtn.addEventListener("click", function () { if (source) printDataUrl(canvas.toDataURL("image/png")); });
  blankBtn.addEventListener("click", printBlank);

  render(); // placeholder grid before a photo is chosen
})();
