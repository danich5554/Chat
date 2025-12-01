#ifndef CHATSERVER_H
#define CHATSERVER_H

#include <QByteArray>
#include <QDebug>
#include <QObject>
#include <QTcpServer>
#include <QTcpSocket>
#include <QtNetwork>
#include <map>

namespace Ui {
class MainWindow;
}

struct UserData {
  std::string name;
  enum class State { NotAuth, Active } state;
  int sock_id;  // not using

  UserData(std::string _name, State _state, int _sock_id)
      : name(_name), state(_state), sock_id(_sock_id) {}
  UserData() : name(""), state(State::NotAuth), sock_id(-1) {}
};

class ChatServer : public QObject {
  Q_OBJECT

 public:
  explicit ChatServer(QObject* parent = 0);

 private:
  void send_all_active_users(QString message);

 private slots:
  void process_connection();
  void process_input();

 private:
  Ui::MainWindow* ui;
  QTcpServer* tcpServer;
  std::map<QTcpSocket*, UserData> socket2User;
};

#endif // CHATSERVER_H
