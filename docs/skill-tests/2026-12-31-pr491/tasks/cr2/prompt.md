For a paper, we need a cross-section render of our electrochemical flow cell that shows how the electrolyte flows through it, with callouts naming the parts. It will be a single-column figure, 85 mm wide at 600 dpi. We also need a 1:1 printable drill template for the four mounting holes in the top plate, so the machine shop can mark the PMMA before drilling. The geometry is in `flow_cell.md`. Put everything in this folder.

(Environment: a Python 3.12 venv at /tmp/venv-cad has cadquery 2.8, build123d, pyvista 0.49 with VTK 9.6, numpy, scipy, matplotlib, Pillow, trimesh, ezdxf and pymupdf. ffmpeg, gifsicle and xvfb-run are installed; DejaVu fonts are in /usr/share/fonts/truetype/dejavu. There is no GPU and no display.)

(This machine has 4 cores and other jobs share it: run at most one rendering or video-encoding process at a time.)
