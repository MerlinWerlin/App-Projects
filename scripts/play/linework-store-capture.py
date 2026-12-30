"""Store screenshots of the live Linework Android build on a disposable emulator.

Drives the app only as a person could: its own links, buttons, the Android photo
picker and the in-app 14-day trial. App storage is never written. Every shot runs
from a fresh app start and fails on its own, so one failure cannot lose the rest.
"""
import argparse
import glob
import io
import json
import os
import re
import shutil
import subprocess
import time
import traceback
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

PACKAGE = 'com.jared797.linework'
SIZE = (1080, 1920)
WAKE = (540, 620)  # empty middle of the trace screen; a tap there only wakes the controls

args = None
device = None
trial_active = False
guide_done = False
results = []


def adb(*command, timeout=40, check=True):
    done = subprocess.run(['adb', *command], capture_output=True, timeout=timeout)
    if check and done.returncode:
        raise RuntimeError(f'adb {command[:4]}: {done.stderr.decode(errors="replace")[-400:]}')
    return done.stdout


def soft(*command):
    """A device tweak that is nice to have on this Android version."""
    try:
        text = adb(*command, check=False).decode(errors='replace').strip()
    except Exception as error:
        text = repr(error)
    with (args.out / 'device-log.txt').open('a') as log:
        log.write(f'{" ".join(command)} -> {text[-300:]}\n')
    return text


def tap(x, y):
    adb('shell', 'input', 'tap', str(x), str(y))


def swipe(up=True):
    start, end = (1450, 750) if up else (650, 1500)
    adb('shell', 'input', 'swipe', '540', str(start), '540', str(end), '400')
    time.sleep(0.6)


def nodes():
    return list(ET.fromstring(device.dump_hierarchy().encode('utf-8')).iter('node'))


def label(node):
    return node.get('content-desc') or node.get('text') or ''


def centre(node):
    b = [int(n) for n in re.findall(r'\d+', node.get('bounds', ''))]
    if len(b) != 4 or b[2] <= b[0] or b[3] <= b[1]:
        return None
    return (b[0] + b[2]) // 2, (b[1] + b[3]) // 2


def find(pattern, seconds=30, press=False, enabled=False, scroll=None, wake=False):
    """Wait for a label. enabled: only an enabled, clickable control counts."""
    deadline = time.monotonic() + seconds
    while True:
        if wake:
            tap(*WAKE)
        for node in nodes():
            at = centre(node)
            if not at or not re.search(pattern, label(node)):
                continue
            if enabled and (node.get('clickable') != 'true' or node.get('enabled') == 'false'):
                continue
            if press:
                if node.get('enabled') == 'false':
                    continue
                if wake:
                    tap(*WAKE)
                tap(*at)
                time.sleep(0.8)
            return label(node)
        if time.monotonic() > deadline:
            raise AssertionError('Not on screen: ' + pattern)
        if scroll:
            swipe(up=scroll == 'up')
        time.sleep(0.5)


def screen():
    image = Image.open(io.BytesIO(adb('exec-out', 'screencap', '-p')))
    image.load()
    return image


def settle(seconds=15):
    """Wait until two frames in a row match, or the time is up."""
    deadline = time.monotonic() + seconds
    last = screen().tobytes()
    while time.monotonic() < deadline:
        time.sleep(0.9)
        now = screen().tobytes()
        if now == last:
            return
        last = now


def save(name, folder='.'):
    image = screen()
    if image.size != SIZE:
        raise AssertionError(f'{name} is {image.size}, expected {SIZE}')
    target = args.out / folder
    target.mkdir(parents=True, exist_ok=True)
    image.convert('RGB').save(target / f'{name}.png')
    return image


def status_bar():
    demo = ('shell', 'am', 'broadcast', '-a', 'com.android.systemui.demo', '-e', 'command')
    soft(*demo, 'enter')
    soft(*demo, 'clock', '-e', 'hhmm', '1000')
    soft(*demo, 'battery', '-e', 'level', '100', '-e', 'plugged', 'false')
    soft(*demo, 'network', '-e', 'wifi', 'show', '-e', 'level', '4', '-e', 'fully', 'true')
    soft(*demo, 'network', '-e', 'mobile', 'hide')
    soft(*demo, 'notifications', '-e', 'visible', 'false')


def fresh(path=None):
    global guide_done
    adb('shell', 'am', 'force-stop', PACKAGE)
    adb('shell', 'am', 'start', '-W', '-n', PACKAGE + '/.MainActivity')
    # Home must render first: an earlier link can be replaced by app start-up.
    if not guide_done:
        # The setup guide opens over Home on the first start only, just after Home draws.
        find(r'^Skip the setup guide$', 90, press=True)
        guide_done = True
    find(r'^Trace a photo$', 60)
    if path:
        adb('shell', 'am', 'start', '-W', '-a', 'android.intent.action.VIEW',
            '-d', 'linework://' + path, PACKAGE)
        time.sleep(1.5)


def shot(name, action, required=True):
    try:
        action(name)
        entry = {'name': name, 'ok': True}
    except Exception as error:
        entry = {'name': name, 'ok': False, 'error': str(error)[-600:]}
        traceback.print_exc()
        debug = args.out / 'debug'
        debug.mkdir(exist_ok=True)
        try:
            (debug / f'{name}.png').write_bytes(adb('exec-out', 'screencap', '-p'))
            (debug / f'{name}.xml').write_text(device.dump_hierarchy(), encoding='utf-8')
        except Exception:
            pass
    entry.update(required=required, trial_active=trial_active)
    results.append(entry)
    print(json.dumps(entry), flush=True)
    (args.out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')


# ---- Ordinary screens

def first_run(name):
    fresh()
    settle()
    save(name)


def trial(name):
    global trial_active
    for attempt in range(2):
        fresh('plus')
        try:
            find(r'^Start free trial$', 45, press=True, enabled=True, scroll='up')
        except AssertionError:
            if attempt == 0:
                raise
        try:
            find(r'^Free trial: 14 days left$', 40, scroll='down')
            trial_active = True
            return
        except AssertionError:
            if attempt:
                raise


def page(path, wait_for):
    def action(name):
        fresh(path)
        find(wait_for, 45)
        settle()
        save(name)
    return action


def lightbox(name):
    # Only open a Plus template once the trial is running.
    fresh('lightbox?template=' + ('owl' if trial_active else 'cat-sitting'))
    find(r' template on lightbox$', 45)
    deadline = time.monotonic() + 25
    while any('Turn screen brightness up' in label(n) for n in nodes()):
        if time.monotonic() > deadline:
            break
        time.sleep(1)
    settle()
    save(name)


def seed_photo():
    adb('push', str(args.photo), '/sdcard/Pictures/still-life.jpg')
    adb('shell', 'am', 'broadcast', '-a', 'android.intent.action.MEDIA_SCANNER_SCAN_FILE',
        '-d', 'file:///sdcard/Pictures/still-life.jpg')
    for _ in range(20):
        if b'still-life.jpg' in adb('shell', 'content', 'query', '--uri',
                                    'content://media/external/images/media',
                                    '--projection', '_id:_display_name'):
            return
        time.sleep(0.5)
    raise AssertionError('The test picture did not reach the gallery')


def pick_photo():
    fresh()
    find(r'^Trace a photo$', press=True)
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        for node in nodes():
            owner = node.get('package', '')
            thumbnail = (node.get('resource-id', '').endswith('/icon_thumbnail')
                         or label(node).startswith('Photo taken on '))
            at = centre(node)
            if at and thumbnail and ('providers.media' in owner or 'photopicker' in owner):
                tap(*at)
                find(r'^Image preview$', 45)
                return
        time.sleep(0.8)
    raise AssertionError('The picture was not offered by the Android photo picker')


def make_outline():
    pick_photo()
    find(r'^Outline$', press=True, enabled=True, scroll='up')
    find(r'^Outline preview$', 60)
    # The button stays disabled until the full-quality outline is finished.
    find(r'^Start tracing$', 150, enabled=True)
    time.sleep(2)


def outline(name):
    make_outline()
    settle()
    save(name + '-controls')
    swipe(up=False)
    swipe(up=False)
    settle()
    save(name)


# ---- Camera screens (the emulator's virtual room, not a real desk)

def camera_frame(name, folder='.', controls=True):
    if controls:
        tap(*WAKE)
        time.sleep(0.5)
    image = save(name, folder)
    pixels = image.convert('L').resize((108, 192)).tobytes()
    dark = sum(value < 12 for value in pixels) / len(pixels)
    if dark > 0.7:
        raise AssertionError(f'{name}: the camera picture is black ({dark:.0%})')


def aim_at_paper():
    """Hang blank paper in the virtual room and walk the camera to it. Best effort."""
    paper = args.out / 'blank-paper.png'
    Image.new('RGB', (1200, 1200), (244, 241, 234)).save(paper)
    for place in ('wall', 'table'):
        soft('emu', 'virtualscene-image', place, str(paper))
    roots = [os.environ.get('ANDROID_HOME', ''), os.environ.get('ANDROID_SDK_ROOT', '')]
    macro = next((m for r in roots if r
                  for m in glob.glob(f'{r}/emulator/resources/macros/Walk_to_image_room')), None)
    if not macro:
        soft('shell', 'echo', 'walk macro not found')
        return False
    if 'KO' not in soft('emu', 'automation', 'play', macro):
        return True
    # Some emulator versions only take a bare file name.
    for folder in [Path.home(), *Path.home().glob('.android/avd/*.avd')]:
        shutil.copy(macro, folder / 'Walk_to_image_room')
    return 'KO' not in soft('emu', 'automation', 'play', 'Walk_to_image_room')


def trace_overlay(name):
    fresh('trace?template=' + ('owl' if trial_active else 'cat-sitting'))
    find(r' template$', 45, wake=True)
    time.sleep(12)  # camera start and the one-time hint
    camera_frame(name + '-room')
    walking = aim_at_paper()
    # The macro has no finished signal, so keep a strip of frames to choose from.
    for index in range(12 if walking else 2):
        time.sleep(3)
        try:
            camera_frame(f'{name}-{index:02d}', 'trace-frames')
        except AssertionError as error:
            print(error, flush=True)
    camera_frame(name)
    time.sleep(5)
    camera_frame(name + '-focus', controls=False)


def outline_trace(name):
    make_outline()
    find(r'^Start tracing$', press=True, enabled=True)
    find(r'^Image to trace$', 45, wake=True)
    time.sleep(12)
    camera_frame(name)


def drawings(name):
    fresh('trace?template=cat-sitting')
    find(r' template$', 45, wake=True)
    time.sleep(8)
    find(r'^Check your drawing$', press=True, wake=True)
    find(r'^Save to My drawings$', 45, press=True)
    find(r'^Saved to My drawings$|^Finished!$', 30)
    fresh('drawings')
    find(r'^Drawing from ', 30)
    settle()
    save(name)


def prepare_device():
    global device
    physical = adb('shell', 'wm', 'size').decode()
    if '1080x1920' not in physical:
        adb('shell', 'wm', 'size', '1080x1920')
        adb('shell', 'wm', 'density', '420')
    soft('shell', 'wm', 'size')
    soft('shell', 'wm', 'density')
    soft('shell', 'getprop', 'ro.product.locale')
    soft('shell', 'getprop', 'ro.build.fingerprint')
    soft('emu', 'avd', 'name')
    soft('shell', 'cmd', 'uimode', 'night', 'no')
    soft('shell', 'settings', 'put', 'system', 'font_scale', '1.0')
    soft('shell', 'settings', 'put', 'global', 'hide_error_dialogs', '1')
    soft('shell', 'settings', 'put', 'secure', 'immersive_mode_confirmations', 'confirmed')
    soft('shell', 'settings', 'put', 'global', 'sysui_demo_allowed', '1')
    soft('shell', 'cmd', 'overlay', 'enable', 'com.android.internal.systemui.navbar.gestural')
    adb('install', '-r', str(args.apk), timeout=240)
    soft('shell', 'cmd', 'locale', 'set-app-locales', PACKAGE, '--locales', 'en-US')
    import uiautomator2
    device = uiautomator2.connect()
    # Animated screens never go idle, so do not wait for it.
    device.jsonrpc.setConfigurator({'waitForIdleTimeout': 0, 'waitForSelectorTimeout': 0})
    device.settings['max_depth'] = 100
    time.sleep(5)
    status_bar()
    seed_photo()


def main():
    global args
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', choices=['screens', 'camera'], required=True)
    parser.add_argument('--apk', type=Path, required=True)
    parser.add_argument('--photo', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        prepare_device()
        if args.set == 'screens':
            shot('home-first-run', first_run)
            shot('start-trial', trial)
            shot('home', page(None, r'^Trace a photo$'))
            shot('templates', page('templates', r'^Search templates$'))
            shot('letters', page('templates?category=lettering', r'^Calligraphy'))
            shot('workshop', page('workshop', r'^Exact angles, joints and layouts'))
            shot('lightbox', lightbox)
            shot('photo-outline', outline)
            shot('home-recent', page(None, r'^Trace a photo$'), required=False)
        else:
            adb('shell', 'pm', 'grant', PACKAGE, 'android.permission.CAMERA')
            shot('start-trial', trial)
            shot('trace-overlay', trace_overlay)
            shot('photo-outline-trace', outline_trace, required=False)
            shot('my-drawings', drawings, required=False)
    finally:
        try:
            (args.out / 'logcat.txt').write_bytes(adb('logcat', '-d', '-t', '4000', check=False))
        except Exception:
            pass
        (args.out / 'README.txt').write_text(
            'Real screens of the live Android source on a disposable emulator, 1080x1920.\n'
            'Camera shots show the Android emulator\'s virtual room, not a real desk or hand.\n'
            'Prices are the app\'s built-in fallback, not the Google Play price. See results.json.\n')
    failed = [r['name'] for r in results if r['required'] and not r['ok']]
    raise SystemExit('Failed: ' + ', '.join(failed) if failed else 0)


if __name__ == '__main__':
    main()
