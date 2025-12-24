import socket
import select
import sys

# Membaca isi file index.html
def read_index_page():
    try:
        with open("index.html", "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return "<h1>404 Error: index.html not found</h1>"

def run_server():
    # Membuat socket server
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Bind ke localhost port 8080
    server_socket.bind(('127.0.0.1', 8080))
    server_socket.listen(5)
    server_socket.setblocking(0) # Set socket ke mode non-blocking
    
    # Daftar klien yang terhubung (awal-awal isinya hanya server_socket)
    clients = [server_socket]
    
    index_page = read_index_page()
    
    print("Server listening on port 8080...")
    
    try:
        while True:
            # Menggunakan select untuk menangani I/O multiplexing
            # readable akan berisi daftar socket yang siap untuk dibaca
            readable, _, _ = select.select(clients, [], [])
            
            for sock in readable:
                if sock is server_socket:
                    # Jika server_socket yang readable, berarti ada koneksi baru masuk
                    client_socket, client_address = server_socket.accept()
                    client_socket.setblocking(0)
                    print(f"New connection from {client_address}")
                    clients.append(client_socket)
                else:
                    # Jika bukan server_socket, berarti ada data masuk dari client yang sudah terhubung
                    try:
                        data = sock.recv(1024)
                        if data:
                            # Kirim halaman index sebagai respons
                            response = (
                                "HTTP/1.1 200 OK\r\n"
                                "Content-Type: text/html\r\n"
                                f"Content-Length: {len(index_page)}\r\n\r\n"
                                f"{index_page}"
                            )
                            sock.sendall(response.encode("utf-8"))
                            print(f"Sent index page to {sock.getpeername()}")
                        else:
                            # Jika data kosong, berarti koneksi ditutup oleh client
                            print(f"Connection closed by {sock.getpeername()}")
                            clients.remove(sock)
                            sock.close()
                    except ConnectionResetError:
                        print("Connection reset by peer")
                        if sock in clients:
                            clients.remove(sock)
                        sock.close()
                    except OSError:
                        # Menangani error jika socket sudah tidak valid
                        if sock in clients:
                            clients.remove(sock)
                        sock.close()
                        
    except KeyboardInterrupt:
        print("\nServer shutting down...")
        for sock in clients:
            sock.close()
        sys.exit(0)

if __name__ == "__main__":
    run_server()