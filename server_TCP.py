import socket
import threading
import re

class MathTaskServer:
    def __init__(self, host='0.0.0.0', port=8888):
        self.host = host
        self.port = port
        self.server_socket = None
        self.active_connections = 0
        self.lock = threading.Lock()
        self.running = True
    
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        
        print(f"Server started on {self.host}:{self.port}")
        print("Waiting for connections...")
        
        while self.running:
            try:
                client_socket, client_address = self.server_socket.accept()
                
                with self.lock:
                    self.active_connections += 1
                
                print(f"Client {client_address} connected")
                print(f"Active connections: {self.active_connections}")
                
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.start()
                
            except Exception as e:
                if self.running:
                    print(f"Error: {e}")
    
    def _handle_client(self, client_socket, client_address):
        try:
            welcome = "MATH SERVER \nEnter expression (e.g., 15+7) or 'exit'\n"
            client_socket.send(welcome.encode('utf-8'))
            
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break
                
                request = data.decode('utf-8').strip()
                print(f"Request from {client_address}: {request}")
                
                if request.lower() == 'exit':
                    client_socket.send(b"Goodbye!\n")
                    break
                elif request.lower() == 'help':
                    response = "Examples: 10+5, 20-3, 8*7, 81/9\n"
                    client_socket.send(response.encode('utf-8'))
                else:
                    result = self._calculate(request)
                    if result is not None:
                        client_socket.send(f"{request} = {result}\n".encode('utf-8'))
                    else:
                        client_socket.send(b"Error! Use format: number+number (e.g., 15+7)\n")
                
        except Exception as e:
            print(f"Error: {e}")
        finally:
            client_socket.close()
            with self.lock:
                self.active_connections -= 1
            print(f"Client {client_address} disconnected")
    
    def _calculate(self, expression):
        try:
            if '+' in expression:
                parts = expression.split('+')
                return float(parts[0]) + float(parts[1])
            elif '-' in expression:
                parts = expression.split('-')
                return float(parts[0]) - float(parts[1])
            elif '*' in expression:
                parts = expression.split('*')
                return float(parts[0]) * float(parts[1])
            elif '/' in expression:
                parts = expression.split('/')
                if float(parts[1]) != 0:
                    return float(parts[0]) / float(parts[1])
            return None
        except:
            return None
    
    def stop(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()

if __name__ == "__main__":
    server = MathTaskServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.stop()