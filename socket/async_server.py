import socket
import select

class SimpleChatServer:
    def __init__(self, host='0.0.0.0', port=8082):
        # Настройки сервера (принимать подключения со всех интерфейсов)
        self.host = host
        self.port = port
        self.sockets_list = []  # Список всех отслеживаемых сокетов
        self.clients = {}  # Словарь сокет -> данные клиента (имя, адрес)
        
    def start(self):
        # Создание TCP серверного сокета
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Переиспользование порта
        self.server_socket.bind((self.host, self.port))  # Привязка сокета к адресу и порту
        self.server_socket.listen()  # Начало прослушивания входящих подключений
        self.sockets_list = [self.server_socket]  # Добавляем серверный сокет в список для отслеживания
        
        print(f"Chat server started on {self.host}:{self.port}")

        while True:
            # Используем select для мониторинга сокетов (неблокирующая операция)
            read_sockets, _, exception_sockets = select.select(self.sockets_list, [], self.sockets_list)
            
            # Обработка сокетов, готовых для чтения
            for notified_socket in read_sockets:
                if notified_socket == self.server_socket:
                    # Новое подключение - принимаем клиента
                    client_socket, client_address = self.server_socket.accept()
                    self.sockets_list.append(client_socket)  # Добавляем в список для отслеживания
                    self.clients[client_socket] = {"name": "Unknown", "address": client_address}
                    print(f"New connection from {client_address}")
                    
                else:
                    # Сообщение от существующего клиента
                    try:
                        message = notified_socket.recv(1024)  # Чтение данных (максимум 1024 байта)
                        if message:
                            client_data = self.clients[notified_socket]
                            
                            if client_data["name"] == "Unknown":
                                # Первое сообщение - это имя пользователя
                                requested_name = message.decode('utf-8').strip()
                                
                                # Проверка уникальности имени
                                if self.is_name_taken(requested_name):
                                    # Имя занято - отправляем ошибку и отключаем клиента
                                    error_message = "NAME_TAKEN"
                                    client_socket.send(error_message.encode('utf-8'))
                                    self.remove_client(notified_socket)
                                    continue
                                
                                # Имя свободно - сохраняем и авторизуем пользователя
                                client_data["name"] = requested_name
                                print(f"User set name: {client_data['name']}")
                                
                                # Отправляем новому пользователю список онлайн-участников
                                online_list = self.get_online_users_list()
                                client_socket.send(online_list.encode('utf-8'))
                                
                                # Уведомляем всех о новом участнике
                                self.broadcast(f"{client_data['name']} присоединился к чату!", notified_socket)
                            else:
                                # Обычное сообщение чата - пересылаем всем участникам
                                full_message = f"{client_data['name']}: {message.decode('utf-8')}"
                                print(f"Broadcasting: {full_message}")
                                self.broadcast(full_message, notified_socket)
                        else:
                            # Клиент отключился (пустое сообщение)
                            self.remove_client(notified_socket)
                    except:
                        # Ошибка при чтении - отключаем проблемного клиента
                        self.remove_client(notified_socket)
            
            # Обработка сокетов с ошибками
            for notified_socket in exception_sockets:
                self.remove_client(notified_socket)
    
    def is_name_taken(self, name):
        """Проверяет, не занято ли имя другим пользователем"""
        for client_data in self.clients.values():
            if client_data["name"] == name:
                return True
        return False
    
    def broadcast(self, message, exclude_socket=None):
        """Рассылает сообщение всем подключенным клиентам, кроме исключенного"""
        message_bytes = (message + "\n").encode('utf-8')
        for client_socket in self.clients:
            # Не отправляем отправителю и неподтвержденным клиентам
            if client_socket != exclude_socket and self.clients[client_socket]["name"] != "Unknown":
                try:
                    client_socket.send(message_bytes)
                except:
                    # Ошибка отправки - удаляем клиента
                    self.remove_client(client_socket)

    def get_online_users_list(self):
        """Возвращает строку с списком онлайн-пользователей"""
        online_users = []
        for client_data in self.clients.values():
            if client_data["name"] != "Unknown":  # Только авторизованные пользователи
                online_users.append(client_data["name"])
        
        if online_users:
            return "В чате: " + ", ".join(online_users)
        else:
            return "В чате пока никого нет"
    
    def remove_client(self, client_socket):
        """Удаление клиента из системы и уведомление остальных"""
        if client_socket in self.sockets_list:
            self.sockets_list.remove(client_socket)
        if client_socket in self.clients:
            name = self.clients[client_socket]["name"]
            print(f"Client {name} disconnected")
            if name != "Unknown":
                self.broadcast(f"{name} покинул чат")  # Уведомляем о выходе
            del self.clients[client_socket]  # Удаляем из словаря клиентов
        client_socket.close()  # Закрываем сокет

if __name__ == "__main__":
    server = SimpleChatServer()
    server.start()  
