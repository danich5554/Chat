import socket
from dataclasses import dataclass
import selectors
 
@dataclass
class UserConnection:  
    name: str  
    sock: socket

hostname, port = "127.0.0.1", 8082
connections = [UserConnection("",0)]*2

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)            
server.bind((hostname, port))
server.listen(2)

(connections[0].sock, _) = server.accept()
print("connect user 0: ", connections[0].sock)
connections[0].name = connections[0].sock.recv(1024).decode('utf-8')
print("user 0 set name: ", connections[0].name)

(connections[1].sock, _) = server.accept()
print("connect user 1: ", connections[1].sock)
connections[1].name = connections[1].sock.recv(1024).decode('utf-8')
print("user 1 set name: ", connections[1].name)

msg = "server ready, " + connections[0].name + " and " + connections[1].name + " in chat"
print(msg)
for i  in range(2):
    print(f"start send msg to {i}-user")
    connections[i].sock.send(msg.encode('utf-8'))
    print(f"finish send msg to {i}-user")
             
print("Server ends")
server.close()
