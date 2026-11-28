import sys
import os
import traceback

sys.path.insert(0, os.path.abspath("."))
print("Testing backend.server import...")
try:
    import backend.server as bs
    print("SUCCESS: backend.server imported successfully!")
    print("Routes:", len(bs.app.routes))
except Exception as e:
    print("ERROR importing backend.server:")
    traceback.print_exc()
