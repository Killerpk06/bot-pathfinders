cd /home/claude/rb52
for s in F B; do kicad-cli pcb export svg -l $s.Cu,$s.Mask,$s.SilkS,Edge.Cuts --page-size-mode 2 --exclude-drawing-sheet -o $s.svg racebot_carrier.kicad_pcb >/dev/null; python3 -c "import cairosvg;cairosvg.svg2png(url='$s.svg',write_to='$s.png',output_width=1100,background_color='white')"; done
convert F.png B.png -append fb.png
