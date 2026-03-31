import logging
from open_evolve.test_cases import generate_test_cases
from open_evolve.evolution import evolve
import os
import json

logging.basicConfig(level=logging.INFO)


def main():
    print("Starting OpenEvolve Dijkstra multi-objective evolution run")
    # more challenging set: more cases and larger graphs
    cases = generate_test_cases(count=24, n_min=12, n_max=80)
    best_score, best_code, history = evolve(cases, generations=10, population=7, keep_top=2)
    print("Best score:", best_score)
    out_path = os.path.join(os.getcwd(), "best_candidate.py")
    with open(out_path, "w") as f:
        f.write(best_code)
    # write history to JSON for inspection
    hist_path = os.path.join(os.getcwd(), "evolution_history.json")
    serial = []
    for gen in history:
        serial.append([{"score": float(s), "info": info} for (s, _, info) in gen])
    with open(hist_path, "w") as hf:
        json.dump(serial, hf, indent=2)
    print("Wrote best candidate to", out_path)
    print("Wrote history to", hist_path)


if __name__ == "__main__":
    main()
