# CTF Challenge Writeup: Heisenberg's Recipe (Reactor)

## Challenge Information
* **Category**: Cryptography
* **Difficulty**: Hard / Intermediate
* **Theme**: Breaking Bad Forensics (DEA Evidence Terminal)

---

## Challenge Overview
Players are presented with a web terminal showing an intercepted ciphertext yield (`ac0b2aa6c79c07ec7bb50af1e65374e0c367420542e596921950a0a14ea7343736d8798f2bc5a45ab6`) and an initial system temperature seed (`0x1337`). The objective is to analyze the downloadable C++ source file (`superlab_reactor.cpp`), reverse the custom cryptographic transformations, and recover the hidden flag.

---

## Vulnerability Analysis

The custom encryption routine uses a combination of pseudorandom keystream generation and dynamic block substitution:

1. **Linear Feedback Shift Register (LFSR)**:
   * The program initializes a 16-bit register with the seed `0x1337`.
   * It applies feedback taps at bits 15, 13, 12, and 10 to shift bits continuously. Two LFSR steps are executed per byte iteration.
   * *Weakness*: 16-bit LFSR states have a small state space ($2^{16} = 65,536$), and even without brute-forcing the seed, the sequence is completely deterministic and reproducible if the initial temperature is known.

2. **Dynamic S-Box & Autokey Pressure Valve**:
   * A forward substitution box (S-box) is generated mathematically using a linear congruential relation: `(151 * i + 73) % 256`.
   * An autokey-like rolling `pressure` variable updates dynamically based on the preceding ciphertext bytes and LFSR output state.
   * *Weakness*: Because all state changes depend on public parameters (ciphertext bytes and a known initial temperature seed), the algorithm can be fully inverted step-by-step.

---

## Solution Code

To reverse the encryption layers, we generate the inverse S-box, simulate the exact 16-bit LFSR state transitions starting from `0x1337`, and walk backward through the mixing operations to retrieve the original plaintext bytes.

Save the following script as `solution.py` and run it:

```python
def gen_inverse_sbox():
    # Forward S-box: (151 * i + 73) % 256
    sbox = [(151 * i + 73) % 256 for i in range(256)]
    inv_sbox = [0] * 256
    for i, v in enumerate(sbox):
        inv_sbox[v] = i
    return inv_sbox

def lfsr_step(state):
    # Feedback taps mapped to bits 15, 13, 12, 10
    bit = ((state >> 15) ^ (state >> 13) ^ (state >> 12) ^ (state >> 10)) & 1
    return ((state << 1) & 0xFFFF) | bit

def decrypt_batch(hex_cipher, initial_temp):
    ciphertext = bytes.fromhex(hex_cipher)
    inv_sbox = gen_inverse_sbox()
    
    temp = initial_temp & 0xFFFF
    pressure = 0x42
    plaintext = []
    
    for cipher_byte in ciphertext:
        temp = lfsr_step(temp)
        temp = lfsr_step(temp)
        
        thermal_layer = (temp >> 8) & 0xFF
        
        # Reverse the logic step-by-step
        mixed = cipher_byte ^ thermal_layer
        raw_xor_pressure = inv_sbox[mixed]
        raw_material = raw_xor_pressure ^ pressure
        plaintext.append(chr(raw_material))
        
        # Advance the chaining state identical to the encryptor
        pressure = (pressure + cipher_byte ^ (temp & 0xFF)) & 0xFF
        
    return "".join(plaintext)

# Test the solve
encrypted = "ac0b2aa6c79c07ec7bb50af1e65374e0c367420542e596921950a0a14ea7343736d8798f2bc5a45ab6"
print(decrypt_batch(encrypted, 0x1337))