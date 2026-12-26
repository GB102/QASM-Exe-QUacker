# Exe QUacker

A Grover's-search demonstration that recovers a single-byte XOR key used to
"encrypt" a PE file. The oracle marks the key that turns the first ciphertext
byte back into `M` (`0x4D`), the start of the `MZ` DOS header, and Grover
amplifies that state so it dominates the measurement distribution.

This is a rewrite of an earlier project for Qiskit. It originally ran against
IBM's quantum hardware; it now runs on a local Aer simulation. Quantum Error
Correction is not implemented — instead the circuit is sampled multiple times.

## Requirements

- Python 3.10+
- Qiskit 2.x and Qiskit Aer (see `requirements.txt`)

## Setup

Use a virtual environment so the dependencies stay isolated:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Encrypt a file with a random single-byte XOR key:

```bash
python crypter.py <pe_file>
```

Then recover the key with Grover's search:

```bash
python exe_breaker.py <pe_file>
```

`exe_breaker.py` prints the measurement distribution and the recovered key, for
example:

```
[+] Loaded encrypted malware sample
[-] Cracking encryption...
Quantum Measurement Data: {... '01001101': 5 ...}
[+] Cracked Key: 77, Hex: 0x4d
```

## Examples

Encrypted Metasploit `windows/x86/reverse_tcp` payload (uniform XOR encryption):

![Metasploit Reverse TCP Windows x86 Payload being cracked](demos/quantum_computer_output.png)
![Script in queue to run](demos/quantum_computer_queue.png)
