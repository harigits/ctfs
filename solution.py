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
# Output: CYS{99.6_p3rc3nt_pur3_meth_lfsr_c4t4lyst}