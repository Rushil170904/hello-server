import socket
import time
import asyncio

latency_time = 0

def create_custom_payload(protocol_version, is_sender, message_type, priority, flags, data_bits):
    timestamp = int(time.time())
    payload_bits = (
        (protocol_version & 0b111) << (1 + 2 + 32 + 2 + 2 + 4) |
        (is_sender & 0b1) << (2 + 32 + 2 + 2 + 4) |
        (message_type & 0b11) << (32 + 2 + 2 + 4) |
        (timestamp & 0xFFFFFFFF) << (2 + 2 + 4) |
        (priority & 0b11) << (2 + 4) |
        (flags & 0b11) << 4 |
        (data_bits & 0b1111)
    )
    num_bytes = (46 + 7) // 8
    return payload_bits.to_bytes(num_bytes, 'big')

def send_custom_udp_packet(sock, dest_ip, dest_port, payload):
    sock.sendto(payload, (dest_ip, int(dest_port)))
    print(f"Packet sent to {dest_ip}:{dest_port}")

def decode_latency():
    global latency_time
    print(f"Latency: {time.time() - latency_time:.4f} s")

async def send_dummy(sock, ip, port):
    global latency_time
    while True:
        payload = create_custom_payload(0b001, 1, 0b10, 0b00, 0b01, 0b1111)
        latency_time = time.time()
        send_custom_udp_packet(sock, ip, port, payload)
        await asyncio.sleep(3)  # every second

async def send_main_packets(sock, ip, port):
    while True:
        message = await asyncio.to_thread(input, "Enter message to send: ")
        payload = create_custom_payload(0b001, 1, 0b01, 0b10, 0b01, 0b1010)
        send_custom_udp_packet(sock, ip, port, payload)

async def receive_latency_packet(sock):
    loop = asyncio.get_event_loop()
    while True:
        data, _ = await loop.sock_recvfrom(sock, 1024)
        decode_latency()


async def main(ip, port):
    await asyncio.gather(
        send_main_packets(sock, ip, port),
        send_dummy(sock, ip, port),
        receive_latency_packet(sock)
    )


# -------------------- UDP Handshake --------------------
SERVER_IP = "104.197.248.123"
SERVER_PORT = 12345

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setblocking(False)  # ✅ only non-blocking mode for asyncio

# Do NOT use sock.settimeout() here

sock.sendto(b"Hi server", (SERVER_IP, SERVER_PORT))

# Temporary blocking mode just for handshake
sock.settimeout(30)

data, _ = sock.recvfrom(1024)    
msg = data.decode()
# Back to non-blocking before starting asyncio
sock.setblocking(False)

try:
    if msg == "RELAY":
        print("Relay enabled with custom protocol")
        asyncio.run(main(SERVER_IP, SERVER_PORT))
    else:
        dest_ip, dest_port = msg.split(":")
        for i in range(10):
            payload = create_custom_payload(0b001, 1, 0b11, 0b00, 0b01, 0b1111)
            send_custom_udp_packet(sock, dest_ip,dest_port, payload)
            print("Sending dummy packets")
            time.sleep(0.2)  # every second
        print(f"Peer to peer enabled → {dest_ip}:{dest_port}")
        asyncio.run(main(dest_ip, dest_port))
except KeyboardInterrupt:
    print("\nExiting gracefully...")
    sock.close()
