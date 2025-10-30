
import socket
import multiprocessing
import time

HOST = '127.0.0.1'
PORT = 5000

def to_base36(n):
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    s = ""
    if n == 0:
        return "0000"
    while n > 0:
        n, r = divmod(n, 36)
        s = chars[r] + s
    return s.rjust(4, '0')

def worker_process(worker_index):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((HOST, PORT))
        data = s.recv(8192).decode().strip()
        if not data:
            print(f"[Worker {worker_index}] Sin datos. Saliendo.")
            s.close()
            return
        parts = data.split(" ", 6)
        if parts[0] != "START":
            print(f"[Worker {worker_index}] Instrucción desconocida: {data}")
            s.close()
            return
        start = int(parts[1]); end = int(parts[2])
        primo = int(parts[3]); objetivo = int(parts[4])
        ascii_sum = int(parts[5])
        texto = parts[6] if len(parts) >= 7 else ""
        print(f"[Worker {worker_index}] Rango: {start} - {end}  (total {end-start+1} pruebas). Iniciando...")

        s.settimeout(0.001)  
        for n in range(start, end + 1):
            # hash 
            h = (ascii_sum + n) % primo
            nonce_str = to_base36(n)
            if h == objetivo:
                msg = f"FOUND {nonce_str} {n} {h}\n"
                try:
                    s.sendall(msg.encode())
                    print(f"[Worker {worker_index}] ¡Encontrado! nonce={nonce_str} (n={n}) hash={h} -> enviado al servidor.")
                except Exception as e:
                    print(f"[Worker {worker_index}] Error enviando FOUND: {e}")
                try:
                    while True:
                        more = s.recv(1024).decode().strip()
                        if not more:
                            break
                        if "STOP" in more:
                            print(f"[Worker {worker_index}] STOP recibido. Saliendo.")
                            s.close()
                            return
                except Exception:
                    pass
                break
            try:
                maybe = s.recv(1024).decode().strip()
                if "STOP" in maybe:
                    print(f"[Worker {worker_index}] STOP recibido (chequeo). Saliendo.")
                    s.close()
                    return
            except Exception:
                pass

        print(f"[Worker {worker_index}] Rango terminado sin encontrar. Esperando STOP para cerrar.")
        try:
            s.settimeout(None)
            while True:
                more = s.recv(1024).decode().strip()
                if not more:
                    break
                if "STOP" in more:
                    print(f"[Worker {worker_index}] STOP recibido final. Saliendo.")
                    break
        except Exception:
            pass
        s.close()
    except Exception as e:
        print(f"[Worker {worker_index}] Error: {e}")

def main():
    procs = []
    for i in range(5):
        p = multiprocessing.Process(target=worker_process, args=(i+1,))
        p.start()
        procs.append(p)
        time.sleep(0.1)  
    print("[Manager] 5 workers iniciados.")
    for p in procs:
        p.join()
    print("[Manager] Todos los workers terminaron.")

if __name__ == "__main__":
    main()
