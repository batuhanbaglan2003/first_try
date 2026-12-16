# Tek sabit Aseprite export komutu (onay penceresinin her betikte tekrar çıkmaması için).
# Kullanım: python Tools/aseprite/export.py <betik_adi.py> [ek argümanlar]
import os, runpy, sys

if len(sys.argv) < 2:
    print("Kullanım: python Tools/aseprite/export.py <betik.py> [argümanlar]")
    sys.exit(1)

here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[1]
if not target.endswith(".py"):
    target += ".py"
script = target if os.path.isabs(target) else os.path.join(here, target)
sys.argv = [script] + sys.argv[2:]
sys.path.insert(0, here)
runpy.run_path(script, run_name="__main__")
