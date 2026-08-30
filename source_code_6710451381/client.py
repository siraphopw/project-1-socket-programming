import socket
import threading
import sys

HOST = '127.0.0.1'
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client.connect((HOST, PORT))
except:
    print("[ERROR] ไม่สามารถเชื่อมต่อกับ Server ได้")
    sys.exit()

def receive_messages():
    while True:
        try:
            message = client.recv(1024).decode('utf-8')
            if not message:
                break
                
            print(f"\n[RECV Protocol]: {message}") 
            
            if message.startswith("ROOM"):
                parts = message.split(' ', 2)
                if len(parts) >= 3:
                    print(f"\n[ห้อง {parts[1]}] {parts[2]}")
                    
            elif message.startswith("SYS"):
                parts = message.split(' ', 2)
                if len(parts) >= 3:
                    print(f"\n[ระบบ-ห้อง {parts[1]}] {parts[2]}")
                    
        except:
            print("\n[SYSTEM] ขาดการเชื่อมต่อจากเซิร์ฟเวอร์")
            client.close()
            break

receive_thread = threading.Thread(target=receive_messages, daemon=True)
receive_thread.start()

print("="*40)
print("วิธีการใช้งาน (พิมพ์คำสั่งตามด้านล่าง):")
print("1. ล็อกอิน: /login [ชื่อ]")
print("2. สร้างห้อง: /create [ชื่อห้อง]")
print("3. เข้าห้อง: /join [ชื่อห้อง]")
print("4. พิมพ์แชท: /msg [ชื่อห้อง] [ข้อความ]")
print("="*40)

while True:
    try:
        user_input = input("")
        if not user_input:
            continue
            
        if user_input.lower() == '/exit':
            break
            
        protocol_msg = ""
        parts = user_input.split(' ', 1)
        cmd = parts[0].lower()
        
        if cmd == '/login' and len(parts) > 1:
            protocol_msg = f"LOGIN {parts[1]}"
        elif cmd == '/create' and len(parts) > 1:
            protocol_msg = f"CREATE {parts[1]}"
        elif cmd == '/join' and len(parts) > 1:
            protocol_msg = f"JOIN {parts[1]}"
        elif cmd == '/msg' and len(parts) > 1:
            msg_parts = parts[1].split(' ', 1)
            if len(msg_parts) > 1:
                protocol_msg = f"MSG {msg_parts[0]} {msg_parts[1]}"
            else:
                print("รูปแบบผิด: /msg [ชื่อห้อง] [ข้อความ]")
                continue
        else:
            print("คำสั่งไม่ถูกต้อง หรือ ใส่ข้อมูลไม่ครบ")
            continue
            
        print(f"[SEND Protocol]: {protocol_msg}")
        client.send(protocol_msg.encode('utf-8'))
        
    except KeyboardInterrupt:
        break

client.close()