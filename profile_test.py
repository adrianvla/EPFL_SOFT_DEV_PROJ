import sys
sys.path.insert(0, '/Users/adrian/Documents/EPFL/BA2/Software Development')

from chunked_map import ChunkedMapManager
from constants import TILE_SIZE

cmm = ChunkedMapManager()

positions = [
    (0, 0),
    (TILE_SIZE * 16, 0),
    (TILE_SIZE * 32, 0),
    (TILE_SIZE * 48, 0),
    (TILE_SIZE * 64, 0),
    (TILE_SIZE * 80, 0),
    (TILE_SIZE * 96, 0),
    (TILE_SIZE * 112, 0),
    (TILE_SIZE * 128, 0),
    (TILE_SIZE * 144, 0),
]

maps_built = []

print("Simulating chunk generation WITH build_map()...")
for i, pos in enumerate(positions):
    import time
    
    start_total = time.time()
    cmm.update(pos)
    
    if len(cmm.loaded_chunks) > (maps_built[-1] if maps_built else 0):
        start_build = time.time()
        new_map = cmm.build_map()
        build_time = time.time() - start_build
        maps_built.append(len(cmm.loaded_chunks))
        total_time = time.time() - start_total
        print(f"Position {i}: {pos} - total: {total_time*1000:.2f}ms (build_map: {build_time*1000:.2f}ms) - {len(cmm.loaded_chunks)} chunks")
    else:
        total_time = time.time() - start_total
        print(f"Position {i}: {pos} - total: {total_time*1000:.2f}ms (no new chunks) - {len(cmm.loaded_chunks)} chunks")

print("\n" + "="*60)
print("PROFILE STATS")
print("="*60)
cmm.update.print_stats()
cmm.build_map.print_stats()

from map import Map
# We need to access the profile stats from Map.__build_graph
# Since it's a private method, let's just print what we have
