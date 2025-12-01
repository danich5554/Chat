import socket
from dataclasses import dataclass 

servername, port = "127.0.0.1", 8082

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  
sock.connect((servername, port))

#print("enter your name: ")
#name = input()
name = "Petr"
 
sock.send(name.encode('utf-8'))

sock.send("hello".encode('utf-8')) # bug :)

msgFromServer = sock.recv(1024).decode('utf-8')
print("msg from server: " + msgFromServer)

# Закрытие соединения  
#client_socket.close()  
