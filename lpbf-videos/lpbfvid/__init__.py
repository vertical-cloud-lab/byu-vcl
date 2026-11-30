"""Shared pieces for the four text-free videos (issue #444).

Everything on screen comes from three other branches, read at pinned commits (see fetch_sources.sh):
  vertical-lab/   byu-vcl PR 318: the PyVista scene framework, the UR12e on its MiR250, cameras, Class D unit
  lab-tour/       byu-vcl PR 441: the true-scale three.js model of CB154
  desktop-lpbf/   digital-alloy-lab PR 266: the desktop LPBF printer's CadQuery model

Import `lpbfvid.base` first: it puts those trees on sys.path and sets the switches that keep
PR 318's pipeline free of text before `scene` is imported.
"""
