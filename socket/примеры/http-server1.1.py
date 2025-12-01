import socket

maxClients = 1
hostname, port = "127.0.0.1", 8082

def msg_with_http1_1_prefix(msg):
    leght = len(msg)
    return """HTTP/1.1 200 OK
Date: Thu, 29 Jul 2021 19:20:01 GMT
Content-Type: text/html; charset=utf-8
Content-Length: """ + str(leght+20) + """
Connection: close
Server: gunicorn/19.9.0
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true

<html lang="ru-RU">
""" + msg

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)            
server.bind((hostname, port))
server.listen(maxClients)
 
print("Server starts")

while (True):
    connection, addr = server.accept()

    print("connection: ", connection)
    print("client address: ", addr)

    req = connection.recv(1024).decode('utf-8')
    print(req)

    
     
    message = """
<html lang="ru-RU">
<head>
	<meta charset="utf-8" />
	<meta name="viewport" content="width=device-width, initial-scale=1.0">

	<title>Hello world</title>
</head>

<body>
    Hello world
</body>
</html>
"""
    connection.sendall(msg_with_http1_1_prefix(message).encode('utf-8'))    
    connection.close()
 
print("Server ends")
server.close()
