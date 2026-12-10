import socket
import os
import sys

def read_scale_weight(ip, port, output_folder, output_file):
    """Conecta à balança, recebe o peso e grava no arquivo."""
    BUFFER_SIZE = 1024
    END_SIGNAL = b'\r\n'
    last_weight = None

    file_path = os.path.join(output_folder, output_file)

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((ip, int(port)))

        buffer = b""
        
        while True:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                break
            
            buffer += data

            while END_SIGNAL in buffer:
                end_index = buffer.rfind(END_SIGNAL)
                substring = buffer[:end_index]

                weight_str = substring.decode('ascii', errors='ignore')
                weight_filtered = "".join(filter(lambda x: x.isdigit() or x == '-', weight_str))

                if len(weight_filtered) >= 7:
                    weight = weight_filtered[-7:]  # Últimos 7 caracteres
                    formatted_weight = f"{weight}/02"

                    if formatted_weight != last_weight:
                        last_weight = formatted_weight

                        with open(file_path, 'w') as f:
                            f.write(formatted_weight)

                        print(f"Peso salvo em {file_path}: {formatted_weight}")
                        sys.exit()

                buffer = buffer[end_index + len(END_SIGNAL):]

    except Exception as e:
        print(f"Erro: {e}")
        sys.exit()

    finally:
        if sock:
            sock.close()

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Uso: balanca_extracao.exe <IP> <PORTA> <PASTA_SALVAMENTO> <NOME_ARQUIVO>")
        sys.exit(1)

    ip = sys.argv[1]
    port = sys.argv[2]
    output_folder = sys.argv[3]
    output_file = sys.argv[4]

    read_scale_weight(ip, port, output_folder, output_file)
