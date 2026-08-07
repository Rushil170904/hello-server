# Custom Transport Layer over UDP for IoT Systems

## Overview

This project demonstrates how devices can communicate over the Internet using a completely custom communication protocol built on top of UDP sockets.

Instead of relying on existing protocols such as MQTT, HTTP or WebSockets, this project explores how modern networking systems work internally by implementing the communication process from scratch.

The objective is to understand how real-world IoT systems establish communication between devices located on different networks, even when Network Address Translation (NAT) is present.

This project is also the networking foundation for a future Raspberry Pi based IoT RC Car that will communicate using a custom transport and application layer protocol.

---

# Objectives

- Learn low level socket programming
- Design a custom application protocol
- Build a lightweight transport layer over UDP
- Understand packet encapsulation
- Learn how NAT works
- Implement Internet communication
- Understand UDP Hole Punching
- Use a cloud signaling server
- Build the networking layer for an IoT RC Car

---

# Why not HTTP or MQTT?

Protocols such as

- HTTP
- MQTT
- WebSockets
- Socket.IO

already solve many networking problems.

While these protocols are excellent for production systems, they hide many of the networking concepts that occur underneath.

The purpose of this project is to understand:

- packet construction
- addressing
- sockets
- transport reliability
- NAT traversal
- cloud signaling
- peer-to-peer communication

instead of relying on existing libraries.

---

# System Architecture

```

Laptop
│
│
Custom Application Layer
│
│
Custom Transport Layer
│
│
UDP Socket
│
│
Internet
│
│
Cloud Signaling Server
│
│
Peer Discovery
│
│
Internet
│
│
UDP Socket
│
│
Custom Transport Layer
│
│
Custom Application Layer
│
│
Raspberry Pi

```

---

# Project Phases

## Phase 1

Local UDP communication

```

Laptop
↓

Receiver

```

Features

- UDP sockets
- Packet transmission
- Local network communication

---

## Phase 2

Packet Encapsulation

Instead of sending

```

HELLO

```

packets are encapsulated as

```

+---------+------------+------------+-------------+
| Version | PacketType | Length     | Payload     |
+---------+------------+------------+-------------+

```

This forms the basis of a custom application protocol.

---

## Phase 3

Custom Transport Layer

The following transport features will be implemented.

- Sequence Numbers
- ACK packets
- Retransmission
- Timeouts
- Duplicate detection
- Packet ordering
- Checksum verification

This creates a lightweight reliable protocol on top of UDP.

---

## Phase 4

Cloud Signaling Server

Devices located on different networks cannot communicate directly because they are usually behind NAT.

```

Laptop
|
|
Internet
|
|
Cloud Server
|
|
Internet
|
|
Phone / Raspberry Pi

```

The cloud server performs

- Device registration
- Public IP discovery
- Port discovery
- Peer discovery

The server does **NOT** relay application data.

Its only responsibility is exchanging endpoint information.

---

## Phase 5

UDP Hole Punching

After the cloud server exchanges public addresses,

both peers attempt direct communication.

```

Laptop
\
\
Cloud Server
/
/

Raspberry Pi

↓

Peer Information Exchanged

↓

Laptop  <-----------------------> Raspberry Pi

```

Communication no longer passes through the cloud.

---

## Phase 6

IoT RC Car

Once peer communication is established,

the Raspberry Pi controls

- DC Motors
- Steering
- Camera
- Battery Monitoring
- Sensor Feedback

using the custom transport protocol.

---

# Packet Format

Each packet follows the following structure.

| Field | Size |
|--------|------|
| Version | 1 Byte |
| Packet Type | 1 Byte |
| Payload Length | 2 Bytes |
| Payload | Variable |

Example

```

+---------+------------+------------+--------------+
| 01 | 03 | 0010 | MOVE_FORWARD |
+---------+------------+------------+--------------+

```

---

# Packet Types

| Type | Description |
|------|-------------|
| 1 | HELLO |
| 2 | ACK |
| 3 | MOVE_FORWARD |
| 4 | MOVE_BACKWARD |
| 5 | TURN_LEFT |
| 6 | TURN_RIGHT |
| 7 | STOP |
| 8 | HEARTBEAT |

---

# Cloud Component

The cloud server is intentionally lightweight.

Responsibilities

- Accept client registration
- Store public endpoint information
- Exchange peer information
- Maintain active client list

The cloud server does not process application commands.

All movement commands travel directly between peers after hole punching.

---

# Repository Structure

```

project/

│

├── local_demo/

│ ├── sender.py

│ ├── receiver.py

│ └── protocol.py

│

├── cloud/

│ ├── signaling_server.py

│ ├── client.py

│ └── protocol.py

│

├── docs/

│ ├── NAT.md

│ ├── HolePunching.md

│ ├── PacketFormat.md

│ └── CloudArchitecture.md

│

├── README.md

└── LICENSE

```

---

# Future Improvements

- Encryption (AES)
- Authentication
- Device IDs
- Message fragmentation
- Congestion control
- Selective acknowledgements
- Compression
- Multiple peer support
- Video streaming
- Sensor telemetry
- Raspberry Pi GPIO integration
- Android Controller Application

---

# Technologies

- Python
- UDP Sockets
- Socket Programming
- Linux Networking
- Raspberry Pi (Planned)
- Cloud Signaling Server
- NAT Traversal
- UDP Hole Punching

---

# Learning Outcomes

This project explores concepts typically hidden behind modern networking frameworks.

Topics covered include

- Socket Programming
- Packet Encapsulation
- Custom Protocol Design
- NAT
- Carrier Grade NAT
- Public vs Private Addressing
- UDP
- Peer Discovery
- Cloud Networking
- Internet Communication
- IoT Networking
- Reliable Transport Design

---

# Future Goal

The final objective is to create an Internet-controlled Raspberry Pi RC Car that communicates using a completely custom networking stack developed from scratch.

Rather than relying on MQTT or HTTP, the vehicle will exchange commands using a custom transport and application layer built specifically for low-latency IoT communication.
