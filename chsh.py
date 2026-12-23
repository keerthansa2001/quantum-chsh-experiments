"""Bell-state CHSH experiment; ideal state-vector calculations and Qiskit backends."""
import argparse
import json
from math import pi, sqrt
import numpy as np

VIEWS = ("AB", "Ab", "aB", "ab")
OUTCOMES = ("00", "01", "10", "11")


def expectation(counts):
    total = sum(counts.values())
    if total <= 0 or any(k not in OUTCOMES or v < 0 for k, v in counts.items()):
        raise ValueError("Expected nonnegative two-bit counts with positive total.")
    return sum((1 if k[0] == k[1] else -1) * v for k, v in counts.items()) / total


def summarize(counts):
    values = {view: expectation(counts[view]) for view in VIEWS}
    s = values["AB"] + values["Ab"] + values["aB"] - values["ab"]
    return {"counts": counts, "expectations": values, "CHSH": s, "violates_classical_bound": abs(s) > 2}


def probabilities(view):
    """Independent NumPy statevector using the original four measurement bases."""
    if view not in VIEWS:
        raise ValueError(view)
    bell = np.array([1, 0, 0, 1], dtype=float) / sqrt(2)
    theta = -pi / 4 if view[-1] == "B" else pi / 4
    ry = np.array([[np.cos(theta / 2), -np.sin(theta / 2)],
                   [np.sin(theta / 2), np.cos(theta / 2)]])
    h = np.array([[1, 1], [1, -1]]) / sqrt(2) if view[0] == "a" else np.eye(2)
    return np.abs(np.kron(ry, h) @ bell) ** 2


def sample_numpy(shots=1000, noise=0.0, seed=42):
    """Sample an ideal or illustrative white-noise mixture, not hardware calibration."""
    if shots < 1 or not 0 <= noise <= 1:
        raise ValueError("shots must be positive; noise must be between 0 and 1")
    rng = np.random.default_rng(seed)
    counts = {}
    for view in VIEWS:
        p = (1 - noise) * probabilities(view) + noise / 4
        values = rng.multinomial(shots, p / p.sum())
        counts[view] = {key: int(value) for key, value in zip(OUTCOMES, values)}
    return summarize(counts)


def circuit(view):
    from qiskit import QuantumCircuit
    if view not in VIEWS:
        raise ValueError(view)
    qc = QuantumCircuit(2, 2, name=view)
    qc.h(0)
    qc.cx(0, 1)
    qc.ry(-pi / 4 if view[-1] == "B" else pi / 4, 1)
    if view[0] == "a":
        qc.h(0)
    qc.measure([0, 1], [0, 1])
    return qc


def runtime_counts(result):
    """One pub per view; read the actual two-bit register counts."""
    return {view: result[i].data.c.get_counts() for i, view in enumerate(VIEWS)}


def run_qiskit(mode, shots, backend_name=None):
    from qiskit import transpile
    from qiskit_aer import AerSimulator
    circuits = [circuit(v) for v in VIEWS]
    if mode == "ideal":
        simulator = AerSimulator()
        result = simulator.run(transpile(circuits, simulator), shots=shots).result()
        return summarize({v: result.get_counts(i) for i, v in enumerate(VIEWS)})
    if not backend_name:
        raise ValueError("Specify --backend and configure your own IBM Quantum account")
    from qiskit_ibm_runtime import QiskitRuntimeService
    service = QiskitRuntimeService()
    backend = service.backend(backend_name)
    if mode == "noisy":
        simulator = AerSimulator.from_backend(backend)
        compiled = transpile(circuits, simulator)
        result = simulator.run(compiled, shots=shots).result()
        return summarize({v: result.get_counts(i) for i, v in enumerate(VIEWS)})
    from qiskit_ibm_runtime import SamplerV2
    compiled = transpile(circuits, backend, optimization_level=2)
    job = SamplerV2(mode=backend).run(compiled, shots=shots)
    print("Submitted job:", job.job_id())
    return summarize(runtime_counts(job.result()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["numpy", "ideal", "noisy", "hardware"], default="numpy")
    parser.add_argument("--shots", type=int, default=1000)
    parser.add_argument("--noise", type=float, default=0.0, help="Illustrative white noise for NumPy mode")
    parser.add_argument("--backend")
    args = parser.parse_args()
    if args.shots < 1:
        parser.error("--shots must be positive")
    if args.mode == "numpy":
        result = sample_numpy(args.shots, args.noise)
    else:
        result = run_qiskit(args.mode, args.shots, args.backend)
    print(json.dumps(result, indent=2))
