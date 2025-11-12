import sys
import socket
import logging
import os
import json
#logging.basicConfig(level=logging.INFO, filename='log_server.log', filemode='w')
# Задача 0.0.1: Причесываем сервер

def setup_logger():
     formatter = logging.Formatter(
             '%(asctime)s.%(msecs)03d| SERVER | %(levelname)s | %(message)s',
         datefmt='%Y-%m-%d %H:%M:%S'
     )

     # Создаем обработчик для файла
     file_handler = logging.FileHandler('log_server.log', mode='w', encoding='utf-8')
     file_handler.setFormatter(formatter)

     # Создаем логгер и добавляем обработчик
     logger = logging.getLogger('server_logger')
     logger.setLevel(logging.INFO)
     logger.addHandler(file_handler)

     return logger

class Server:

    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        self.logger = setup_logger()
        self.actual_version = 'HTTP/1.0'
        self.requests = ['GET']
        self.versions = ['HTTP/1.0', 'HTTP/1.1']

    def bad_request(self, ):
        pass

    def handle_receive(self, recv, addr):
        self.logger.info(f'Сообщение от {addr} получено: {recv}')
        recv_arguments = recv.split('\r\n')
        
        try:
            start_str = recv_arguments[0].split(' ')
            self.logger.info(f"Запрос-строка: {start_str}")
        except:
            exec_type, exec_val, exec_tracert = sys.exc_info()
            self.logger.error(f'Возникло исключение {exec_type.__name__} : {exec_val}')
            return 400, 'Что-то пошло не так'
        
        if len(start_str) < 3:
            self.logger.error(f'Количество лексем в запрос-строке < 3. Ошибка! {recv_arguments}')
            return 400, 'Ошибка запроса'
         
        if start_str[2] not in self.versions:
            self.logger.error(f'Протокол {start_str[2]} не поддерживается сервером')
            return 400, f'Протокол {start_str[2]} не поддерживается сервером' 
        
        if start_str[0] not in self.requests:
            self.logger.error(f'Сервер не поддерживает протокол {start_str[0]}')
            return 400, f'Сервер не поддерживает запрос {start_str[0]}'
        
        if start_str[0] == 'GET':
            path = start_str[1]
            if path == '/' or path == 'index.html':
                path = 'index.html'
                if not os.path.exists(path):
                    self.logger.error(f'Страницы {path} не существует')
                    return 500, f'Страницы {path} не существует'
                
                source =  ''
                try:
                    with open(path, 'r') as file:
                        source = file.read()
                except:
                    exec_type, exec_val, exec_tracert = sys.exc_info()
                    self.logger.error(f'Возникло исключение  {exec_type.__name__} Код: {exec_val}')
                return 200, source
            
            else:
                self.logger.error(f'Старницы не существует: {path}')
                return 400, f'Старницы не существует: {path}'
            

    def create_response(self, status_code, content):
        if status_code == 200:
            l = len(content)
            response = f'{self.actual_version} {status_code} OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {l}\r\n\r\n{content}\r\n'
            self.logger.info(f'Response created: {self.actual_version} {status_code} OK')
            return response
        else:
            error_str = f'Error: {content}'
            response = f'{self.actual_version} {status_code} Bad Request\r\nContent-Type: text/plain\r\nContent-Length: {len(error_str)}\r\n\r\n{error_str}'
            self.logger.info(response)
            return response

    def start(self):

        try:
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            print(f'Сервер запущен: {self.host}:{self.port}')
            self.logger.info(f'Сервер запущен: {self.host}:{self.port}')

            while True:
                client_sock, addr = self.socket.accept()
                print(f'Клиент {addr} подключен')
                self.logger.info(f'клиент {addr} подключен')

                recv = client_sock.recv(1024).decode('utf-8')
                recv = ''.join([i for i in recv if i!='\r' or i!='\n'])
                print(f'Получен запрос: {recv}')
                self.logger.info(f'Получен запрос: {recv} от {addr}')
                status, content = self.handle_receive(recv, addr)

                response = self.create_response(status, content)
                
                client_sock.sendall(response.encode())
                self.logger.info(f'Отправлен ответ {response} клиенту {addr}')
                client_sock.close()
                self.logger.info(f'Соендинение закрыто с клиентом {addr}')
        except KeyboardInterrupt as e:
            print('Ctrl + C. Сервер выключен')
            self.logger.info('Ctrl + C. Сервер выключен')
        except:
            exec_type, exec_val, exec_tracert = sys.exc_info()
            self.logger.critical(f'Возникло исключение  {exec_type.__name__} Код: {exec_val} Описание: {exec_tracert}')
        finally:
            print('Сервер выключен')
            self.logger.error('Сервер выключен')
            self.socket.close()

if __name__=='__main__':
    s = Server('localhost', 9999)
    s.start()
