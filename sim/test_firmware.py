"""Run the unchanged head.ino against a model of the AS7265x and read its output with the viewer's
own parser (software/viewer.html, run in Node).

    python -m pytest sim -q

Needs a C++ compiler (see build_firmware.py) and Node.js. These tests check the firmware and viewer
logic and the optical trade-offs; the light levels come from a model, not from the sensor.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_firmware import build  # noqa: E402

VIEWER = HERE.parent / "software" / "viewer.html"
SAMPLE = [0.42, 0.43, 0.44, 0.45, 0.43, 0.38]


@pytest.fixture(scope="session")
def exe():
    return build()


@pytest.fixture(scope="session")
def parse_js(tmp_path_factory):
    html = VIEWER.read_text(encoding="utf-8")
    channels = re.search(r"const channels = \[.*?\];", html).group(0)
    func = re.search(r"function parseScan\(text\) \{.*?\n\}\n", html, re.S).group(0)
    script = tmp_path_factory.mktemp("viewer") / "parse.cjs"
    script.write_text(
        channels + "\n" + func +
        "let input='';process.stdin.on('data',d=>input+=d).on('end',()=>{"
        "try{console.log(JSON.stringify({ok:parseScan(input)}))}"
        "catch(e){console.log(JSON.stringify({error:e.message}))}});\n", encoding="utf-8")
    return script


def run(exe, *args):
    out = subprocess.run([str(exe), *map(str, args)], capture_output=True, check=True)
    return out.stdout.decode("ascii")


def viewer(parse_js, text):
    out = subprocess.run(["node", str(parse_js)], input=text, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def scan(exe, parse_js, *args, sample=SAMPLE):
    text = run(exe, "--commands", "dws", "--sample", ",".join(map(str, sample)), *args)
    return text, viewer(parse_js, text)


def test_lines_match_the_viewer_format(exe):
    text = run(exe, "--commands", "dws")
    lines = text.splitlines()
    assert [l[0] for l in lines] == ["d", "w", "s"]
    assert all(re.fullmatch(r"[dws](,\d+){6}", l) for l in lines)
    assert text.endswith("\r\n"), "Arduino println ends lines with CR LF; the viewer must accept it"


def test_viewer_recovers_the_sample_reflectance(exe, parse_js):
    text, result = scan(exe, parse_js)
    d, w, smp = ([int(v) for v in line.split(",")[1:]] for line in text.splitlines()[:3])
    # Each channel comes back as sample / white reference, within 1% plus four read-noise SDs.
    # A reflectance combines three readings (2 counts SD each), so its relative SD is about
    # 2*sqrt(2)/(sample - dark): weak channels are noisier.
    for got, want, dark, sig, nm in zip(result["ok"], SAMPLE, d, smp, [730, 760, 810, 860, 900, 940]):
        if got is not None:
            assert got == pytest.approx(want / 0.98, rel=0.01 + 4 * 2 * 2 ** 0.5 / (sig - dark)), nm


def test_dark_reading_has_the_leds_off(exe):
    lines = run(exe, "--commands", "dws").splitlines()
    dark = list(map(int, lines[0].split(",")[1:]))
    assert max(dark) < 40


def test_940_nm_gets_little_light_from_either_led(exe):
    # The white LED fades beyond ~750 nm and the IR LED peaks at 875 nm, so 940 nm (and 810 nm)
    # sit between them. With the white tile at about 20% of full scale on its brightest channel,
    # 940 nm falls under the viewer's 100-count minimum and is reported as "Repeat scan".
    text = run(exe, "--commands", "dws", "--brightness", 0.3)
    white = list(map(int, text.splitlines()[1].split(",")[1:]))
    dark = list(map(int, text.splitlines()[0].split(",")[1:]))
    assert (white[5] - dark[5]) < 0.03 * (white[3] - dark[3])
    assert (white[5] - dark[5]) < 100


def test_raising_brightness_clips_860_first(exe, parse_js):
    _, result = scan(exe, parse_js, "--brightness", 5)
    values = result["ok"]
    assert values[3] is None, "860 nm clips at 65535 and must not be used"
    assert values[5] is not None, "940 nm still has room"


def test_there_is_a_window_where_every_channel_is_usable(exe, parse_js):
    usable = [b for b in (0.5, 1, 2, 3, 4) if None not in scan(exe, parse_js, "--brightness", b)[1]["ok"]]
    assert usable, "no single gain keeps 860 nm below clipping and 940 nm above 100 counts"


def test_steady_stray_light_cancels(exe, parse_js):
    clean = scan(exe, parse_js)[1]["ok"]
    leaky = scan(exe, parse_js, "--ambient", 80)[1]["ok"]
    assert leaky == pytest.approx(clean, rel=0.02, abs=0.01)


def test_light_leaking_only_during_the_sample_is_not_detected(exe, parse_js):
    # Lifting the hood or a room light changing between d and s inflates reflectance with no warning.
    clean = scan(exe, parse_js)[1]["ok"]
    leaky = scan(exe, parse_js, "--ambient-sample", 60)[1]["ok"]
    assert leaky[5] > clean[5] * 1.3
    assert all(v is None or v <= 1 for v in leaky), "nothing exceeds 100%, so the viewer gives no warning"


def test_other_characters_are_ignored(exe):
    lines = run(exe, "--commands", "x\nd\r\n").splitlines()
    assert len(lines) == 1 and lines[0].startswith("d,")


def test_missing_sensor_repeats_a_message_and_the_viewer_refuses_it(exe, parse_js):
    text = run(exe, "--absent-ms", 7000)
    assert text.splitlines() == ["Sensor unavailable"] * 4
    assert "error" in viewer(parse_js, text)
