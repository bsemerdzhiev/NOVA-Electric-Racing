import serial
import socket
import threading

SERIAL_PORT = "/dev/ttys006"
BAUD_RATE = 115200
TCP_HOST = "127.0.0.1"
TCP_PORT = 5228


def serial_to_tcp(ser, sock):
    while True:
        try:
            line = ser.readline()
            if line:
                sock.sendall(line)
        except Exception as e:
            print(f"serial read error: {e}")
            break


def tcp_to_serial(ser, sock):
    buffer = ""
    while True:
        try:
            data = sock.recv(1024).decode("utf-8")
            if not data:
                print("tcp connection closed")
                break
            buffer += data
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                ser.write((line + "\n").encode())
        except Exception as e:
            print(f"tcp read error: {e}")
            break


def main():
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"opened serial port {SERIAL_PORT} at {BAUD_RATE} baud")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((TCP_HOST, TCP_PORT))
    print(f"connected to {TCP_HOST}:{TCP_PORT}")

    t1 = threading.Thread(target=serial_to_tcp, args=(ser, sock), daemon=True)
    t2 = threading.Thread(target=tcp_to_serial, args=(ser, sock), daemon=True)

    t1.start()
    t2.start()

    try:
        t1.join()
        t2.join()
    except KeyboardInterrupt:
        print("stopping bridge")
    finally:
        ser.close()
        sock.close()


if __name__ == "__main__":
    main()