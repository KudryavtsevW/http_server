import sys
import socket
import logging
import os
import json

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
     logger.setLevel(logging.DEBUG)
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
        self.status_code = [200, 300, 400, 500]
    
    def get_start_string(self, code):
        start_storage = {
            200: f'{self.actual_version} {code} OK\r\n',
            400: f'{self.actual_version} {code} Bad Request\r\n'
        }
        return start_storage.get(code, None)
    
    def get_server_headers(self,code, content):
        server_headers = {
            200: f'Content-Type: text/html; charset=utf-8\r\nContent-Length: {len(content)}\r\n',
            400: f'Content-Type: text/plain\r\nContent-Length: {len(content)}\r\n'
        }
        return server_headers.get(code, f'Неопознанный код: {code}')
    
    def create_response(self, code, content):
        self.logger.info(f"content: {content}")
        response = ''
        if code == 200:
            response += self.get_start_string(code)
            self.logger.info(f'Стартовая строка ответа: {response}')
            response += self.get_server_headers(code, content)
            response += '\r\n'
            response += content
            response += '\r\n'

        if code == 300:
            response += self.get_start_string(code)
            self.logger.info(f'Стартовая строка ответа: {response}')
            response += self.get_server_headers(code, content)
            response += '\r\n'
            response += content
            response += '\r\n'

        if code == 400:
            response += self.get_start_string(code)
            self.logger.info(f'Стартовая строка ответа: {response}')
            response += self.get_server_headers(code, content)
            response += '\r\n'
            response += content
            response += '\r\n'

        if code == 500:
            response += self.get_start_string(code)
            self.logger.info(f'Стартовая строка ответа: {response}')
            response += self.get_server_headers(code, content)
            response += '\r\n'
            response += content
            response += '\r\n'
        return response
    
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
                # recv = ''.join([i for i in recv if i!='\r' or i!='\n'])
                print(f'Получен запрос: {recv}')
                self.logger.info(f'Получен запрос: {recv} от {addr}')
                status, content = self.handle_receive(recv, addr)
                self.logger.info(f'content {status} {content}')
                if status not in self.status_code:
                    self.logger.critical(f'Такого кода ответа нет: {status}')
                    self.logger.info(f'Соендинение закрыто с клиентом {addr}')
                    client_sock.close()

                response = self.create_response(status, content)
                
                client_sock.sendall(response.encode('utf-8'))
                self.logger.info(f'Отправлен ответ {response} клиенту {addr}')
                client_sock.close()
                self.logger.info(f'Соендинение закрыто с клиентом {addr}')

        except KeyboardInterrupt as e:
            print('Ctrl + C. Сервер выключен')
            self.logger.info('Ctrl + C. Сервер выключен')
        except:
            exec_type, exec_val, exec_tracert = sys.exc_info()
            self.logger.critical(f'Возникло исключение  {exec_type.__name__} Код: {exec_val} Описание: {exec_tracert}')
            raise()
        finally:
            print('Сервер выключен')
            self.logger.error('Сервер выключен')
            self.socket.close()

if __name__=='__main__':
    s = Server('localhost', 9999)
    s.start()
