import socket
import time

SERVER_IP = "104.197.248.123"
SERVER_PORT = 12345
lastReceivedTimestamp = 0
isConnected = False

def create_custom_payload(protocol_version, is_sender, message_type, priority, flags, data_bits):
    global lastReceivedTimestamp
    timestamp = int(time.time())
    payload_bits = (
        (protocol_version & 0b111) << (1 + 2 + 32 + 2 + 2 + 4) |
        (is_sender & 0b1) << (2 + 32 + 2 + 2 + 4) |
        (timestamp & 0xFFFFFFFF) << (2 + 2 + 4) |
        (priority & 0b11) << (2 + 4) |
        (flags & 0b11) << 4 |
        (data_bits & 0b1111)
    )
    num_bytes = (46 + 7) // 8
    if timestamp > lastReceivedTimestamp:
        return payload_bits.to_bytes(num_bytes, 'big')

def send_custom_udp_packet(sock, dest_ip, dest_port, payload):
    sock.sendto(payload, (dest_ip, int(dest_port)))
   

def decode_custom_payload(data: bytes, ip, port):
    payload_bits = int.from_bytes(data, byteorder='big')

    data_bits = payload_bits & 0b1111
    flags = (payload_bits >> 4) & 0b11
    priority = (payload_bits >> 6) & 0b11
    timestamp = (payload_bits >> 8) & 0xFFFFFFFF
    message_type = (payload_bits >> 40) & 0b11
    is_sender = (payload_bits >> 42) & 0b1
    protocol_ver = (payload_bits >> 43) & 0b111

    if message_type == 0b10:  # latency packet
        
        payload = create_custom_payload(0b001, 0, 0b10, 0b00, 0b01, 0b1111)
        send_custom_udp_packet(sock, ip, port, payload)

    if message_type == 0b01:
  
        if(data_bits == 0b0000):
            print("Turning Left       |||| ","Flag : ",flags,"  messageType : ",message_type, " ControlBits : ",data_bits)
        elif(data_bits == 0b0001):
            print("Neutral            |||| ","Flag : ",flags,"  messageType : ",message_type, " ControlBits : ",data_bits)
        elif(data_bits == 0b0010):
            print("Turning Right      |||| ","Flag : ",flags,"  messageType : ",message_type, " ControlBits : ",data_bits)
        elif(data_bits == 0b0011):
            print("Moving             |||| ","Flag : ",flags,"  messageType : ",message_type, " ControlBits : ",data_bits)
        elif(data_bits == 0b0100):
            print("Brake              |||| ","Flag : ",flags,"  messageType : ",message_type, " ControlBits : ",data_bits)
        return {
            "protocolVersion": protocol_ver,
            "isSender": is_sender,
            "messageType": message_type,
            "timestamp": timestamp,
            "priority": priority,
            "flags": flags,
            "dataBits": data_bits,
        }
    else:
        return {
            
            "flags" : flags
        }

while True:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(b"Hi server", (SERVER_IP, SERVER_PORT))
    sock.settimeout(10)

    last_keepalive = time.time()

    while True:
        if time.time() - last_keepalive > 20:
            sock.sendto(b"KEEPALIVE", (SERVER_IP, SERVER_PORT))
            last_keepalive = time.time()

        try:
            data, addr = sock.recvfrom(1024)
            msg = data.decode()
            if msg:
                print(f"Got peer info: {msg}")
                break
        except socket.timeout:
            print("Still waiting for peer info...")

    msg = data.decode()

    if msg == "RELAY":
        print("Relay mode enabled. Receiving via server.")
        while True:
            data, addr = sock.recvfrom(1024)
            decoded = decode_custom_payload(data, SERVER_IP, SERVER_PORT)
        

    else:
        sock.settimeout(60)
        peer_ip, peer_port = msg.split(":")
        peer_port = int(peer_port)
        print(f"P2P mode. Peer: {peer_ip}:{peer_port}")

        payload = create_custom_payload(0b001, 1, 0b10, 0b00, 0b01, 0b1111)
        send_custom_udp_packet(sock, peer_ip, peer_port, payload)
        print("Sending dummy packets")

        while True:
            try:
                data, addr = sock.recvfrom(1024)
                decoded = decode_custom_payload(data, peer_ip, peer_port)
                if decoded.get("flags") == 3:
                    print("Disconnecting......")
                    print("Reconnecting.......")
                    sock.close()
                    # break from inner loop to restart outermost connection
                    break

            except Exception as e:
                print("Error:", e)
                sock.close()
                break
