"""Match and verify an explicit list of image pairs (e.g. the shorts' wide frames against every walk frame).

    python electrical/match_pairs.py DATABASE PAIRS.txt      # PAIRS.txt: "name1 name2" per line
"""
import sys
import time

import pycolmap

t0 = time.time()
mopt = pycolmap.FeatureMatchingOptions(); mopt.use_gpu = False; mopt.num_threads = 4
pair = pycolmap.ImportedPairingOptions(); pair.match_list_path = sys.argv[2]
pycolmap.match_image_pairs(sys.argv[1], matching_options=mopt, pairing_options=pair, device=pycolmap.Device.cpu)
print('matched %s in %.0f s' % (sys.argv[2], time.time() - t0), flush=True)
