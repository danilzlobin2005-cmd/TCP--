import socket
import threading
import time
import statistics

class LoadTester:
    
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        self.results = []
        self.lock = threading.Lock()
    
    def single_request(self, message="10+5"):
        try:
            start = time.perf_counter()
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((self.host, self.port))
            
            sock.recv(1024)
            
            sock.send(message.encode('utf-8'))
            
            response = sock.recv(1024).decode('utf-8')
            
            end = time.perf_counter()
            sock.close()
            
            latency = (end - start) * 1000  
            return latency, True
            
        except Exception as e:
            return None, False
    
    def run_test(self, num_clients, requests_per_client=10):
        print(f"ТЕСТ: {num_clients} клиентов, {requests_per_client} запросов")
        
        self.results = []
        failed = 0
        
        def worker(worker_id):
            nonlocal failed
            for i in range(requests_per_client):
                latency, success = self.single_request()
                if success:
                    with self.lock:
                        self.results.append(latency)
                else:
                    with self.lock:
                        failed += 1
        
        start_time = time.time()
        
        threads = []
        for i in range(num_clients):
            t = threading.Thread(target=worker, args=(i,))
            t.start()
            threads.append(t)
        
        for t in threads:
            t.join()
        
        total_time = time.time() - start_time
        
        if self.results:
            print(f"Общее время: {total_time:.2f} сек")
            print(f"Успешно: {len(self.results)}, Ошибок: {failed}")
            print(f"Средняя задержка: {statistics.mean(self.results):.2f} мс")
            print(f"Мин задержка: {min(self.results):.2f} мс")
            print(f"Макс задержка: {max(self.results):.2f} мс")
            
            sorted_results = sorted(self.results)
            percentile_95 = sorted_results[int(len(sorted_results) * 0.95)]
            print(f"95-й перцентиль: {percentile_95:.2f} мс")
            
            throughput = len(self.results) / total_time
            print(f"Пропускная способность: {throughput:.1f} запросов/сек")


if __name__ == "__main__":
    tester = LoadTester()
    
    for clients in [10, 50, 100, 200, 500, 1000]:
        tester.run_test(clients, requests_per_client=20)
        time.sleep(2)  # Пауза между тестами