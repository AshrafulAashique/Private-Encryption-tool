import tkinter as tk
from tkinter import messagebox
import hashlib
import uuid
import json
import os
import base64

VAULT_FILE = "vault.json"

# Generate a key from device MAC + user-supplied code
def generate_key(salt):
    device_id = str(uuid.getnode())
    combined = device_id + salt
    return hashlib.sha256(combined.encode()).digest()

# XOR encryption (symmetric)
def xor_encrypt_decrypt(text, key):
    text_bytes = text.encode()
    encrypted = bytes([b ^ key[i % len(key)] for i, b in enumerate(text_bytes)])
    return base64.b64encode(encrypted).decode()

def xor_decrypt(encrypted_text, key):
    encrypted_bytes = base64.b64decode(encrypted_text)
    decrypted = bytes([b ^ key[i % len(key)] for i, b in enumerate(encrypted_bytes)])
    return decrypted.decode()

# Save password
def save_password():
    name = entry_name.get().strip()
    password = entry_password.get().strip()
    salt = entry_salt.get().strip()

    if not all([name, password, salt]):
        messagebox.showerror("Error", "All fields are required.")
        return

    key = generate_key(salt)
    encrypted = xor_encrypt_decrypt(password, key)

    data = {}
    if os.path.exists(VAULT_FILE):
        with open(VAULT_FILE, "r") as f:
            data = json.load(f)

    data[name] = encrypted

    with open(VAULT_FILE, "w") as f:
        json.dump(data, f, indent=4)

    messagebox.showinfo("Saved", f"Password for '{name}' saved.")
    entry_name.delete(0, tk.END)
    entry_password.delete(0, tk.END)
    entry_salt.delete(0, tk.END)

# Load password
def load_password():
    name = entry_name.get().strip()
    salt = entry_salt.get().strip()

    if not all([name, salt]):
        messagebox.showerror("Error", "Service name and code are required.")
        return

    if not os.path.exists(VAULT_FILE):
        messagebox.showerror("Error", "No passwords saved yet.")
        return

    with open(VAULT_FILE, "r") as f:
        data = json.load(f)

    if name not in data:
        messagebox.showerror("Not Found", f"No password found for '{name}'.")
        return

    try:
        key = generate_key(salt)
        decrypted = xor_decrypt(data[name], key)
        messagebox.showinfo("Password", f"Password: {decrypted}")
    except Exception as e:
        messagebox.showerror("Error", "Failed to decrypt. Wrong code or device.")

# GUI
root = tk.Tk()
root.title("🔐 LocalCrypt Keeper (Lite)")
root.geometry("400x250")
root.resizable(False, False)

tk.Label(root, text="Service Name:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
entry_name = tk.Entry(root, width=30)
entry_name.grid(row=0, column=1)

tk.Label(root, text="Password:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
entry_password = tk.Entry(root, width=30, show="*")
entry_password.grid(row=1, column=1)

tk.Label(root, text="Decryption Code:").grid(row=2, column=0, padx=10, pady=10, sticky="e")
entry_salt = tk.Entry(root, width=30, show="*")
entry_salt.grid(row=2, column=1)

tk.Button(root, text="💾 Save Password", command=save_password, bg="lightgreen").grid(row=3, column=0, columnspan=2, pady=10)
tk.Button(root, text="🔓 Load Password", command=load_password, bg="lightblue").grid(row=4, column=0, columnspan=2)

root.mainloop()
