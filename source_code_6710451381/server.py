import socket
import threading

HOST = '127.0.0.1'
PORT = 5000

clients = {}
rooms = {}

def broadcast_to_room(room_name, message, exclude_socket=None):
    if room_name in rooms:
        for client_socket in rooms[room_name]:
            if client_socket != exclude_socket:
                try:
                    client_socket.send(message.encode('utf-8'))
                except:
                    pass

def handle_client(client_socket, address):
    print(f"[SYSTEM] Client {address} เชื่อมต่อเข้ามาแล้ว")
    
    while True:
        try:
            raw_message = client_socket.recv(1024).decode('utf-8') 
            if not raw_message:
                break
                
            print(f"[RECV from {address}]: {raw_message}") 
            

            parts = raw_message.split(' ', 1)
            command = parts[0]
            
            if command == 'LOGIN':
                username = parts[1]
                if username in clients.values():
                    client_socket.send("409 CONFLICT_NAME".encode('utf-8'))
                    print(f"[SEND to {address}]: 409 CONFLICT_NAME")
                else:
                    clients[client_socket] = username
                    client_socket.send("200 OK_LOGIN".encode('utf-8'))
                    print(f"[SEND to {address}]: 200 OK_LOGIN")
                    
            elif command == 'CREATE':
                room_name = parts[1]
                if room_name in rooms:
                    client_socket.send("409 CONFLICT_ROOM".encode('utf-8'))
                    print(f"[SEND to {address}]: 409 CONFLICT_ROOM")
                else:
                    rooms[room_name] = [] # สร้างห้องว่างๆ
                    client_socket.send("200 OK_CREATE".encode('utf-8'))
                    print(f"[SEND to {address}]: 200 OK_CREATE")
                    
            elif command == 'JOIN':
                room_name = parts[1]
                if room_name in rooms:
                    if client_socket not in rooms[room_name]:
                        rooms[room_name].append(client_socket)
                    client_socket.send("200 OK_JOIN".encode('utf-8'))
                    print(f"[SEND to {address}]: 200 OK_JOIN")
                    
                    username = clients.get(client_socket, "Unknown")
                    sys_msg = f"SYS {room_name} {username} joined the room."
                    broadcast_to_room(room_name, sys_msg, exclude_socket=client_socket)
                else:
                    client_socket.send("404 ROOM_NOT_FOUND".encode('utf-8'))
                    print(f"[SEND to {address}]: 404 ROOM_NOT_FOUND")

            elif command == 'MSG':
                msg_parts = parts[1].split(' ', 1)
                if len(msg_parts) < 2:
                    continue
                room_name, text = msg_parts[0], msg_parts[1]
                
                if room_name in rooms and client_socket in rooms[room_name]:
                    client_socket.send("200 OK_MSG".encode('utf-8'))
                    print(f"[SEND to {address}]: 200 OK_MSG")
                    
                    username = clients.get(client_socket, "Unknown")
                    room_msg = f"ROOM {room_name} {username}: {text}"
                    broadcast_to_room(room_name, room_msg, exclude_socket=client_socket)
                else:
                    client_socket.send("403 FORBIDDEN".encode('utf-8'))
                    print(f"[SEND to {address}]: 403 FORBIDDEN")
                    
        except Exception as e:
            break

    if client_socket in clients:
        username = clients[client_socket]
        for room_name, members in rooms.items():
            if client_socket in members:
                members.remove(client_socket)
                broadcast_to_room(room_name, f"SYS {room_name} {username} left.")
        del clients[client_socket]
        
    print(f"[SYSTEM] Client {address} ขาดการเชื่อมต่อ")
    client_socket.close()

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[SYSTEM] Multi-Room Server เปิดแล้วที่ {HOST}:{PORT}")
    print("[SYSTEM] รอการเชื่อมต่อจาก Clients...")

    while True:
        client_socket, address = server.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket, address))
        thread.start()

start_server()