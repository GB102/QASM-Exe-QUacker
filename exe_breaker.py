from math import pi, asin, sqrt
from qiskit import circuit
from qiskit.circuit.library import grover_operator
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

from qiskit_aer import AerSimulator
from qiskit_aer.primitives import SamplerV2 as Sampler

from sys import argv


def open_file(exe_name):
    with open(exe_name, 'rb') as exe:
        return exe.read()[0:2]


def calculate_iterations(n_qubits):
    return int((pi / 4) / (asin(1 / sqrt(1 << n_qubits))) - 0.5)


def create_oracle(ciphertext):
    ciphertext_bytes = f"{ciphertext:08b}"[::-1]

    oracle = circuit.QuantumCircuit(9)

    oracle.x(8)
    oracle.h(8)

    # Encode oracle as quantum circuit
    for i, ctrl in enumerate(ciphertext_bytes[:8]):
        if ctrl == '1':
            oracle.x(i)  # Xor

    oracle.x(1)
    oracle.x(4)
    oracle.x(5)
    oracle.x(7)

    oracle.mcx([0, 1, 2, 3, 4, 5, 6, 7], 8)  # Phase kickback on the correct state (all 1's)

    oracle.x(7)
    oracle.x(5)
    oracle.x(4)
    oracle.x(1)

    for i, ctrl in enumerate(ciphertext_bytes[:8]):
        if ctrl == '1':
            oracle.x(i)  # Xor

    oracle.h(8)
    oracle.x(8)
    return oracle


# Apply <-> gate to register in superposition and the target until you get 1*8
# If and only if
# Apply !^
def unencrypt_exe(key: int):
    crypted_str = b""
    with open(argv[1], 'rb') as exe:
        for i in exe.read()[:-1]:  # Skip the added \n
            crypted_str += (int(i) ^ key).to_bytes(1, 'little')
    with open(argv[1], 'wb') as exe:
        exe.write(crypted_str)
    print("Successfully decrypted " + argv[1])


def main():
    init_str = open_file(argv[1])
    if isinstance(init_str, str):
        ciphertext = ord(init_str[0])
    else:
        ciphertext = init_str[0]
    print("[+] Loaded encrypted malware sample")

    qreg = circuit.QuantumRegister(9, 'q')
    creg = circuit.ClassicalRegister(8, 'c')
    grover_circ = circuit.QuantumCircuit(qreg, creg)

    # Uniform superposition over the 8 key qubits
    for i in range(8):
        grover_circ.h(qreg[i])

    my_oracle = create_oracle(ciphertext)

    grover_op = grover_operator(my_oracle, insert_barriers=True)

    for _ in range(9):  # 17-20 ideal for simulation, 9 ideal for quantum hardware
        grover_circ.compose(grover_op, inplace=True)

    grover_circ.measure(qreg[:8], creg)

    # Local Aer simulation. Transpile with a preset pass manager instead of the
    # removed transpile(circuit, backend=...) signature.
    backend = AerSimulator()
    pass_manager = generate_preset_pass_manager(optimization_level=1, backend=backend)
    runnable_circ = pass_manager.run(grover_circ)

    sampler = Sampler()

    print("[-] Cracking encryption...")
    job = sampler.run([runnable_circ], shots=20)  # Weak amplification, 7-8 is ideal # of shots
    result = job.result()

    # Public result-data access (the private ._data['c'] path was removed).
    counts = result[0].data.c.get_counts()
    print(f"Quantum Measurement Data: {counts}")

    key_bin = max(counts, key=counts.get)
    cracked_key = int(key_bin, 2)

    print(f"[+] Cracked Key: {cracked_key}, Hex: {hex(cracked_key)}")
    return cracked_key


if __name__ == "__main__":
    try:
        argv[1]
    except IndexError:
        print("File not specified")
        print(f"Try: python3 {__file__} <pe_file_here>")
        exit()
    main()
