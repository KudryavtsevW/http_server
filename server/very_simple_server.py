import sys
import socket
import logging
import time
import os
#logging.basicConfig(level=logging.INFO, filename='log_server.log', filemode='w')
def setup_logger():
     formatter = logging.Formatter(
             '%(asctime)s.%(msecs)03d| SERVER | %(levelname)s | %(message)s',
         datefmt='%Y-%m-%d %H:%M:%S'
     )

     # Создаем обработчик для файла
     file_handler = logging.FileHandler('log_server.log', mode='w', encoding='utf-8')
     file_handler.setFormatter(formatter)

     # Создаем логгер и добавляем обработчик
     logger = logging.getLogger('client_logger')
     logger.setLevel(logging.INFO)
     logger.addHandler(file_handler)

     return logger


class Server:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        setup_logger()
        self.logger = logging.getLogger('client_logger')
        self.requests = ['GET']
        self.actual_version = 'HTTP/1.0'
        self.versions = ['HTTP/1.0', 'HTTP/1.1']


    def handle_get(path):
        if path == '/' or path == 'index.html':
            path = 'index.html'
            if not os.path.exists(path):
                return 500, 'file index.html not found'
            source =  ''
            with open(path, 'r') as file:
                source = file.readlines()


    def handle_receive(self, recv, addr):
        self.logger.info(f'Сообщение от {addr} получено: {recv}')
        recv_arguments = recv.split('\r\n')
        # self.logger.info(f'Массив аргументов запроса: {recv_arguments}')
        self.logger.info(f"Запрос-строка: {recv_arguments[0].split(' ')}")
        try:
            start_str = recv_arguments[0].split(' ')
        except:
            exec_type, exec_val, exec_tracert = sys.exc_info()
            self.logger.error(f'file exception {exec_type.__name__} : {exec_val}')
            self.logger.error('Server shotdown')
            self.socket.close()
        
        if len(start_str) < 3:
            self.logger.error(f'Values start string arguments < 3. Bad request: {recv_arguments}')
            return 400, '' 
        if start_str[2] not in self.versions:
            return 400, f'Protocol {start_str[2] not in {self.versions}}' 
        if start_str[0] not in self.requests:
            return 400, ''
        
        if start_str[0] == 'GET':
            path = start_str[1]
            if path == '/' or path == 'index.html':
                path = 'index.html'
                if not os.path.exists(path):
                    return 500, 'file index.html does not exist'
                source =  ''
                try:
                    with open(path, 'r') as file:
                        source = file.read()
                except:
                    exec_type, exec_val, exec_tracert = sys.exc_info()
                    self.logger.error(f'file exception  {exec_type.__name__}')
                    self.logger.error(f'exception value {exec_val}')
                return 200, source
            else:
                self.logger.error(f'no such file to send {path}')
                return 400, f'no such file to send {path}'
    def create_response(self, status_code, content):
        if status_code == 200:
            l = len(content)
            response = f'{self.actual_version} {status_code} OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {l}\r\n\r\n{content}\r\n'
            self.logger.info(f'Response created: {self.actual_version} {status_code} OK')
            return response
        if status_code == 400:
            response = 'Client error\r\n'
            return response
        if status_code == 500:
            response = content + '\r\n' 
            return response
        else:
            return 'Unnown error'

    def start(self):

        try:
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            print(f'Server is running on address {self.host}:{self.port}')
            self.logger.info(f'Server is running on address {self.host}:{self.port}')

            while True:
                client_sock, addr = self.socket.accept()
                print(f'Client {addr} connected')
                self.logger.info(f'Client {addr} connected')

                recv = client_sock.recv(1024).decode('utf-8')
                print(f'Получен запрос: {recv}')
                self.logger.info(f'Получен запрос: {recv} от {addr}')
                status, content = self.handle_receive(recv, addr)

                response = self.create_response(status, content)
                print(f'Ответ который отправил сервер на запрос {response}')
                client_sock.sendall(response.encode())
                self.logger.info(f'Server send responce to client {addr}')
                client_sock.close()
                self.logger.info(f'Server close connection with client {addr}')
        except KeyboardInterrupt as e:
            print('Ctrl + C. Server off')
            self.logger.info('Server is close by ctrl+C')

        except Exception:
            raise()
        finally:
            print('server socket clise')
            self.logger.error('Server shotdown')
            self.socket.close()

if __name__=='__main__':
    s = Server('localhost', 9999)
    s.start()
