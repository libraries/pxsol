import hashlib
import json
import secrets

import pxsol.base58
import pxsol.ed25519_eddsa


class PriKey:
    # Solana's private key is a 32-byte array, selected arbitrarily. In general, the private key is not used in
    # isolation; instead, it forms a 64-byte keypair together with the public key, which is also a 32-byte array.
    # Most solana wallets, such as phantom, import and export private keys in base58-encoded keypair format.

    def __init__(self, p: bytearray) -> None:
        assert isinstance(p, bytearray)
        assert len(p) == 32
        self.p = p

    def __eq__(self, other) -> bool:
        return self.p == other.p

    def __hash__(self) -> int:
        return self.int()

    def __repr__(self) -> str:
        return json.dumps(self.json())

    def base58(self) -> str:
        # Convert the private key to base58 representation.
        return pxsol.base58.encode(self.p)

    @classmethod
    def base58_decode(cls, data: str) -> PriKey:
        # Convert the base58 representation to private key.
        return PriKey(pxsol.base58.decode(data))

    def hex(self) -> str:
        # Convert the private key to hex representation.
        return self.p.hex()

    @classmethod
    def hex_decode(cls, data: str) -> PriKey:
        # Convert the hex representation to private key.
        return PriKey(bytearray.fromhex(data))

    def int(self) -> int:
        # Convert the private key to u256 number, in big endian.
        return int.from_bytes(self.p)

    @classmethod
    def int_decode(cls, data: int) -> PriKey:
        # Convert the u256 number to private key, in big endian.
        return PriKey(bytearray(data.to_bytes(32)))

    def json(self) -> str:
        return self.base58()

    def pubkey(self) -> PubKey:
        # Get the eddsa public key corresponding to the private key.
        return PubKey(pxsol.ed25519_eddsa.pubkey(self.p))

    @classmethod
    def random(cls) -> PriKey:
        return PriKey(bytearray(secrets.token_bytes(32)))

    def sign(self, data: bytearray) -> bytearray:
        # Sign a message of arbitrary length. Unlike secp256k1, the resulting signature is deterministic.
        return pxsol.ed25519_eddsa.sign(self.p, data)

    def wif(self) -> str:
        # Convert the private key to wallet import format. This is the format supported by most third-party wallets.
        pubkey = self.pubkey()
        return pxsol.base58.encode(self.p + pubkey.p)

    @classmethod
    def wif_decode(cls, data: str) -> PriKey:
        # Convert the wallet import format to private key. This is the format supported by most third-party wallets.
        pripub = pxsol.base58.decode(data)
        prikey = PriKey(pripub[:32])
        pubkey = PubKey(pripub[32:])
        assert prikey.pubkey() == pubkey
        return prikey


class PubKey:
    # Solana's public key is a 32-byte array. The base58 representation of the public key is also referred to as the
    # address.

    def __init__(self, p: bytearray) -> None:
        assert isinstance(p, bytearray)
        assert len(p) == 32
        self.p = p

    def __eq__(self, other) -> bool:
        return self.p == other.p

    def __hash__(self) -> int:
        return self.int()

    def __repr__(self) -> str:
        return json.dumps(self.json())

    def base58(self) -> str:
        # Convert the public key to base58 representation.
        return pxsol.base58.encode(self.p)

    @classmethod
    def base58_decode(cls, data: str) -> PubKey:
        # Convert the base58 representation to public key.
        return PubKey(pxsol.base58.decode(data))

    def derive(self, seed: bytearray, host: PubKey) -> PubKey:
        # Create new pubkey with seed and host.
        data = bytearray()
        data.extend(self.p)
        data.extend(seed)
        data.extend(host.p)
        assert not data.endswith(bytearray('ProgramDerivedAddress'.encode()))
        return PubKey(bytearray(hashlib.sha256(data).digest()))

    def derive_pda(self, seed: bytearray) -> tuple[PubKey, int]:
        # Program Derived Address (PDA). PDAs are addresses derived deterministically using a combination of
        # user-defined seeds, a bump seed, and a program's ID.
        # See: https://solana.com/docs/core/pda
        data = bytearray()
        data.extend(seed)
        data.append(0xff)
        data.extend(self.p)
        data.extend(bytearray('ProgramDerivedAddress'.encode()))
        for i in range(255, -1, -1):
            data[len(seed)] = i
            hash = bytearray(hashlib.sha256(data).digest())
            # The pda should fall off the ed25519 curve.
            if not pxsol.ed25519_eddsa.pt_exists(hash):
                return PubKey(hash), i
        raise Exception

    def hex(self) -> str:
        # Convert the public key to hex representation.
        return self.p.hex()

    @classmethod
    def hex_decode(cls, data: str) -> PubKey:
        # Convert the hex representation to public key.
        return PubKey(bytearray.fromhex(data))

    def int(self) -> int:
        # Convert the public key to u256 number, in big endian.
        return int.from_bytes(self.p)

    @classmethod
    def int_decode(cls, data: int) -> PubKey:
        # Convert the u256 number to public key, in big endian.
        return PubKey(bytearray(data.to_bytes(32)))

    def json(self) -> str:
        return self.base58()
