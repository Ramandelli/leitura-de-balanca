import socket
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sys
import time  # Para adicionar tempo de espera

CONFIG_FILE = "config.json"
BUFFER_SIZE = 1024
END_SIGNAL = b'\r\n'  # Em ASCII, #CR#LF é b'\r\n'
last_weight = None  # Para evitar duplicações
sock = None  # Variável global para manter a conexão com a balança

# ======================== FUNÇÕES DE CONFIGURAÇÃO =========================
def load_config():
    """Carrega configurações do arquivo JSON ou cria padrões."""
    default_config = {
        "ip": "",
        "port": "",
        "output_folder": "",
        "output_file": "peso.txt"
    }

    try:
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
        config.update({k: v for k, v in default_config.items() if k not in config})
    except (FileNotFoundError, json.JSONDecodeError):
        config = default_config

    return config

def save_config():
    """Salva as configurações no arquivo JSON."""
    config = {
        "ip": ip_entry.get(),
        "port": port_entry.get(),
        "output_folder": folder_entry.get(),
        "output_file": file_entry.get()
    }

    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)
    
    messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")

def select_folder():
    """Abre diálogo para selecionar a pasta de saída."""
    folder = filedialog.askdirectory()
    if folder:
        folder_entry.delete(0, tk.END)
        folder_entry.insert(0, folder)

# ======================== FUNÇÃO PRINCIPAL =========================
def read_scale_weight():
    """Conecta à balança, recebe o peso e grava no arquivo."""
    global last_weight, sock

    config = load_config()
    ip, port, output_folder, output_file = config["ip"], config["port"], config["output_folder"], config["output_file"]

    if not ip or not port or not output_folder or not output_file:
        messagebox.showwarning("Atenção", "Configure IP, Porta e Pasta antes de continuar.")
        return

    file_path = os.path.join(output_folder, output_file)
    log_message(f"📡 Conectando à balança em {ip}:{port}...")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((ip, int(port)))
        log_message("✅ Conectado à balança!")

        buffer = b""  # Usando buffer binário
        data_received = False  # Flag para indicar se dados foram recebidos
        start_time = time.time()  # Para controlar o tempo de espera

        while not data_received:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                break

            log_message(f"🔲 Dados recebidos (em ASCII): {data}")

            buffer += data  # Acumula os dados recebidos

            # Verifica se o sinal de terminação está presente
            while END_SIGNAL in buffer:
                end_index = buffer.rfind(END_SIGNAL)  # Encontra o final do sinal
                substring = buffer[:end_index]  # Pega o conteúdo até o final do sinal

                # Registra tudo que está sendo recebido
                log_message(f"📥 Dados completos (em binário): {substring}")

                # Converte para string, desconsiderando o sinal de terminação
                substring_str = substring.decode('ascii', errors='ignore')
                log_message(f"📥 Dados completos (em texto): {substring_str}")

                # Filtra apenas os números e o sinal negativo
                digits_and_sign = "".join(filter(lambda x: x.isdigit() or x == '-', substring_str))
                log_message(f"🔢 Dados extraídos (com sinal): {digits_and_sign}")

                if len(digits_and_sign) >= 7:
                    # Garantir que estamos pegando um peso válido, incluindo o sinal negativo
                    weight = digits_and_sign[-7:]  # Pega os últimos 7 caracteres
                    formatted_weight = f"{weight}/01"

                    if formatted_weight != last_weight:
                        last_weight = formatted_weight
                        log_message(f"🔍 Peso identificado: {formatted_weight}")

                        with open(file_path, 'w') as f:
                            f.write(formatted_weight)

                        log_message(f"💾 Peso salvo em: {file_path}")

                        # Pop-up de sucesso com o botão OK
                        messagebox.showinfo("Peso Salvo", f"Peso {formatted_weight} registrado com sucesso!")

                        # Após confirmar o pop-up, encerra a leitura e fecha o programa
                        log_message("🔴 Leitura encerrada. Programa encerrado.")
                        sys.exit()  # Fecha o programa completamente

                    else:
                        log_message("⚠️ Peso repetido ignorado.")

                else:
                    log_message("⚠️ Dados incompletos, aguardando mais informação...")

                # Remove a parte já processada e continua a leitura
                buffer = buffer[end_index + len(END_SIGNAL):]

            # Se o tempo máximo de espera for atingido, reinicia a leitura
            if time.time() - start_time > 10:  # Espera máxima de 10 segundos
                log_message("⚠️ Timeout de leitura. Tentando novamente...")
                buffer = b""  # Limpa o buffer e tenta novamente
                start_time = time.time()  # Reinicia o timer

    except socket.timeout:
        log_message("❌ ERRO: Timeout! A balança pode estar offline.")
        messagebox.showerror("Erro", "A balança não respondeu a tempo!")

    except ConnectionRefusedError:
        log_message("❌ ERRO: Conexão recusada!")
        messagebox.showerror("Erro", "Verifique se a balança está ligada e na mesma rede.")

    except Exception as e:
        log_message(f"❌ ERRO GERAL: {e}")
        messagebox.showerror("Erro", str(e))

    finally:
        if sock:
            sock.close()
        sock = None  # Garantir que a conexão seja limpa

# ======================== FUNÇÕES AUXILIARES =========================
def log_message(message):
    """Registra mensagens na interface."""
    log_text.configure(state=tk.NORMAL)
    log_text.insert(tk.END, message + "\n")
    log_text.configure(state=tk.DISABLED)
    log_text.yview(tk.END)

# ======================== INTERFACE GRÁFICA =========================
root = tk.Tk()
root.title("Leitor de Peso da Balança")
root.geometry("500x500")

config = load_config()

frame = ttk.LabelFrame(root, text="Configurações")
frame.pack(fill="both", expand="yes", padx=10, pady=10)

ttk.Label(frame, text="IP da Balança:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
ip_entry = ttk.Entry(frame, width=20)
ip_entry.grid(row=0, column=1, padx=5, pady=2)
ip_entry.insert(0, config["ip"])

ttk.Label(frame, text="Porta:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
port_entry = ttk.Entry(frame, width=10)
port_entry.grid(row=1, column=1, padx=5, pady=2)
port_entry.insert(0, config["port"])

ttk.Label(frame, text="Pasta de Saída:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
folder_entry = ttk.Entry(frame, width=30)
folder_entry.grid(row=2, column=1, padx=5, pady=2)
folder_entry.insert(0, config["output_folder"])
ttk.Button(frame, text="Selecionar", command=select_folder).grid(row=2, column=2, padx=5, pady=2)

ttk.Label(frame, text="Nome do Arquivo:").grid(row=3, column=0, sticky="w", padx=5, pady=2)
file_entry = ttk.Entry(frame, width=20)
file_entry.grid(row=3, column=1, padx=5, pady=2)
file_entry.insert(0, config["output_file"])

ttk.Button(frame, text="Salvar Configurações", command=save_config).grid(row=4, column=0, columnspan=3, pady=5)

# Botão de Iniciar Leitura, que vai capturar o peso uma vez
ttk.Button(root, text="Iniciar Leitura", command=read_scale_weight).pack(pady=5)

log_text = tk.Text(root, height=12, state=tk.DISABLED)
log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

root.mainloop()
