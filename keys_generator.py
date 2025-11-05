import ecdsa

def generate_keys():
    # Generate a new ECDSA private key
    private_key = ecdsa.SigningKey.generate(curve=ecdsa.SECP256k1)

    # Get the corresponding public key
    public_key = private_key.get_verifying_key()

    private_key_string = private_key.to_string().hex()
    public_key_string = public_key.to_string().hex()

    return private_key_string, public_key_string

def sign_data(private_key_str, data):
    # Sign the data using the private key
    private_key = keys_from_strings(private_key_str)
    signature = private_key.sign(data.encode())

    return signature

def verify_signature(public_key_str, data, signature):
    # Verify the signature using the public key
    public_key = keys_from_strings(public_key_str)
    try:
        public_key.verify(signature, data.encode())
        print("Signature is valid.")
        return True
    except ecdsa.BadSignatureError:
        print("Signature is invalid.")
        return False

def keys_from_strings(key_str):
    # Convert strings back to bytes
    key_bytes = bytes.fromhex(key_str)

    # Restore private and public keys from bytes
    try:
        key = ecdsa.SigningKey.from_string(key_bytes, curve=ecdsa.SECP256k1)
    except:
        key = ecdsa.VerifyingKey.from_string(key_bytes, curve=ecdsa.SECP256k1)

    return key

# Generate keys
private_key, public_key = generate_keys()

# # Example data to sign
data_to_sign = "Hello, world!"

# # Sign the data
signature = sign_data(private_key, data_to_sign)
# print("Signature:", signature.hex())

# # Verify the signature
verification_result = verify_signature(public_key, data_to_sign, signature)
# if verification_result:
#      print("Signature is valid.")
# else:
#      print("Signature is invalid.")
