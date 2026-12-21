from dataclasses import dataclass, field
from typing import List, Tuple


SBOX_SPLIGHT_S3 = [
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
]


@dataclass
class SplightParams:
    rounds: int = 32

    # 64-bit block = 16 nibbles; left/right branch = 8 nibbles.
    block_nibbles: int = 16
    branch_nibbles: int = 8

    # Encryption round shift: SHI^2 = left rotation by 2 nibbles = 8 bits.
    round_shift: int = 2

    # Key schedule shift: SHI^1 = left rotation by 1 nibble.
    key_shift: int = 1

    # In f', S-box is applied to nibble positions 3 and 7.
    key_sbox_positions: Tuple[int, int] = (3, 7)

    # Round constant: low 5 bits.
    round_const_bits: int = 5

    # To reproduce the paper's test vector, use C_r = r, i.e., start from 0.
    # If strictly following formula C_{i-1}=i, set this to 1.
    round_const_start: int = 0

    sbox: List[int] = field(default_factory=lambda: SBOX_SPLIGHT_S3.copy())

    # Linear layer matrix M over nibble XOR.
    matrix: Tuple[Tuple[int, ...], ...] = (
        (1, 0, 1, 1),
        (1, 0, 0, 0),
        (0, 1, 1, 0),
        (1, 0, 1, 0),
    )


def clean_hex(s: str) -> str:
    s = s.replace("0x", "").replace("0X", "")
    s = s.replace(" ", "").replace("_", "").replace("\n", "").replace("\t", "")
    s = s.upper()
    if any(c not in "0123456789ABCDEF" for c in s):
        raise ValueError(f"Invalid hex string: {s}")
    return s


def hex_to_nibbles(s: str, expected_len: int | None = None) -> List[int]:
    s = clean_hex(s)
    if expected_len is not None and len(s) != expected_len:
        raise ValueError(f"Expected {expected_len} hex nibbles, got {len(s)}.")
    return [int(c, 16) for c in s]


def nibbles_to_hex(x: List[int]) -> str:
    return "".join(f"{v & 0xF:X}" for v in x)


def xor_nibbles(a: List[int], b: List[int]) -> List[int]:
    if len(a) != len(b):
        raise ValueError("Length mismatch in nibble XOR.")
    return [(x ^ y) & 0xF for x, y in zip(a, b)]


def rot_left_nibbles(x: List[int], s: int) -> List[int]:
    s %= len(x)
    return x[s:] + x[:s]


def rot_right_nibbles(x: List[int], s: int) -> List[int]:
    s %= len(x)
    return x[-s:] + x[:-s] if s else x[:]


def s_layer(x: List[int], p: SplightParams) -> List[int]:
    return [p.sbox[v] for v in x]


def mix_column(col: List[int], p: SplightParams) -> List[int]:
    """
    Matrix multiplication over nibble XOR.
    Matrix entries are only 0/1, so multiplication by 1 means identity,
    and addition means XOR.
    """
    m = len(p.matrix)
    if len(col) != m:
        raise ValueError("Column length does not match matrix size.")

    out = []
    for row in p.matrix:
        acc = 0
        for bit, value in zip(row, col):
            if bit:
                acc ^= value
        out.append(acc & 0xF)
    return out


def linear_layer(x: List[int], p: SplightParams) -> List[int]:
    """
    L(x0,...,x7)=M(x0,x1,x2,x3)||M(x4,x5,x6,x7).
    """
    m = len(p.matrix)
    if len(x) % m != 0:
        raise ValueError("State length must be a multiple of matrix dimension.")

    y = []
    for i in range(0, len(x), m):
        y.extend(mix_column(x[i:i + m], p))
    return y


def linear_layer_fast(x: List[int], p: SplightParams) -> List[int]:
    """
    Optimized Splight L layer.

    For each 4-nibble column:
        t  = x0 xor x2
        y0 = t xor x3
        y1 = x0
        y2 = x1 xor x2
        y3 = t
    This uses 3 nibble XORs instead of a generic matrix loop.
    """
    if len(x) % 4 != 0:
        raise ValueError("State length must be a multiple of 4.")

    y = []
    for i in range(0, len(x), 4):
        x0, x1, x2, x3 = x[i:i + 4]
        t = x0 ^ x2
        y.extend([(t ^ x3) & 0xF, x0 & 0xF, (x1 ^ x2) & 0xF, t & 0xF])
    return y


def round_function(left: List[int], round_key: List[int], p: SplightParams) -> List[int]:
    """
    f(L,K)=S(Layer(L(S(L))) XOR K).
    More exactly: f(L,K)=S( L( S(L) ) XOR K ).
    """
    y = s_layer(left, p)
    # y = linear_layer(y, p)  # Generic matrix version retained for reference.
    y = linear_layer_fast(y, p)
    y = xor_nibbles(y, round_key)
    y = s_layer(y, p)
    return y


def round_constant_nibbles(round_index: int, p: SplightParams) -> List[int]:
    """
    Encode 0^{27} || C as one 32-bit branch, represented by 8 nibbles.
    Only the lowest round_const_bits bits are used.
    """
    val = round_index & ((1 << p.round_const_bits) - 1)
    n = p.branch_nibbles
    return [(val >> (4 * (n - 1 - i))) & 0xF for i in range(n)]


def key_core(k0: List[int], p: SplightParams) -> List[int]:
    """
    f'(k0): apply S-box to positions 3 and 7, then SHI^1.
    """
    y = k0[:]
    for pos in p.key_sbox_positions:
        y[pos] = p.sbox[y[pos]]
    return rot_left_nibbles(y, p.key_shift)


def key_schedule(master_key_hex: str, p: SplightParams) -> List[List[int]]:
    """
    128-bit key -> 32 round keys.
    k = k0 || k1 || k2 || k3, each branch is 32 bits = 8 nibbles.
    """
    key = hex_to_nibbles(master_key_hex, expected_len=4 * p.branch_nibbles)

    k0 = key[0 * p.branch_nibbles:1 * p.branch_nibbles]
    k1 = key[1 * p.branch_nibbles:2 * p.branch_nibbles]
    k2 = key[2 * p.branch_nibbles:3 * p.branch_nibbles]
    k3 = key[3 * p.branch_nibbles:4 * p.branch_nibbles]

    round_keys = []

    for r in range(p.rounds):
        c = round_constant_nibbles(p.round_const_start + r, p)
        new_k0 = xor_nibbles(xor_nibbles(key_core(k0, p), k1), c)

        # 4-branch generalized Feistel update.
        new_k1 = k2
        new_k2 = k3
        new_k3 = k0

        k0, k1, k2, k3 = new_k0, new_k1, new_k2, new_k3
        round_keys.append(k0)

    return round_keys


def encrypt_state(plaintext_hex: str, master_key_hex: str, p: SplightParams = SplightParams()) -> str:
    """
    Splight round iteration output as the internal state L_N || R_N.

    Use this for reduced-round differential/boomerang experiments where
    L_i || R_i denotes the i-th round state.
    """
    x = hex_to_nibbles(plaintext_hex, expected_len=p.block_nibbles)
    if p.block_nibbles != 2 * p.branch_nibbles:
        raise ValueError("For Splight, block_nibbles must be 2 * branch_nibbles.")

    left = x[:p.branch_nibbles]
    right = x[p.branch_nibbles:]

    round_keys = key_schedule(master_key_hex, p)

    for rk in round_keys:
        f_out = round_function(left, rk, p)
        new_left = rot_left_nibbles(xor_nibbles(f_out, right), p.round_shift)
        new_right = left

        left, right = new_left, new_right

    return nibbles_to_hex(left + right)


def encrypt_block(plaintext_hex: str, master_key_hex: str, p: SplightParams = SplightParams()) -> str:
    """
    Full Splight encryption output, matching the paper's ciphertext format.
    Input plaintext_hex: 16 hex chars.
    Input master_key_hex: 32 hex chars.
    Output ciphertext_hex: R_N || L_N.
    """
    state = hex_to_nibbles(encrypt_state(plaintext_hex, master_key_hex, p), expected_len=p.block_nibbles)
    left = state[:p.branch_nibbles]
    right = state[p.branch_nibbles:]
    return nibbles_to_hex(right + left)


def decrypt_state(state_hex: str, master_key_hex: str, p: SplightParams = SplightParams()) -> str:
    """
    Inverse round iteration for an internal state L_N || R_N.
    """
    y = hex_to_nibbles(state_hex, expected_len=p.block_nibbles)
    left = y[:p.branch_nibbles]
    right = y[p.branch_nibbles:]

    round_keys = key_schedule(master_key_hex, p)

    for rk in reversed(round_keys):
        prev_left = right
        prev_right = xor_nibbles(
            round_function(prev_left, rk, p),
            rot_right_nibbles(left, p.round_shift),
        )
        left, right = prev_left, prev_right

    return nibbles_to_hex(left + right)


def decrypt_block(ciphertext_hex: str, master_key_hex: str, p: SplightParams = SplightParams()) -> str:
    """
    Splight decryption for the paper's ciphertext format R_N || L_N.
    """
    y = hex_to_nibbles(ciphertext_hex, expected_len=p.block_nibbles)
    right = y[:p.branch_nibbles]
    left = y[p.branch_nibbles:]
    return decrypt_state(nibbles_to_hex(left + right), master_key_hex, p)


if __name__ == "__main__":
    params = SplightParams()

    pt = "0123456789ABCDEF"
    mk = "0123456789ABCDEF0123456789ABCDEF"

    ct = encrypt_block(pt, mk, params)
    dec = decrypt_block(ct, mk, params)

    print("Plaintext :", pt)
    print("Key       :", mk)
    print("Ciphertext:", ct)
    print("Decrypted :", dec)

    assert ct == "1A6CC67730856F30"
    assert dec == pt
