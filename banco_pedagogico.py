import customtkinter as ctk
from PIL import Image
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
import os
import threading
from supabase import create_client, Client

SUPABASE_URL = "KKK"
SUPABASE_KEY = ""
BUCKET_NAME = "pedagogico"


supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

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
    



class AppPedagogico(ctk.CTk):
    def  __init__(self):
        super().__init__()

        self.title("COFRE Digital - Instituto")
        self.geometry("1000x650")
        self.configure(fg_color=COR_BRANCO)

        self.header = ctk.CTkFrame(self, height=70, fg_color=COR_CINZA_ESCuro, corner_radius=0)
        self.header.pack(side="top", fill="x")

        imagem_prepararada = ctk.CTkImage(light_image=Image.open("logo.png"), dark_image=Image.open("logo.png"), size=(65,
        85))

        self.logo_label = ctk.CTkLabel(self.header, image=imagem_prepararada, text="")
        self.logo_label.pack(side="left", padx=30)

        self.barra_pesquisa = ctk.CTkEntry(self.header, placeholder_text="🔍 Pesquisar no cofre..", width=350, height=35, fg_color="#2D2D2D", border_color=COR_VINHO, text_color="white")
        self.barra_pesquisa.pack(side="right", padx=30, pady=15)

        self.area_arquivos = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.area_arquivos.pack(expand=True, fill="both", padx=20, pady=(10, 100))

        self.container_botom = ctk.CTkFrame(self, fg_color="transparent")
        self.container_botom.pack(side="bottom", fill="x", pady=20)


        self.barra_comando = ctk.CTkFrame(self.container_botom, fg_color=COR_VINHO, corner_radius=15, height=60)

        self.barra_comando.pack(side="bottom", anchor="center")

        self.mostrar_menu_principal()

    def mostrar_menu_principal(self):
        for widget in self.barra_comando.winfo_children():
            widget.destroy()

        self.btn_upload = self.criar_item_barra("⬆ Upload", command=self.acao_upload)
        self.btn_download = self.criar_item_barra("⬇ Descarregar")
        self.btn_selecionar = self.criar_item_barra("🔘 Selecionar", command=self.modo_edicao)

    def modo_edicao(self):
        for widget in self.barra_comando.winfo_children():
            widget.destroy()

        self.criar_item_barra("✏️ Editar")
        self.criar_item_barra("🗑️ Apagar")
        self.criar_item_barra("↕️ Reordenar")
        self.criar_item_barra("❌ Sair", command=self.mostrar_menu_principal)

    def criar_item_barra(self, texto, command=None):
        btn = ctk.CTkButton(self.barra_comando, text=texto, fg_color="transparent", hover_color=COR_HOVER, text_color=COR_BRANCO, font=("Arial", 14, "bold"), width=140, height=50, command=command)
        btn.pack(side="left", padx=5, pady=5)
        return btn
        
    def acao_upload(self):
        caminho = filedialog.askopenfilename(title="Selecionar Documento para nuvem do IMSJL")
        if caminho:
            nome_limpo = os.path.basename(caminho)
            extensao = nome_limpo.split('.')[-1].lower()

            if  extensao == "pdf":
                icon_text = "📕"
                cor_tipo = "#FF0000"
            elif  extensao in  ["xlsx", "xls", "csv", "txt", "docx", "doc", "odt", "rtf", "csv", "pptx", "ppt"]:
                icon_text = "📗"
                cor_tipo = "#217346"    
            else:
                icon_text = "📄"
                cor_tipo = COR_CINZA_ESCuro
                
            total_itens = len(self.area_arquivos.winfo_children())
            coluna = total_itens % 4
            linha = total_itens // 4

            card = ctk.CTkFrame(self.area_arquivos, fg_color="#F9F9F9", width=180, height=180, corner_radius=15, border_width=1, border_color="#E0E0E0")
            card.grid(row=linha, column=coluna, padx=15, pady=15)
            card.grid_propagate(False)

            label_icon = ctk.CTkLabel(card, text=icon_text, font=("Arial", 60))
            label_icon.pack(pady=(20, 10))

            nome_exibicao = (nome_limpo[:15]+ '..') if len(nome_limpo) > 15 else nome_limpo
            label_nome = ctk.CTkLabel(card, text=nome_exibicao, font=("Arial", 12, "bold"), text_color=COR_CINZA_ESCuro)
            label_nome.pack(pady=5)

            label_ext = ctk.CTkLabel(card, text=extensao.upper(), font=("Arial", 10, "bold"), text_color=cor_tipo)
            label_ext.pack(pady=2)

if __name__ == "__main__":
    ctk.set_appearence_mode("light")
    TelaLogin().mainloop() 