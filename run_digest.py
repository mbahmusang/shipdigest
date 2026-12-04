"""Run ShipDigest once and print a compact, log-friendly summary."""
import json, sys, time
sys.path.insert(0, ".")
from agent import main_agent

if __name__ == "__main__":
    t0 = time.time()
    result = main_agent()
    dt = time.time() - t0
    print("=== DIGEST OUTPUT ===")
    print(result.text)
    print("=== RUN SUMMARY ===")
    print(json.dumps({
        "run_state": result.run_state,
        "wall_seconds": round(dt, 1),
        "stats": result.stats,
    }, indent=1, default=str))
