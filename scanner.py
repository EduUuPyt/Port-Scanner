import socket
import threading
from datetime import datetime

SERVICES = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    5432: "PostgreSQL",
    6379: "Redis",
    8080: "HTTP-Alt",
    8443: "HTTPS-Alt",
    27017: "MongoDB",
}

open_ports = []
lock = threading.Lock()


def scan_port(host, port, timeout):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        if result == 0:
            service = SERVICES.get(port, "Unknown")
            with lock:
                open_ports.append((port, service))
        sock.close()
    except Exception:
        pass


def scan(host, start_port, end_port, timeout=1):
    print("-" * 50)
    print(f"  Target:   {host}")
    print(f"  Ports:    {start_port} - {end_port}")
    print(f"  Started:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)

    threads = []
    for port in range(start_port, end_port + 1):
        t = threading.Thread(target=scan_port, args=(host, port, timeout))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"\n{'PORT':<10} {'SERVICE':<15} {'STATUS'}")
    print("-" * 35)

    if open_ports:
        for port, service in sorted(open_ports):
            print(f"{port:<10} {service:<15} OPEN")
    else:
        print("No open ports found.")

    print("-" * 35)
    print(f"\nScan complete. {len(open_ports)} open port(s) found.")
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    print("\n====== Port Scanner ======\n")
    host = input("Enter target host (ex: 127.0.0.1): ").strip()
    start = int(input("Start port (ex: 1): ").strip())
    end = int(input("End port (ex: 1024): ").strip())

    try:
        host = socket.gethostbyname(host)
    except socket.gaierror:
        print("\n[ERROR] Invalid host.")
        exit()

    scan(host, start, end)
