import queue
import threading
import time
import os

from ..shared.constants import COLOR_ACCENT, PATH_GIF_SPLASH, COLOR_TEXT_DARK
from ..shared.ctk_custom import getCtk
from ..helpers.gift_label import GifLabel

# CLASSE 1: TELA DE CARREGAMENTO (SPLASH SCREEN - 100% THREAD SAFE)
# =============================================================================

ctk = getCtk()

class SplashScreen(ctk.CTkToplevel):
  def init(self, parent):
    super().init(parent)
    self.parent = parent
    self.overrideredirect(True)
    self.attributes('-topmost', True)
    # SISTEMA DE FILA: A única forma segura de threads falarem com a tela
    self.msg_queue = queue.Queue()

    width, height = 450, 400
    x = (self.winfo_screenwidth() / 2) - (width / 2)
    y = (self.winfo_screenheight() / 2) - (height / 2)
    self.geometry(f'{width}x{height}+{int(x)}+{int(y)}')
    self.configure(fg_color="#FFFFFF")

    ctk.CTkFrame(self, width=width, height=height, corner_radius=0, border_width=2, border_color=COLOR_ACCENT,
                fg_color="transparent").place(x=0, y=0)

    if os.path.exists(PATH_GIF_SPLASH):
        self.gif_loader = GifLabel(self, gif_path=PATH_GIF_SPLASH, height=140, delay=40)
        self.gif_loader.pack(pady=(40, 10))
    else:
        ctk.CTkLabel(self, text="S-MANAGER", font=ctk.CTkFont(family="Roboto", size=30, weight="bold"),
                    text_color=COLOR_ACCENT).pack(pady=(60, 5))

    ctk.CTkLabel(self, text="Inicializando Sistema...", font=ctk.CTkFont(size=14), text_color=COLOR_TEXT_DARK).pack(
        pady=(0, 20))
    self.lbl_status = ctk.CTkLabel(self, text="Carregando componentes...", font=ctk.CTkFont(size=12),
                                  text_color="gray")
    self.lbl_status.pack(pady=(0, 10))

    self.progress = ctk.CTkProgressBar(self, width=350, height=8, corner_radius=4, progress_color=COLOR_ACCENT)
    self.progress.set(0)
    self.progress.pack(pady=(0, 20))

    # Inicia verificação da fila
    self.after(100, self.check_queue)
    # Inicia processamento pesado em background
    threading.Thread(target=self.run_heavy_tasks, daemon=True).start()

  def check_queue(self):
      """Lê a fila e atualiza a interface na thread principal"""
      try:
          while True:
              msg_type, msg_val = self.msg_queue.get_nowait()
              if msg_type == "text":
                  self.lbl_status.configure(text=msg_val)
              elif msg_type == "progress":
                  self.progress.set(msg_val)
              elif msg_type == "done":
                  self.destroy()
                  self.parent.deiconify()
                  return
      except queue.Empty:
          pass

      if self.winfo_exists():
          self.after(100, self.check_queue)

  def run_heavy_tasks(self):
      """Roda em background e SÓ se comunica via Queue"""
      # Etapa 1
      self.msg_queue.put(("text", "Carregando Engine de Dados (Pandas)..."))
      self.msg_queue.put(("progress", 0.2))

      # Etapa 2
      self.msg_queue.put(("text", "Configurando OpenPyXL..."))
      self.msg_queue.put(("progress", 0.5))

      # Etapa 3
      self.msg_queue.put(("text", "Finalizando UI..."))
      self.msg_queue.put(("progress", 1.0))
      time.sleep(1.5)  # Tempo para ver o splash

      # Finaliza
      self.msg_queue.put(("done", None))