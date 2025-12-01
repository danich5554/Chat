import socket
from dataclasses import dataclass
import select
    
def read_all(conn):
    timeout = 5  
    ready_sockets, _, _ = select.select(
        [conn], [], [], timeout
    )

    if ready_sockets:
        data = conn.recv(1024)
        return (data).decode('utf-8')
    else:
        return ""

servername, port = "127.0.0.1", 8082

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  
sock.connect((servername, port))

print("enter your name: ")
name = input()
 
sock.send(name.encode('utf-8'))

while (True):
    print(read_all(sock))
    
    print("enter your message: ")
    msg = input()
    sock.send(msg.encode('utf-8')) 

client_socket.close()  
