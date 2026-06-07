import threading
import resource

soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
print(f"Максимум открытых файлов: {soft}")

threads = []
max_threads = 0
for i in range(5000):
    try:
        t = threading.Thread(target=lambda: time.sleep(1))
        t.start()
        threads.append(t)
        max_threads = i + 1
    except Exception as e:
        print(f"Ошибка при создании потока {i+1}: {e}")
    break

print(f"Максимум созданных потоков: {max_threads}")
