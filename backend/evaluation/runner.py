from pathlib import Path

from evaluation.evaluator import run_evaluation
from evaluation.report import print_report


if __name__ == "__main__":
    dataset = Path(__file__).parent / "datasets" / "po_benchmark.json"
    results = run_evaluation(str(dataset))
    print_report(results)
