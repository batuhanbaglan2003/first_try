# bash Tools/aseprite/task_s/run.sh <geçici klasör>
A="${ASEPRITE:-C:/Users/HP/Desktop/Aseprite-v1.3.18.2-Windows/Aseprite-v1.3.18.2-Windows/aseprite.exe}"
python Tools/aseprite/task_s/draw.py "$1/Runner.txt" "$1/Shooter.txt" "$1/preview.lua" && "$A" -b --script-param out="$(pwd -W)/docs/mockups/S" --script "$1/preview.lua"
