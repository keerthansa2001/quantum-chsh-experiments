# Quantum CHSH Experiments

Portfolio adaptation of graduate quantum-computing coursework by Keerthan Suresh. The experiment constructs a Bell pair, applies the original four measurement bases (AB, Ab, aB, ab), evaluates parity correlations and calculates the CHSH parameter.

The classical bound is |S| ≤ 2; the ideal quantum value for these bases is 2√2 ≈ 2.8284.

## Run the independently verified offline experiment

```bash
pip install -r requirements.txt
python chsh.py --shots 10000
python chsh.py --shots 10000 --noise 0.30
python -m unittest discover -s tests -v
```

The NumPy implementation applies the two-qubit rotation matrices to the Bell state and draws reproducible measurement counts. The optional noise setting mixes in uniform outcome probabilities; this is an illustrative model, **not** an IBM device calibration.

## Qiskit and hardware

```bash
pip install -r requirements-qiskit.txt
python chsh.py --mode ideal
# With your own previously configured IBM account and available backend:
python chsh.py --mode noisy --backend YOUR_BACKEND
python chsh.py --mode hardware --backend YOUR_BACKEND
```

The noisy mode uses a backend-derived Aer simulator. Hardware mode submits four independent circuits as one sampler job and collects each pub's classical-register counts from that same job. It consumes your IBM Quantum allocation; only run it when intended. The optional Qiskit modes are not executed in this environment, since Qiskit is unavailable, and hardware access/API compatibility must be checked on your own installation.

## Historical coursework and corrections

The revised submitted notebook recorded S=2.928 for a sampled ideal simulation, S=2.798 in a section labeled noisy, and S=1.0 from sample expectation values. The noisy section actually instantiated a plain AerSimulator; the last value was computed from manually generated numbers, not hardware measurements. Therefore no verified noisy or real-hardware CHSH success is claimed here. The finite-shot ideal value may exceed the exact quantum bound due to statistical variation.

This public implementation consolidates both coursework versions and fixes the CHSH expression, inconsistent measurement bases, mislabeled noisy simulation, sample-data hardware attribution, and incorrect multi-register aggregation. It uses separate circuits instead of the original parallel-register hardware layout, for clarity and correct per-view counts. Original course templates, account credentials, job IDs and exports are excluded.

See also [graduate coursework](https://github.com/keerthansa2001/graduate-cs-coursework) and [Grover quantum search](https://github.com/keerthansa2001/grover-quantum-search).
