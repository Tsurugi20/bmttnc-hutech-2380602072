
import os
import rsa


class RSACipher:

    def __init__(self):
        self.key_folder = os.path.join(
            os.path.dirname(__file__), "keys"
        )

        os.makedirs(self.key_folder, exist_ok=True)

        self.public_key_path = os.path.join(
            self.key_folder, "publicKey.pem"
        )

        self.private_key_path = os.path.join(
            self.key_folder, "privateKey.pem"
        )

    def generate_keys(self):
        public_key, private_key = rsa.newkeys(2048)

        with open(self.public_key_path, "wb") as f:
            f.write(public_key.save_pkcs1("PEM"))

        with open(self.private_key_path, "wb") as f:
            f.write(private_key.save_pkcs1("PEM"))

    def load_keys(self):
        with open(self.private_key_path, "rb") as f:
            private_key = rsa.PrivateKey.load_pkcs1(f.read())

        with open(self.public_key_path, "rb") as f:
            public_key = rsa.PublicKey.load_pkcs1(f.read())

        return private_key, public_key

    def encrypt(self, message, public_key):
        message_bytes = message.encode("utf-8")
        return rsa.encrypt(message_bytes, public_key)

    def decrypt(self, ciphertext, private_key):
        decrypted = rsa.decrypt(ciphertext, private_key)
        return decrypted.decode("utf-8")

    def sign(self, message, private_key):
        message_bytes = message.encode("utf-8")
        return rsa.sign(message_bytes, private_key, "SHA-256")

    def verify(self, message, signature, public_key):
        message_bytes = message.encode("utf-8")

        try:
            rsa.verify(message_bytes, signature, public_key)
            return True
        except rsa.VerificationError:
            return False
