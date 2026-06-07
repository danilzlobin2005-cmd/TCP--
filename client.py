import socket

def run_client():
    
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        client.connect(('127.0.0.1', 8888))
        print("Подключено к математическому серверу")
        
        # Получаем и выводим приветствие
        welcome = client.recv(1024).decode('utf-8')
        print(welcome)
        
        while True:
            user_input = input(">>> ")
            
            if not user_input:
                continue
            
            client.send(user_input.encode('utf-8'))
            
            response = client.recv(1024).decode('utf-8')
            print(response, end='')
            
            if user_input.lower() == 'exit':
                break
                
    except ConnectionRefusedError:
        print("Ошибка: Сервер не запущен")
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        client.close()
        print("Соединение закрыто")

if __name__ == "__main__":
    run_client()