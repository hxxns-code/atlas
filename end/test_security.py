from .security import hash_password, verify_password


password = "AtlasTest123!"

hashed_password = hash_password(password)

print("===================================")
print("ATLAS PASSWORD SECURITY TEST")
print("===================================")

print("\nOriginal password:")
print(password)

print("\nGenerated hash:")
print(hashed_password)

print("\nCorrect password:")
print(
    verify_password(
        password,
        hashed_password
    )
)

print("\nIncorrect password:")
print(
    verify_password(
        "WrongPassword123!",
        hashed_password
    )
)