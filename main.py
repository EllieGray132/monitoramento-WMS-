import os
import csv
import threading
import time
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ================= CONFIG =================
URL_SISTEMA = "https://SEU_SITE_AQUI.com"
USUARIO = "SEU_LOGIN"
SENHA = "SUA_SENHA"

INTERVALO = 10
# ==========================================


class MonitorApp:

    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Monitor + CSV Inteligente")
        self.root.geometry("820x500")
        self.root.configure(bg="#121212")

        self.driver = None
        self.wait = None
        self.monitorando = False

        self.csv_file = ""

        self.linhas_registradas = set()
        self.buffer_log = []

        self.criar_interface()

    # ================= UI =================

    def criar_interface(self):

        tk.Label(self.root, text="🤖 Monitor com CSV", bg="#121212",
                 fg="white", font=("Segoe UI", 16, "bold")).pack(pady=10)

        self.status_label = tk.Label(self.root, text="● Parado",
                                     fg="red", bg="#121212",
                                     font=("Segoe UI", 12, "bold"))
        self.status_label.pack()

        frame = tk.Frame(self.root, bg="#121212")
        frame.pack(pady=10)

        tk.Button(frame, text="Selecionar CSV", command=self.escolher_csv).pack(side="left", padx=10)
        tk.Button(frame, text="Iniciar", bg="green", fg="white", command=self.iniciar).pack(side="left", padx=10)
        tk.Button(frame, text="Parar", bg="red", fg="white", command=self.parar).pack(side="left", padx=10)

        self.log = tk.Label(self.root, text="", bg="#0c0c0c", fg="#00ff9c",
                            font=("Consolas", 11), width=95, height=4,
                            anchor="n", justify="left")
        self.log.pack(padx=20, pady=15)

    # ================= LOG =================

    def log_msg(self, msg):
        linha = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"

        self.buffer_log.insert(0, linha)
        if len(self.buffer_log) > 4:
            self.buffer_log.pop()

        self.root.after(0, lambda: self.log.config(text="\n".join(self.buffer_log)))

    # ================= CSV =================

    def escolher_csv(self):
        arquivo = filedialog.askopenfilename(
            filetypes=[("CSV", "*.csv")]
        )

        if arquivo:
            self.csv_file = arquivo

            # cria cabeçalho se vazio
            if os.path.getsize(self.csv_file) == 0:
                with open(self.csv_file, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["data_hora", "tipo", "id", "pedido", "nota"])

            self.log_msg("CSV selecionado")

    def salvar_linha(self, tipo, id_, pedido, nota):
        chave = (tipo, id_, pedido, nota)

        if chave in self.linhas_registradas:
            return

        self.linhas_registradas.add(chave)

        with open(self.csv_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                tipo,
                id_,
                pedido,
                nota
            ])

    # ================= SELENIUM =================

    def iniciar_driver(self):
        options = Options()
        options.add_argument("--start-maximized")

        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 20)

    # ================= MONITOR =================

    def monitorar(self):
        while self.monitorando:
            try:
                linhas = self.driver.find_elements(By.XPATH, "//div[contains(@class,'slick-row')]")

                for linha in linhas[:4]:

                    try:
                        tipo = linha.find_element(By.XPATH, ".//div[contains(@class,'l1')]//span").text.strip()
                    except:
                        tipo = ""

                    try:
                        id_ = linha.find_element(By.XPATH, ".//div[contains(@class,'l2')]").text.strip()
                    except:
                        id_ = ""

                    try:
                        pedido = linha.find_element(By.XPATH, ".//div[contains(@class,'l3')]").text.strip()
                    except:
                        pedido = ""

                    try:
                        nota = linha.find_element(By.XPATH, ".//div[contains(@class,'l4')]").text.strip()
                    except:
                        nota = ""

                    if tipo:
                        self.salvar_linha(tipo, id_, pedido, nota)

                        self.log_msg(f"{tipo} | {pedido}")
                        print(f"{tipo} | ID:{id_} | Pedido:{pedido} | NF:{nota}")

                time.sleep(INTERVALO)

            except Exception as e:
                print("Erro:", e)
                time.sleep(5)

    # ================= CONTROLE =================

    def iniciar(self):
        if not self.csv_file:
            messagebox.showwarning("Aviso", "Selecione um CSV!")
            return

        self.monitorando = True
        self.status_label.config(text="● Online", fg="green")

        self.iniciar_driver()

        threading.Thread(target=self.monitorar, daemon=True).start()

        self.log_msg("Monitor iniciado")

    def parar(self):
        self.monitorando = False
        self.status_label.config(text="● Parado", fg="red")

        try:
            self.driver.quit()
        except:
            pass

        self.log_msg("Parado")


# ================= EXECUÇÃO =================

root = tk.Tk()
app = MonitorApp(root)
root.mainloop()