(function () {
  "use strict";
  var MAX_SECONDS = 60, MAX_FILE_MB = 50;
  var $ = function (id) { return document.getElementById(id); };
  var recBtn = $("bs-rec"), stopBtn = $("bs-stop"), fileIn = $("bs-file"), status = $("bs-status"),
      revBtn = $("bs-play-rev"), fwdBtn = $("bs-play-fwd"), haltBtn = $("bs-halt"), dlBtn = $("bs-dl");
  var AC = window.AudioContext || window.webkitAudioContext;
  var actx = null, forward = null, reversed = null, playing = null;
  var recorder = null, stream = null, chunks = [], timer = null, startedAt = 0;

  function say(t) { status.textContent = t; }

  function ctx() {
    if (!actx) actx = new AC();
    if (actx.state === "suspended" && actx.resume) actx.resume();
    return actx;
  }

  function setReady(ok) {
    revBtn.disabled = fwdBtn.disabled = dlBtn.disabled = !ok;
  }

  function reverseBuffer(buf) {
    var c = ctx(), out = c.createBuffer(buf.numberOfChannels, buf.length, buf.sampleRate);
    for (var ch = 0; ch < buf.numberOfChannels; ch++) {
      var src = buf.getChannelData(ch), dst = out.getChannelData(ch), n = src.length;
      for (var i = 0; i < n; i++) dst[i] = src[n - 1 - i];
    }
    return out;
  }

  function decode(arrayBuffer, label) {
    say("Reading " + label + "...");
    setReady(false);
    var c = ctx();
    var done = function (buf) {
      forward = buf;
      reversed = reverseBuffer(buf);
      setReady(true);
      say("Ready: " + label + " (" + buf.duration.toFixed(1) + " seconds). Press Play reversed.");
    };
    var fail = function () { say("This browser couldn't read that audio. Try a different file or record again."); };
    // Older Safari only supports the callback form of decodeAudioData.
    try {
      var p = c.decodeAudioData(arrayBuffer, done, fail);
      if (p && p.catch) p.catch(function () {});
    } catch (e) { fail(); }
  }

  function stopPlayback() {
    if (playing) { try { playing.stop(); } catch (e) {} playing = null; }
    haltBtn.disabled = true;
  }

  function play(buf) {
    if (!buf) return;
    stopPlayback();
    var c = ctx(), node = c.createBufferSource();
    node.buffer = buf;
    node.connect(c.destination);
    node.onended = function () { if (playing === node) { playing = null; haltBtn.disabled = true; } };
    node.start(0);
    playing = node;
    haltBtn.disabled = false;
  }

  function stopRecording() {
    if (timer) { clearInterval(timer); timer = null; }
    if (recorder && recorder.state !== "inactive") recorder.stop();
  }

  function startRecording() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.MediaRecorder) {
      say("This browser can't record here. You can still choose an audio file instead.");
      return;
    }
    stopPlayback();
    ctx(); // create the audio context during the tap so playback is allowed later
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (s) {
      stream = s;
      chunks = [];
      recorder = new MediaRecorder(s);
      recorder.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
      recorder.onstop = function () {
        if (stream) { stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; }
        recBtn.disabled = false; stopBtn.disabled = true;
        var blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
        chunks = [];
        if (!blob.size) { say("Nothing was recorded. Check the microphone and try again."); return; }
        blob.arrayBuffer ? blob.arrayBuffer().then(function (ab) { decode(ab, "your recording"); })
          : readBlob(blob, "your recording");
      };
      recorder.start();
      startedAt = Date.now();
      recBtn.disabled = true; stopBtn.disabled = false;
      say("Recording... 0 s (stops by itself at " + MAX_SECONDS + " s)");
      timer = setInterval(function () {
        var secs = Math.floor((Date.now() - startedAt) / 1000);
        if (secs >= MAX_SECONDS) { stopRecording(); return; }
        say("Recording... " + secs + " s (stops by itself at " + MAX_SECONDS + " s)");
      }, 250);
    }).catch(function () {
      say("Microphone access was blocked or no microphone was found. You can allow it in the browser's site settings, or choose an audio file instead.");
    });
  }

  function readBlob(blob, label) {
    var fr = new FileReader();
    fr.onload = function () { decode(fr.result, label); };
    fr.onerror = function () { say("Couldn't read that file."); };
    fr.readAsArrayBuffer(blob);
  }

  // 16-bit PCM WAV from an AudioBuffer
  function toWav(buf) {
    var chs = buf.numberOfChannels, rate = buf.sampleRate, n = buf.length;
    var dataLen = n * chs * 2, ab = new ArrayBuffer(44 + dataLen), v = new DataView(ab), o = 0;
    function str(s) { for (var i = 0; i < s.length; i++) v.setUint8(o++, s.charCodeAt(i)); }
    function u32(x) { v.setUint32(o, x, true); o += 4; }
    function u16(x) { v.setUint16(o, x, true); o += 2; }
    str("RIFF"); u32(36 + dataLen); str("WAVE");
    str("fmt "); u32(16); u16(1); u16(chs); u32(rate); u32(rate * chs * 2); u16(chs * 2); u16(16);
    str("data"); u32(dataLen);
    var data = [];
    for (var ch = 0; ch < chs; ch++) data.push(buf.getChannelData(ch));
    for (var i = 0; i < n; i++) {
      for (ch = 0; ch < chs; ch++) {
        var s = Math.max(-1, Math.min(1, data[ch][i]));
        v.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
        o += 2;
      }
    }
    return new Blob([ab], { type: "audio/wav" });
  }

  function download() {
    if (!reversed) return;
    var a = document.createElement("a");
    a.href = URL.createObjectURL(toWav(reversed));
    a.download = "reversed.wav";
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }

  if (!AC) {
    say("This browser doesn't support the Web Audio API, so it can't reverse audio. Try a current version of Chrome, Firefox, Safari or Edge.");
    recBtn.disabled = true; fileIn.disabled = true;
    return;
  }

  recBtn.addEventListener("click", startRecording);
  stopBtn.addEventListener("click", stopRecording);
  fileIn.addEventListener("change", function () {
    var f = fileIn.files && fileIn.files[0];
    if (!f) return;
    if (f.size > MAX_FILE_MB * 1024 * 1024) { say("That file is over " + MAX_FILE_MB + " MB. Try a shorter clip."); return; }
    stopPlayback();
    readBlob(f, f.name);
  });
  revBtn.addEventListener("click", function () { play(reversed); });
  fwdBtn.addEventListener("click", function () { play(forward); });
  haltBtn.addEventListener("click", stopPlayback);
  dlBtn.addEventListener("click", download);
})();
