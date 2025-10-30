
import socket
import threading
import sys

HOST = '127.0.0.1'
PORT = 5000
EXPECTED_MINERS = 5


PRIMO = 997
OBJETIVO = 0      # prueba de trabajo: residuo == 0
MAX_NONCE = 36**4 - 1  # 0000-zzzz (base36 ^ 4 - 1)

def suma_ascii(texto: str) -> int:
    return sum(ord(c) for c in texto)

def broadcast_stop(conns):
    for c in conns:
        try:
            c.sendall(b"STOP\n")
        except Exception:
            pass

def client_handler(conn, addr, miner_id, connections):
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            msg = data.decode().strip()
            if msg.startswith("FOUND"):
                print(f"[SERVIDOR] Mensaje de {addr}: {msg}")
                parts = msg.split()
                if len(parts) >= 4:
                    nonce_str = parts[1]
                    n_val = parts[2]
                    hashv = parts[3]
                    hash_size_bits = (PRIMO.bit_length())  # tamaño en bits del hash simple (residuo mod primo)
                    relleno_tamaño = 4  # cuatro caracteres osea 0000 - zzzz
                    
                    print("\n--- SOLUCIÓN ENCONTRADA ---")
                    print(f"Minero: {miner_id}  Nonce: {nonce_str}  (n={n_val})  Hash: {hashv}")
                    print(f"Tamaño del hash: {hash_size_bits} bits (primo={PRIMO})")
                    print(f"Tamaño de relleno: {relleno_tamaño} caracteres (0000–zzzz)")
                    print("---------------------------\n")
                broadcast_stop(connections)
                for c in connections:
                    try:
                        c.close()
                    except:
                        pass
                print("[SERVIDOR] Cerrando servidor tras solución.")
                sys.exit(0)
    except SystemExit:
        raise
    except Exception as e:
        print(f"[SERVIDOR] Error con {addr}: {e}")

def to_base36(n):
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    s = ""
    if n == 0:
        return "0000"
    while n > 0:
        n, r = divmod(n, 36)
        s = chars[r] + s
    return s.rjust(4, '0')

def main():
    try:
        with open("mensaje.txt", "r", encoding="utf-8") as f:
            texto = f.read(100).strip()
    except FileNotFoundError:
        print("[SERVIDOR] mensaje.txt no encontrado. Crea el archivo y vuelve a ejecutar.")
        return

    ascii_sum = suma_ascii(texto)
    print(f"[SERVIDOR] Texto leido: '{texto}' (suma_ascii={ascii_sum})")
    print(f"[SERVIDOR] Espacio de nonces: 0000 .. zzzz (total = {MAX_NONCE+1})")
    print(f"[SERVIDOR] Usando primo={PRIMO} objetivo={OBJETIVO}")

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((HOST, PORT))
    s.listen(EXPECTED_MINERS)
    print(f"[SERVIDOR] Esperando {EXPECTED_MINERS} mineros en {HOST}:{PORT} ...")

    connections = []
    miner_threads = []

    for miner_id in range(1, EXPECTED_MINERS + 1):
        conn, addr = s.accept()
        print(f"[SERVIDOR] Minero {miner_id} conectado desde {addr}")
        connections.append(conn)
        t = threading.Thread(target=client_handler, args=(conn, addr, miner_id, connections), daemon=True)
        t.start()
        miner_threads.append(t)

    block = (MAX_NONCE + 1) // EXPECTED_MINERS
    for i, conn in enumerate(connections):
        start = i * block
        end = (i + 1) * block - 1
        if i == EXPECTED_MINERS - 1:
            end = MAX_NONCE

        start_b36 = to_base36(start)
        end_b36 = to_base36(end)
        payload = f"START {start} {end} {PRIMO} {OBJETIVO} {ascii_sum} {texto}\n"
        conn.sendall(payload.encode())
        print(f"[SERVIDOR] Enviado a Minero {i+1}: {start:07d}-{end:07d} -> base36: {start_b36}-{end_b36}")

    print("[SERVIDOR] Trabajo enviado. Esperando solución... (presiona Ctrl+C para detener manualmente)")

    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        print("\n[SERVIDOR] Interrumpido por teclado. Cerrando.")
    finally:
        for c in connections:
            try:
                c.close()
            except:
                pass
        s.close()

if __name__ == "__main__":
    main()
