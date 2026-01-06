#!/usr/bin/env python3
"""
Generador de SECRET_KEY para Flask
"""
import secrets

if __name__ == '__main__':
    secret_key = secrets.token_hex(32)
    print("=" * 60)
    print("SECRET_KEY generada para Flask")
    print("=" * 60)
    print(f"\n{secret_key}\n")
    print("Copia esta clave y agrégala a tu archivo .env:")
    print(f"SECRET_KEY={secret_key}")
    print("=" * 60)
