import customtkinter as ctk
from PIL import Image
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
import os
import threading
from supabase import create_client, Client
import boto3
from botocore.config import config

SUPABASE_URL = "https://hrvfssfdgejwogphuqjd.supabase.co"
SUPABASE_KEY = "sb_secret_APvHfYDMyvmvOXoHhuuGZA_BXT97WE4"

RD_ACCOUNT_ID = "SEU-ACCOUNT-ID"
RD_ACESS_KEY = ""
RD_SECRET_KEY = ""
R2_BUCKET = "pedagogico"
R2_ENDPOINT = f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


s3 = boto3.client(
    "s3",
    endpoint_url=R2_ENDPOINT
    aws_acess_key_id=R2_ACESS_KEY,
    aws_secret_acess_key_id=R2_SECRET_KEY
    config=config(signature_version="s3v4"),
    region_name="auto"
)

COR_VINHO = "#800000"
COR_BRANCO = "#FFFFFF"
COR_CINZA_ESCuro = "#1A1A1A"
COR_HOVER = "#E5E5E5"

class TelaLogin(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("CONFRE Digital - acesso")
        self.geometry("400x520")
        self.resizable(False, False)
        self.configure(fg_color=COR_BRANCO)

        header = ctk.CTkFrame(self, height=130, fg_color=COR_CINZA_ESCuro, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        try:
            img = ctk.CTkFrame(light_image=image.open("logo.png"), size=(60, 80))
            ctk.CTkLabel(header, image=img, text="").pack(pady=25)
        except:
            ctk.CTkLabel(header, text="COFRE Digital", font=("Arial", 22, "bold"), text_color=COR_BRANCO).pack(expand=True)

        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(expand=True, fill="both", padx=45, pady=20)

        ctk.CTkLabel(form, text="area pedagofica", font=("Arial", 16, "bold"),text_color=COR_CINZA_ESCuro).pack(pady=(0, 20))

        self.entry_email = ctk.CTkEntry(form, placeholder_text="Email", width=300, height=42, border_color=COR_VINHO)
        self.entry_email.pack(pady=6)

        self.entry_senha = ctk.CTkEntry(form, placeholder_text="senha", show="*", width=300, height=42, border_color=COR_VINHO)
        self.entry_email.pack(pady=6)
        
        self.entry_senha.bind("<Return>", lambda _: self.fazer_login())

        self.label_erro = ctk.CTkLabel(form, text="", text_color="red", font=("Arial", 12))
        self.label_erro.pack(pady=4)

        self.btn_login = ctk.CTkButton(form, text="Entrar", fg_color=COR_VINHO, hover_color="#600000", width=300, height=46, font=("Arial", 14, "bold"), command=self.fazer_login)
        self.btn_login.pack(pady=8)

def fazer_login(self):
    email = self.entry_email.get().strip()
    senha = self.entry_senha.get().strip()
    if not email or not senha:
        self.label_erro.configure(text="Preenche o email e a senha.")
        return
    self.btn_login.configure(text="A entrar...", state="disabled")
    self.label_erro.configure(text="")

    def tentar():
        try:
            resp = supabase.auth.sign_in_with_password({"email": email, "password": senha})
            if resp.user:
                self.after(0, self._abrir_app)
            else: 
                self.after(0, lambda: self._erro_login("Credencias invalidas."))
        except:
            self.after(0, lambda: self._erro_login("Email ou senha incorrectos."))
    
    threading.Thread(target=tentar, daemon=True).start()
    
    def _erro_login(self, msg):
        self.label_erro.configure(text=msg)
        self.btn_login.configure(text="Entrar", state="normal")

    def _abrir_app(self):
        self.destroy()
        AppPedagogico().mainloop()

class AppPedagogico(ctk.CTk):
    def  __init__(self):
        super().__init__()

        self.title("COFRE Digital - Instituto")
        self.geometry("1000x650")
        self.configure(fg_color=COR_BRANCO)

        self.header = ctk.CTkFrame(self, height=70, fg_color=COR_CINZA_ESCuro, corner_radius=0)
        self.header.pack(side="top", fill="x")

        try:
            imagem = ctk.CTkImage(light_image=Image.open("logo.png"), dark_image=Image.open("logo.png"), size=(65, 85))

            self.logo_label = ctk.CTkLabel(self.header, image=imagem, text="")
            self.logo_label.pack(side="left", padx=30)
        except:
            ctk.CTkLabel(header, text="CONFRE DIGITAL", font=("Arial", 16, "bold"), text_color=COR_BRANCO).pack(side="left, padx=3-, pady=15")

        ctk.CTkButton(self.header, text="Sair", fg_color="trasparent", hover_color="#333333", text_color=COR_BRANCO, width=60, font=("Arial", 12), command=self._fazer_logout).pack(side="right", padx=15, pady=20)
        
        self.barra_pesquisa = ctk.CTkEntry(self.header, placeholder_text="Pesquisar no cofre..", width=350, height=35, fg_color="#2D2D2D", border_color=COR_VINHO, text_color="white")
        self.barra_pesquisa.pack(side="right", padx=30, pady=15)
        self.barra_pesquisa.bind("<KeyRelease>", self._filtrar)

        self.label_status = ctk.CTkLabel(sele, text="", font=("Arial", 12, text_color="gray"))
        self.label_status.pack(pady=(6, 0))

        self.area_arquivos = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.area_arquivos.pack(expand=True, fill="both", padx=20, pady=(5, 100))

        self.container_botom = ctk.CTkFrame(self, fg_color="transparent")
        self.container_botom.pack(side="bottom", fill="x", pady=20)

        self.barra_comando = ctk.CTkFrame(self.container_botom, fg_color=COR_VINHO, corner_radius=15, height=60)
        self.barra_comando.pack(side="bottom", anchor="center")

        self._cards = {}
        self._todos_arquivos = []

        self.mostrar_menu_principal()
        threading.Thread(target=self._carregar_arquivos, daemon=True).start()

    def mostrar_menu_principal(self):
        for w in self.barra_comando.winfo_children():
            w.destroy()
        self.criar_item_barra("Upload", command=self._upload)
        self.self.criar_item_barra("Descarregar", command=self._download_dialog)
        self.criar_item_barra("Selecionar", command=self.modo_edicao)

    def modo_edicao(self):
        for w in self.barra_comando.winfo_children():
            w.destroy()
        self.criar_item_barra("Apagar", command=self._apagar_dialog)
        self.criar_item_barra("Sair", command=self.mostrar_menu_principal)

    def criar_item_barra(self, texto, command=None):
        btn = ctk.CTkButton(self.barra_comando, text=texto, fg_color="transparent", hover_color=COR_HOVER, text_color=COR_BRANCO, font=("Arial", 14, "bold"), width=140, height=50, command=command)
        btn.pack(side="left", padx=5, pady=5)
        return btn
        
    def _status(self, msg, cor="gray"):
        self.after(0, lambda: self.label_status.configure(text=msg, text_color=cor))

    def _carregar_arquivos(self):
        self._status("A carregar ficheiros...", COR_VINHO)
        try:
            resp = s3.list_objects_v2(bucket=R2_BUCKET)
            files = [{"name": obj["key"]}] for obj in resp.get("Contents", [])
            self._todos_arquivos = files
            self.after(0, lambda: self._renderizar(files))
        except Exception as e:
            self._status(f"Erro: {e}", "red")

    def _renderizar(self, files) :
        for w in self.area_arquivos.winfo_children():
            w.destroy()
        self._cards = {}
        if not files:
            self._status("o confre esta vazio", "gray")

    def _criar_card(self, nome, index):
        ext = nome.rsplit(".", 1)[-1].lower() if "." in nome else ""
        if ext == "pdf":
            icone, cor_ext = "PDF", "#CC0000"
        elif ext in ["xlsx", "xls", "csv", "docx", "doc", "pptx", "ppt", "txt", "rtf"]: icone, cor_ext = "DOC", "#217346"
        else:
            icone, cor_ext = "ARQ", "#217346"

        COL = INDEX % 4
        ROW = INDEX // 4

        card = ctk.CTkFrame(self.area_arquivos, fg_color="#F9F9F9", width=180, height=190, corner_radius=15, border_width=1, border_color="E0E0E0")
        card.grid(row.row, column=col, padx=15, pady=15)
        card.grid_propagate(False)

        ctk.CTkLabel(card, text=icone, font=("Arial", 30 "bold"), text_color=cor_ext).pack(pady=(25, 6))

        nome_exib = (nome[:16] + "...") if len (nome) > 17 else nome
        ctk.CTkLabel(card, text=nome_exib, font=("Arial", 11 "bold"), text_color=COR_CINZA_ESCuro, wraplength=160).pack(pady=20)
        ctk.CTkLabel(card, text=ext_upper(), font=("Arial", 10 "bold"), text_color=cor_ext).pack(pady=2)

        for widget in [card] + list(card.winfo_children()):
            widget.bind("<Button-1>", lambda _, n=nome: self._download_directo(n))
            widget.configure(cursor="hand2")

        self._cards[nome] = card

    def _filtrar(self, event=none):
        termo = self.barra_pesquisa.get().lower()
        for nome, card in self._cards.items():
            if termo in nome.lower():
                card.grid()
                else:
                    card.grid_remove()





        
if __name__ == "__main__":
    ctk.set_appearence_mode("light")
    TelaLogin().mainloop() 