

def relay_mode(client_a, client_b):
    """Relay messages bidirectionally between two clients on the same NAT."""
    print("Same NAT → relay mode")
    sock.sendto(b"RELAY", client_a[0])
    sock.sendto(b"RELAY", client_b[0])

    while True:
        data, addr = sock.recvfrom(1024)

        # Relay from A → B
        if addr == client_a[0]:
            print(f"Relaying from {addr} to {client_b[0]}: {data}")
            sock.sendto(data, client_b[0])

        # Relay from B → A
        elif addr == client_b[0]:
            print(f"Relaying from {addr} to {client_a[0]}: {data}")
            sock.sendto(data, client_a[0])

        else:
            print(f"Ignoring data from unknown addr {addr}")


while True:
    data, addr = sock.recvfrom(1024)
    try:
                print(f"Received from {addr}: {data.decode()}")
    except UnicodeDecodeError:
                print(f"Received from {addr}: {data.hex()} (binary data)")


    # Register new client if not already
    if addr not in [c[0] for c in clients]:
        public_ip, public_port = addr
        clients.append((addr, public_ip, public_port))
        print(f"Registered client: {addr}")

    # Once two clients are connected
    if len(clients) == 2:
        client_a, client_b = clients

        # Same public IP → relay mode (bidirectional)
        if client_a[1] == client_b[1]:
            relay_mode(client_a,client_b)
        else:
            # Different NATs → hole punching mode
            print("Different NATs → hole punching mode")

            # Tell client A about client B
            sock.sendto(f"{client_b[1]}:{client_b[2]}".encode(), client_a[0])

            # Tell client B about client A
            sock.sendto(f"{client_a[1]}:{client_a[2]}".encode(), client_b[0])

        # Reset for next pair
        clients = []
