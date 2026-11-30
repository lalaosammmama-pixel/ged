import json
import re
from pathlib import Path

root = Path(".")
mod_path = root / "mod.json"
src_path = root / "src" / "main.cpp"

meta = json.loads(mod_path.read_text(encoding="utf-8"))
meta["geode"] = "6.1.0"
meta["gd"] = {"win": "2.2091"}
meta["version"] = "v1.1.2"
meta["id"] = "glow12.autoquests"
meta["name"] = "Automatic Quests"
meta["developer"] = "glow12"
meta.setdefault("settings", {}).pop("save-ding", None)
mod_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

code = src_path.read_text(encoding="utf-8")

def sub_once(pattern: str, replacement: str, label: str, flags: int = re.MULTILINE) -> None:
    global code
    code, count = re.subn(pattern, replacement, code, count=1, flags=flags)
    if count != 1:
        raise SystemExit(f"Patch failed: expected one {label}, found {count}")

# The F7 hotkey still opens the mod settings. Only remove the pause-menu shortcut.
sub_once(r"^#include <Geode/modify/PauseLayer\.hpp>\n", "", "PauseLayer include")
sub_once(
    r"^class \$modify\(BufPauseLayer, PauseLayer\) \{.*?^\};\n",
    "",
    "pause-menu Buffer hook",
    re.MULTILINE | re.DOTALL,
)

# Remove both in-level status labels and their state/refresh code.
sub_once(r"^[ \t]*CCLabelBMFont\* autoTag = nullptr;[^\n]*\n", "", "autoTag state")
sub_once(r"^[ \t]*CCLabelBMFont\* watermark = nullptr;[^\n]*\n", "", "watermark state")
sub_once(r"^[ \t]*buf\.autoTag = nullptr;[ \t]*\n", "", "autoTag cleanup")
sub_once(r"^[ \t]*buf\.watermark = nullptr;[ \t]*\n", "", "watermark cleanup")
sub_once(
    r"^    void refreshWatermark\(\) \{.*?^    \}\n\n^    void refreshAutoTag\(\) \{.*?^    \}\n",
    "",
    "watermark and auto-release refresh methods",
    re.MULTILINE | re.DOTALL,
)

# Remove watermark creation but preserve attempt bookkeeping.
sub_once(
    r"^        buf\.watermark = CCLabelBMFont::create\(\"\", \"bigFont\.fnt\"\);.*?^        refreshWatermark\(\);\n",
    "        buf.usedThisAttempt = false;\n",
    "watermark creation",
    re.MULTILINE | re.DOTALL,
)
sub_once(
    r"^        buf\.autoTag = CCLabelBMFont::create\(\"AUTO INPUTS ON\", \"bigFont\.fnt\"\);.*?^        refreshAutoTag\(\);\n",
    "",
    "auto-release label creation",
    re.MULTILINE | re.DOTALL,
)

# Remove all remaining calls to the deleted refresh methods.
code, n_watermark = re.subn(r"^[ \t]*refreshWatermark\(\);[ \t]*\n", "", code, flags=re.MULTILINE)
code, n_auto = re.subn(r"^[ \t]*refreshAutoTag\(\);[ \t]*\n", "", code, flags=re.MULTILINE)
if n_watermark < 1 or n_auto < 1:
    raise SystemExit(f"Patch failed: expected remaining refresh calls (watermark={n_watermark}, auto={n_auto})")

# Remove the save-ding option, sound playback, and preload.
sub_once(r"^[ \t]*bool saveDing = true;[^\n]*\n", "", "saveDing state")
sub_once(r'^[ \t]*buf\.saveDing = mod->getSettingValue<bool>\("save-ding"\);[ \t]*\n', "", "saveDing setting read")
sub_once(r'^[ \t]*\{ "save-ding", "Ding on save" \},[ \t]*\n', "", "save-ding menu option")
sub_once(
    r"^        // v2\.56: a ding for every real save \(training mode shows its hint instead\)\n"
    r"        if \(buf\.saveDing && !buf\.train\) \{\n"
    r'            FMODAudioEngine::sharedEngine\(\)->playEffect\("counter003\.ogg"\);\n'
    r"        \}\n",
    "",
    "save-ding playback",
    re.MULTILINE,
)
sub_once(
    r"^        if \(buf\.saveDing\) \{\n"
    r'            FMODAudioEngine::sharedEngine\(\)->preloadEffect\("counter003\.ogg"\);[^\n]*\n'
    r"        \}\n",
    "",
    "save-ding preload",
    re.MULTILINE,
)

# Guard against accidentally leaving any of the removed features wired in.
for token in (
    "buf.autoTag", "buf.watermark", "buf.saveDing", "refreshWatermark",
    "refreshAutoTag", "counter003.ogg", "save-ding", "BufPauseLayer",
    "PauseLayer", "AUTO INPUTS ON", "Click Before Frames  |",
):
    if token in code:
        raise SystemExit(f"Patch incomplete: found residual source reference {token!r}")

src_path.write_text(code, encoding="utf-8")
print("Patched Automatic Quests: Geode 6.1.0 / GD 2.2091, hidden in-level status labels, no pause-menu shortcut, no save ding.")
