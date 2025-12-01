#include "chatserver.h"

ChatServer::ChatServer(QObject* parent) : QObject(parent) {
  tcpServer = new QTcpServer(this);

  connect(tcpServer, SIGNAL(newConnection()), this, SLOT(process_connection()));

  if (!tcpServer->listen(QHostAddress::Any, 8082)) {
    throw std::runtime_error("Unable to start the server: " +
                             tcpServer->errorString().toStdString());
  } else {
    qDebug() << tcpServer->isListening() << "TCPSocket listen on port";
  }
}

void ChatServer::process_connection() {
  QTcpSocket* clientSocket = tcpServer->nextPendingConnection();
  int sock_id = clientSocket->socketDescriptor();

  qDebug() << QString::fromUtf8("connect new user #") +
                  QString::number(sock_id);

  socket2User[clientSocket] = UserData("", UserData::State::NotAuth, sock_id);

  connect(clientSocket, SIGNAL(readyRead()), this, SLOT(process_input()));
}

void ChatServer::send_all_active_users(QString message) {
  for (auto& x : socket2User) {
    if (x.second.state != UserData::State::Active)
      continue;
    x.first->write(message.toUtf8());
  }
}

void ChatServer::process_input() {
  QTcpSocket* clientSocket = (QTcpSocket*)sender();

  QString message = clientSocket->readAll();

  UserData& user = socket2User[clientSocket];
  if (user.state == UserData::State::NotAuth) {
    user.state = UserData::State::Active;
    user.name = message.toStdString();

    qDebug() << "user #" << user.sock_id << " set name "
             << QString::fromStdString(user.name);
    return;
  }

  qDebug() << "user #" << user.sock_id << " send message" << message;

  send_all_active_users(QDateTime::currentDateTime().toString() + ": " +
                        QString::fromStdString(user.name) + " << " + message);
}
