import pxsol


def test_prikey():
    prikey = pxsol.ed25519_key.PriKey(bytearray(int(1).to_bytes(32)))
    assert prikey.base58() == '11111111111111111111111111111112'
    assert prikey == pxsol.ed25519_key.PriKey.base58_decode(prikey.base58())
    assert prikey.hex() == '0000000000000000000000000000000000000000000000000000000000000001'
    assert prikey == pxsol.ed25519_key.PriKey.hex_decode(prikey.hex())
    assert prikey.int() == 1
    assert prikey == pxsol.ed25519_key.PriKey.int_decode(prikey.int())
    assert prikey.wif() == '1111111111111111111111111111111PPm2a2NNZH2EFJ5UkEjkH9Fcxn8cvjTmZDKQQisyLDmA'
    assert prikey == pxsol.ed25519_key.PriKey.wif_decode(prikey.wif())


def test_pubkey_base58():
    prikey = pxsol.ed25519_key.PriKey.int_decode(1)
    pubkey = prikey.pubkey()
    assert pubkey.base58() == '6ASf5EcmmEHTgDJ4X4ZT5vT6iHVJBXPg5AN5YoTCpGWt'
    prikey = pxsol.ed25519_key.PriKey.int_decode(2)
    pubkey = prikey.pubkey()
    assert pubkey.base58() == '8pM1DN3RiT8vbom5u1sNryaNT1nyL8CTTW3b5PwWXRBH'


def test_pubkey_derive():
    pubkey = pxsol.ed25519_key.PubKey.base58_decode('32X6yNMyXnNdN9udjvhB3fHNHXXgAp7haUJ33irZf7mj')
    seed = bytearray([0x00])
    host = pxsol.program.Token.pubkey
    assert pubkey.derive(seed, host).base58() == 'HhCgXaJxYHBB5JAQ9yRbUe5fcTn1tjeU9vHJ2WwHDVoJ'


def test_pubkey_derive_pda():
    pubkey = pxsol.ed25519_key.PubKey.base58_decode('BPFLoaderUpgradeab1e11111111111111111111111')
    seed = bytearray(int(0).to_bytes(32))
    assert pubkey.derive_pda(seed)[0].base58() == '5ReXsszTZPmCZuH7wHPoEkxqRq3Bb1xWWcim13zDH6LX'
    seed = bytearray(int(1).to_bytes(32))
    assert pubkey.derive_pda(seed)[0].base58() == 'Eb6T9mLCxAE1FxAXbCGpB5TN3yMbgo9rsP8A8HWGwuXc'
