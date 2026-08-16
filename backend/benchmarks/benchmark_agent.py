import statistics
import time

from backend.services.invoice_extractor import extract_invoice_from_pdf
from backend.agent.agent import investigate_extracted_invoice


PDF_PATH = "data/INV-5001_Apex_Electronics.pdf"
NUM_RUNS = 10


def percentile(values, percentile):
    values = sorted(values)

    if not values:
        return 0.0

    rank = (percentile / 100) * (len(values) - 1)

    lower = int(rank)
    upper = min(lower + 1, len(values) - 1)

    weight = rank - lower

    return (
        values[lower]
        + (values[upper] - values[lower]) * weight
    )


def main():

    print("\n===== PROCUREMENT AGENT BENCHMARK =====\n")

    print(f"Runs: {NUM_RUNS}")
    print(f"Invoice: {PDF_PATH}")

    print("\nExtracting invoice once...")

    invoice_data = extract_invoice_from_pdf(PDF_PATH)

    print(
        f"Invoice extracted: "
        f"{invoice_data.invoice_number}"
    )

    latencies = []

    for run_number in range(1, NUM_RUNS + 1):

        print(
            f"\n----- RUN {run_number}/{NUM_RUNS} -----"
        )

        start_time = time.perf_counter()

        result = investigate_extracted_invoice(
            invoice_data
        )

        elapsed = (
            time.perf_counter()
            - start_time
        )

        latencies.append(elapsed)

        print(
            f"[BENCHMARK] Run {run_number}: "
            f"{elapsed:.3f}s"
        )

        print(
            f"[BENCHMARK] Decision: "
            f"{result.decision}"
        )

    print("\n===== BENCHMARK RESULTS =====\n")

    print(
        f"Min:     {min(latencies):.3f}s"
    )

    print(
        f"Max:     {max(latencies):.3f}s"
    )

    print(
        f"Mean:    {statistics.mean(latencies):.3f}s"
    )

    print(
        f"P50:     {percentile(latencies, 50):.3f}s"
    )

    print(
        f"P95:     {percentile(latencies, 95):.3f}s"
    )

    print(
        f"P99:     {percentile(latencies, 99):.3f}s"
    )

    print("\nAll runs:")

    for index, latency in enumerate(
        sorted(latencies),
        start=1,
    ):
        print(
            f"{index:02d}. "
            f"{latency:.3f}s"
        )


if __name__ == "__main__":
    main()
    