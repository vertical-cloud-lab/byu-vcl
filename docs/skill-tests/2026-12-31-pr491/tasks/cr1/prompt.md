We need a short animation of assembling a CR2032 coin cell (a lithium half cell), for the supplementary video of a paper and for training new students. The parts, their sizes and the stack order are in `coin_cell_parts.md`. We want an MP4 and a GIF for the lab wiki (at most 8 MB per file), plus one still for the paper's SI. Put everything in this folder.

(Environment: a Python 3.12 venv at /tmp/venv-cad has cadquery 2.8, build123d, pyvista 0.49 with VTK 9.6, numpy, scipy, matplotlib, Pillow, trimesh, ezdxf and pymupdf. ffmpeg, gifsicle and xvfb-run are installed; DejaVu fonts are in /usr/share/fonts/truetype/dejavu. There is no GPU and no display.)

(This machine has 4 cores and other jobs share it: run at most one rendering or video-encoding process at a time.)
