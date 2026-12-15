"""M3: secure-message application tests."""
import pytest

from qkd.cipher import (SCENARIOS, aes_decrypt, aes_encrypt, otp_decrypt, otp_encrypt, secure_send)

KEY = "0110100111010010" * 64
MSG = SCENARIOS["hospital"][2]


def test_otp_roundtrip_and_ciphertext_differs():
    ct = otp_encrypt("Hello Bob", KEY)
    assert ct != b"Hello Bob" and otp_decrypt(ct, KEY) == "Hello Bob"


def test_otp_needs_enough_key():
    with pytest.raises(ValueError):
        otp_encrypt("long message", "0101")


def test_wrong_key_garbles_otp():
    other = "1" + KEY[1:]
    assert otp_decrypt(otp_encrypt("Hello Bob", KEY), other) != "Hello Bob"


def test_aes_roundtrip_and_wrong_key_rejected():
    nonce, ct = aes_encrypt(MSG, KEY[:256])
    assert aes_decrypt(nonce, ct, KEY[:256]) == MSG
    with pytest.raises(Exception):
        aes_decrypt(nonce, ct, ("1" if KEY[0] == "0" else "0") + KEY[1:256])


@pytest.mark.parametrize("cipher", ["otp", "aes"])
def test_secure_send_delivers_on_clean_channel(cipher):
    out = secure_send(MSG, cipher=cipher, seed=1)
    assert out["status"] == "delivered" and out["match"] and out["decrypted"] == MSG


def test_secure_send_aborts_when_eve_attacks():
    out = secure_send(MSG, eve=1.0, seed=2)
    assert out["status"] == "aborted" and not out["sent"] and out["decrypted"] is None
    assert any("NOT sent" in t["detail"] for t in out["trace"])


def test_without_error_correction_noise_corrupts_the_message():
    out = secure_send(MSG, noise=0.06, seed=3, reconcile=False)
    assert out["sent"] and out["status"] == "corrupted"
    good = secure_send(MSG, noise=0.06, seed=3, reconcile=True)
    assert good["status"] == "delivered"
