## Текущая задача
* Развивать функциональность, логгирование, обработку ошибок
# Собственный HTTP север

![Version](https://img.shields.io/badge/version-0.0.3-blue.svg)


Пишем с нуля http сервер

---

## 🚀 Возможности

* **Функция 1:** Создать http сервер, работающий по протоколу http/1.0.
    * Реализация GET
    * Реализация POST
* **Функция 2:** Очереди
* **Функция 3:** Куки

## 👤 Реализовано
* Сервер принимает GET запросы и отдает страницу index.html.


## 📦 Установка

Пошаговое руководство по установке.

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/your_username/your_project.git
    ```

2. Запустите сервер:
    ```python
    python3 server/very_simple_server.py
    ```
3. Запустить telnet
    ```bash
    telnet localhost 9999
    >GET / HTTP/1.0

## 🙅 Ошибки

* **Не запускается сервер**
    ```bash
    fuser -k 9999/tcp
    ```

