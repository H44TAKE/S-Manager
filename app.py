import os
import threading
import queue
import re
from tkinter import filedialog, messagebox
from copy import copy
from datetime import datetime

from .shared.constants import COLOR_BG_CONTENT, COLOR_SIDEBAR, PATH_GIF_SELECAO, COLOR_ACCENT,COLOR_TEXT_DARK,COLOR_ACCENT_HOVER,PATH_GIF_LOADING,TABELA_MESTRE_MANUAL,COLOR_TEXT_WHITE
from .shared.ctk_custom import getCtk
from .screens.splash_screen import SplashScreen
from .helpers.gift_label import GifLabel

# =============================================================================
# CLASSE 2: APLICAÇÃO PRINCIPAL (RelatorioApp)
# =============================================================================

ctk = getCtk()

class RelatorioApp(ctk.CTk):
  def init(self):
    super().init()
    self.withdraw()
    # Mudei o título para você confirmar que é a versão nova
    self.title("S-Manager v3.2 (E14 Fix)")
    self.geometry("950x700")
    self.configure(fg_color=COLOR_BG_CONTENT)
    self.grid_columnconfigure(1, weight=1)
    self.grid_rowconfigure(0, weight=1)

    # Fila principal para comunicação
    self.app_queue = queue.Queue()

    # Inicia Splash
    SplashScreen(self)

    # Variáveis
    self.path_vtex = ctk.StringVar()
    self.path_gix = ctk.StringVar()
    self.path_modelo = ctk.StringVar(value=r"Z:\Samuel\Vendas_Diarias\ACOMPANHAMENTO DIARIO - DEZEMBRO.xlsx")
    self.path_saida = ctk.StringVar(value=os.path.join(os.path.expanduser("~"), "Documents"))

    # Referências de Navegação
    self.nav_buttons = {}
    self.active_view = "dashboard"

    self.setup_ui_structure()

    # Inicia loop da fila principal
    self.after(100, self.process_app_queue)

  def process_app_queue(self):
      try:
          while True:
              kind, data = self.app_queue.get_nowait()
              if kind == "log":
                  self.lbl_loading_status.configure(text=data)
                  self.log_text.insert("end", f"> {data}\n")
                  self.log_text.see("end")
              elif kind == "finish":
                  success, msg, path = data
                  self.finish_process(success, msg, path)
      except queue.Empty:
          pass

      if self.winfo_exists():
          self.after(100, self.process_app_queue)

  def setup_ui_structure(self):
      # 1. SIDEBAR
      self.sidebar_frame = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=COLOR_SIDEBAR)
      self.sidebar_frame.grid(row=0, column=0, sticky="nsew")

      logo_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
      logo_frame.pack(fill="x", pady=(40, 20), padx=25)
      ctk.CTkLabel(logo_frame, text="S-Manager", font=ctk.CTkFont(family="Roboto Medium", size=28, weight="bold"),
                  text_color=COLOR_TEXT_WHITE).pack(anchor="w")
      ctk.CTkLabel(logo_frame, text="Automação & Performance", font=ctk.CTkFont(family="Roboto", size=12),
                  text_color="#95a5a6").pack(anchor="w")

      # MENU
      self.menu_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
      self.menu_frame.pack(fill="x", padx=15, pady=10)
      self.create_nav_button("dashboard", "  📊  Dashboard")
      self.create_nav_button("reports", "  📁  Meus Relatórios")
      self.create_nav_button("settings", "  ⚙️  Configurações")

      ctk.CTkFrame(self.sidebar_frame, height=1, fg_color="#34495E").pack(fill="x", padx=25, pady=25)

      # GIF SIDEBAR
      gif_container = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
      gif_container.pack(expand=True, fill="both", padx=20)
      if os.path.exists(PATH_GIF_SELECAO):
          inner_gif = ctk.CTkFrame(gif_container, fg_color="transparent")
          inner_gif.place(relx=0.5, rely=0.35, anchor="center")
          self.gif_selection = GifLabel(inner_gif, gif_path=PATH_GIF_SELECAO, height=140, delay=120)
          self.gif_selection.pack()
          ctk.CTkLabel(inner_gif, text="Aguardando comando...", font=ctk.CTkFont(size=12, slant="italic"),
                      text_color="#7F8C8D").pack(pady=(10, 0))

      # FOOTER
      footer_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
      footer_frame.pack(fill="x", side="bottom", padx=25, pady=25)
      ctk.CTkLabel(footer_frame, text="Versão 3.2 Stable", font=ctk.CTkFont(size=11), text_color="#7F8C8D").pack(
          anchor="w")
      ctk.CTkLabel(footer_frame, text="© 2025 Samuel Melgaço", font=ctk.CTkFont(size=11), text_color="#5D6D7E").pack(
          anchor="w")

      # 2. CONTEÚDO
      self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=COLOR_BG_CONTENT)
      self.content_frame.grid(row=0, column=1, sticky="nsew")
      self.inner_content = ctk.CTkFrame(self.content_frame, fg_color="transparent")
      self.inner_content.pack(fill="both", expand=True, padx=40, pady=40)

      # TELAS
      self.screen_input = self.create_input_screen(self.inner_content)
      self.screen_loading = self.create_loading_screen(self.inner_content)
      self.screen_result = self.create_result_screen(self.inner_content)
      self.screen_reports = self.create_reports_screen(self.inner_content)
      self.screen_settings = self.create_settings_screen(self.inner_content)

      self.nav_to("dashboard")

  def create_nav_button(self, view_name, text):
      btn = ctk.CTkButton(self.menu_frame, text=text, font=ctk.CTkFont(size=14), anchor="w", height=40,
                          corner_radius=6, command=lambda: self.nav_to(view_name))
      btn.pack(fill="x", pady=4)
      self.nav_buttons[view_name] = btn

  def nav_to(self, view_name):
      self.active_view = view_name
      for name, btn in self.nav_buttons.items():
          is_active = (name == view_name)
          btn.configure(fg_color="#2C3E50" if is_active else "transparent",
                        text_color=COLOR_ACCENT if is_active else "#BDC3C7",
                        font=ctk.CTkFont(size=14, weight="bold" if is_active else "normal"))

      self.screen_input.pack_forget()
      self.screen_loading.pack_forget()
      self.screen_result.pack_forget()
      self.screen_reports.pack_forget()
      self.screen_settings.pack_forget()

      if view_name == "dashboard":
          self.screen_input.pack(fill="both", expand=True)
      elif view_name == "reports":
          self.screen_reports.pack(fill="both", expand=True)
      elif view_name == "settings":
          self.screen_settings.pack(fill="both", expand=True)

  # --- HELPERS UI ---
  def create_input_screen(self, parent):
      frame = ctk.CTkFrame(parent, fg_color="transparent")
      ctk.CTkLabel(frame, text="Configuração de Dados", font=ctk.CTkFont(family="Roboto Medium", size=24),
                  text_color=COLOR_TEXT_DARK).pack(anchor="w", pady=(0, 5))
      ctk.CTkLabel(frame, text="Selecione os arquivos para gerar o relatório unificado.",
                  font=ctk.CTkFont(family="Roboto", size=13), text_color="#7F8C8D").pack(anchor="w", pady=(0, 30))
      self.create_modern_input(frame, "Arquivo VTEX", self.path_vtex, "csv")
      self.create_modern_input(frame, "Arquivo GIX", self.path_gix, "csv")
      ctk.CTkFrame(frame, height=2, fg_color="#E0E0E0").pack(fill="x", pady=25)
      self.create_modern_input(frame, "Modelo Excel", self.path_modelo, "xlsx")
      self.create_modern_input(frame, "Pasta de Saída", self.path_saida, "folder")
      ctk.CTkLabel(frame, text="").pack(expand=True)
      self.btn_run = ctk.CTkButton(frame, text="PROCESSAR DADOS", font=ctk.CTkFont(size=14, weight="bold"), height=55,
                                  corner_radius=8, fg_color=COLOR_ACCENT, hover_color=COLOR_ACCENT_HOVER,
                                  command=self.start_thread)
      self.btn_run.pack(fill="x", pady=10)
      return frame

  def create_reports_screen(self, parent):
      frame = ctk.CTkFrame(parent, fg_color="transparent")
      ctk.CTkLabel(frame, text="Meus Relatórios", font=ctk.CTkFont(family="Roboto Medium", size=24),
                  text_color=COLOR_TEXT_DARK).pack(anchor="w", pady=(0, 5))
      ctk.CTkLabel(frame, text="Histórico de gerações recentes.", font=ctk.CTkFont(family="Roboto", size=13),
                  text_color="#7F8C8D").pack(anchor="w", pady=(0, 30))
      for i in range(3):
          card = ctk.CTkFrame(frame, fg_color="white", corner_radius=8, border_width=1, border_color="#E0E0E0")
          card.pack(fill="x", pady=8)
          ctk.CTkLabel(card, text=f"Relatório_Diario_{20 - i}_Dez.xlsx", font=ctk.CTkFont(weight="bold"),
                      text_color="#333").pack(side="left", padx=15, pady=15)
          ctk.CTkLabel(card, text="Concluído", text_color=COLOR_ACCENT).pack(side="right", padx=15)
      return frame

  def create_settings_screen(self, parent):
      frame = ctk.CTkFrame(parent, fg_color="transparent")
      ctk.CTkLabel(frame, text="Configurações", font=ctk.CTkFont(family="Roboto Medium", size=24),
                  text_color=COLOR_TEXT_DARK).pack(anchor="w", pady=(0, 5))
      ctk.CTkLabel(frame, text="Ajustes do sistema S-Manager.", font=ctk.CTkFont(family="Roboto", size=13),
                  text_color="#7F8C8D").pack(anchor="w", pady=(0, 30))
      opt_frame = ctk.CTkFrame(frame, fg_color="white", corner_radius=8)
      opt_frame.pack(fill="x", pady=10)
      switch = ctk.CTkSwitch(opt_frame, text="Modo Escuro (Em breve)", onvalue="on", offvalue="off")
      switch.pack(padx=20, pady=20, anchor="w")
      return frame

  def create_loading_screen(self, parent):
      frame = ctk.CTkFrame(parent, fg_color="transparent")
      center = ctk.CTkFrame(frame, fg_color="transparent")
      center.place(relx=0.5, rely=0.5, anchor="center")
      if os.path.exists(PATH_GIF_LOADING):
          self.gif_loading = GifLabel(center, gif_path=PATH_GIF_LOADING, height=160, delay=50)
          self.gif_loading.pack(pady=20)
      else:
          ctk.CTkLabel(center, text="⚙️", font=ctk.CTkFont(size=60)).pack(pady=20)
      ctk.CTkLabel(center, text="Processando Relatórios...", font=ctk.CTkFont(size=20, weight="bold"),
                  text_color=COLOR_TEXT_DARK).pack(pady=10)
      self.lbl_loading_status = ctk.CTkLabel(center, text="Iniciando...", font=ctk.CTkFont(size=13),
                                            text_color="gray")
      self.lbl_loading_status.pack(pady=5)
      self.log_text = ctk.CTkTextbox(center, width=500, height=150, corner_radius=8, fg_color="white", border_width=1,
                                    border_color="#EEE", text_color="#555", font=("Consolas", 10))
      self.log_text.pack(pady=20)
      return frame

  def create_result_screen(self, parent):
      frame = ctk.CTkFrame(parent, fg_color="transparent")
      center = ctk.CTkFrame(frame, fg_color="transparent")
      center.place(relx=0.5, rely=0.5, anchor="center")
      self.lbl_res_icon = ctk.CTkLabel(center, text="✅", font=ctk.CTkFont(size=80))
      self.lbl_res_icon.pack(pady=10)
      self.lbl_res_title = ctk.CTkLabel(center, text="Sucesso!", font=ctk.CTkFont(size=28, weight="bold"),
                                        text_color=COLOR_TEXT_DARK)
      self.lbl_res_title.pack(pady=5)
      self.lbl_res_msg = ctk.CTkLabel(center, text="O arquivo foi gerado corretamente.", font=ctk.CTkFont(size=14),
                                      text_color="gray")
      self.lbl_res_msg.pack(pady=20)
      self.btn_open_file = ctk.CTkButton(center, text="ABRIR E ENCERRAR", height=50, width=280, corner_radius=25,
                                        font=ctk.CTkFont(weight="bold", size=15), fg_color=COLOR_ACCENT,
                                        hover_color=COLOR_ACCENT_HOVER)
      self.btn_open_file.pack(pady=10)
      self.btn_back = ctk.CTkButton(center, text="Voltar ao Início", command=lambda: self.nav_to("dashboard"),
                                    fg_color="transparent", text_color="gray", hover_color="#EEE")
      self.btn_back.pack(pady=5)
      return frame

  def create_modern_input(self, parent, label, variable, type_mode):
      wrapper = ctk.CTkFrame(parent, fg_color="transparent")
      wrapper.pack(fill="x", pady=10)
      ctk.CTkLabel(wrapper, text=label, font=ctk.CTkFont(size=12, weight="bold"), text_color="#555").pack(anchor="w",
                                                                                                          pady=(0, 5))
      row = ctk.CTkFrame(wrapper, fg_color="transparent")
      row.pack(fill="x")
      entry = ctk.CTkEntry(row, textvariable=variable, height=45, corner_radius=6, border_width=1,
                          border_color="#CCC", fg_color="white", text_color="#333")
      entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
      cmd = self.select_folder if type_mode == "folder" else lambda: self.select_file(variable, type_mode)
      icon = "📂" if type_mode == "folder" else "📄"
      btn = ctk.CTkButton(row, text=f"{icon} Buscar", command=cmd, width=110, height=45, corner_radius=6,
                          fg_color="#E8F8F5", text_color=COLOR_ACCENT, hover_color="#D1F2EB")
      btn.pack(side="right")

  # --- UTILITÁRIOS ---
  def select_folder(self, var):
      d = filedialog.askdirectory(initialdir=var.get())
      if d: var.set(d)

  def select_file(self, var, ftype):
      types = [("Todos", "*.*")]
      if ftype == "xlsx":
          types = [("Excel", "*.xlsx")]
      elif ftype == "csv":
          types = [("Arquivos CSV", "*.csv"), ("Texto", "*.txt")]
      start_dir = os.path.dirname(var.get()) if var.get() else os.path.expanduser("~")
      f = filedialog.askopenfilename(filetypes=types, initialdir=start_dir)
      if f: var.set(f)

  def show_screen(self, name):
      if name == "input":
          self.nav_to("dashboard")
      elif name == "loading":
          self.screen_input.pack_forget()
          self.screen_loading.pack(fill="both", expand=True)
      elif name == "result":
          self.screen_loading.pack_forget()
          self.screen_result.pack(fill="both", expand=True)

  def update_log(self, text):
      # ENVIA PARA FILA (THREAD SAFE)
      self.app_queue.put(("log", text))

  # --- LÓGICA ---
  def start_thread(self):
      if not all([self.path_vtex.get(), self.path_gix.get(), self.path_modelo.get(), self.path_saida.get()]):
          messagebox.showwarning("Atenção", "Preencha todos os arquivos e pastas.")
          return
      self.show_screen("loading")
      self.log_text.delete("1.0", "end")
      threading.Thread(target=self.run_process_logic, daemon=True).start()

  def run_process_logic(self):
      try:
          import pandas as pd
          import unicodedata
          from openpyxl import load_workbook
          from openpyxl.utils import get_column_letter
          # REMOVIDA A IMPORTAÇÃO PROBLEMÁTICA DE ESTILO
          # from openpyxl.styles import copy as style_copy

          def normalize_amount(val):
              if pd.isna(val): return 0.0
              s = str(val).strip()
              is_negative = "-" in s
              s_clean = re.sub(r"[^0-9\.,]", "", s)
              if s_clean == "": return 0.0
              last_dot = s_clean.rfind(".")
              last_comma = s_clean.rfind(",")
              last_sep = max(last_dot, last_comma)
              if last_sep == -1:
                  try:
                      val_float = float(s_clean)
                  except:
                      val_float = 0.0
              else:
                  inteiro = re.sub(r"\D", "", s_clean[:last_sep]) or "0"
                  decimal = re.sub(r"\D", "", s_clean[last_sep + 1:]) or "0"
                  val_float = float(f"{inteiro}.{decimal}")
              return -val_float if is_negative else val_float

          def tratar_numero_vtex(valor):
              if pd.isna(valor): return None
              clean_val = re.sub(r'[^0-9]', '', str(valor)).lstrip("0")
              return clean_val or None

          def remove_accents_and_normalize(s):
              if s is None: return ""
              s = unicodedata.normalize("NFKD", str(s))
              return re.sub(r"[^A-Z0-9 ]+", "", "".join(c for c in s if not unicodedata.combining(c)).upper().strip())

          def extract_code_and_name_gix(cell):
              s = str(cell) if pd.notna(cell) else ""
              m = re.match(r"^\s*0*([0-9]+)\s*[-–]\s*(.+)$", s)
              if m: return m.group(1).strip(), m.group(2).strip()
              return "", s.strip()

          def copy_cell_style(src, tgt):
              if not src or not tgt: return
              try:
                  tgt.font = copy(src.font)
                  tgt.border = copy(src.border)
                  tgt.fill = copy(src.fill)
                  tgt.number_format = copy(src.number_format)
                  tgt.alignment = copy(src.alignment)
              except:
                  pass

          def clear_cell_style(cell):
              from openpyxl.styles import Font, Border, PatternFill
              cell.font = Font()
              cell.border = Border()
              cell.fill = PatternFill()
              cell.value = None

          def find_sheet_for_name(wb, name):
              s_norm = remove_accents_and_normalize(name)
              mapping = {remove_accents_and_normalize(s): s for s in wb.sheetnames}
              for c_manual, n_manual in TABELA_MESTRE_MANUAL.items():
                  if n_manual == name:
                      for norm, sheet in mapping.items():
                          if remove_accents_and_normalize(n_manual) in norm: return sheet
              for norm, sheet in mapping.items():
                  if norm and (norm in s_norm or s_norm in norm): return sheet
              tokens = [t for t in re.split(r"\s+", s_norm) if len(t) >= 3]
              for t in tokens:
                  for norm, sheet in mapping.items():
                      if t in norm: return sheet
              return None

          def ler_csv_robust(path, nome_desc="Arquivo"):
              separadores = [';', ',', '\t', '|']
              encodings = ['utf-8-sig', 'utf-8', 'latin1', 'cp1252']
              for sep in separadores:
                  for enc in encodings:
                      try:
                          df = pd.read_csv(path, sep=sep, encoding=enc, dtype=str, engine='python',
                                          on_bad_lines='skip')
                          if df.shape[1] > 3 and df.shape[0] > 0: return df
                      except:
                          continue
              raise ValueError(f"Não foi possível ler o {nome_desc}.")

          self.update_log(">>> INICIANDO S-MANAGER <<<")
          vetex_path = self.path_vtex.get()
          gix_path = self.path_gix.get()
          modelo_xlsx = self.path_modelo.get()
          pasta_saida = self.path_saida.get()
          arquivo_saida = os.path.join(pasta_saida, "Relatorio_Diario.xlsx")

          if not os.path.exists(vetex_path): raise FileNotFoundError("VTEX não encontrado")
          if not os.path.exists(gix_path): raise FileNotFoundError("GIX não encontrado")

          self.update_log("Lendo VTEX...")
          df_vtex = ler_csv_robust(vetex_path, "VTEX")
          col_idx = [1, 3, 26, 32]
          if df_vtex.shape[1] < 27:
              col_codigo_idx = -1
              for i, col in enumerate(df_vtex.columns):
                  if "ID" in str(col).upper() or "COD" in str(col).upper(): col_codigo_idx = i; break
              col_idx = [1, 3, col_codigo_idx if col_codigo_idx != -1 else 26, 32]

          try:
              df_vtex["Codigo"] = df_vtex.iloc[:, col_idx[2]].apply(tratar_numero_vtex)
              df_vtex["Valor_num"] = df_vtex.iloc[:, col_idx[3]].apply(normalize_amount)
              df_vtex["DataObj"] = pd.to_datetime(df_vtex.iloc[:, col_idx[1]].astype(str).str[:10], dayfirst=False,
                                                  errors="coerce")
          except:
              raise ValueError("Erro estrutura VTEX")

          df_vtex = df_vtex.dropna(subset=["DataObj"])
          df_vtex["DataStr"] = df_vtex["DataObj"].dt.strftime("%Y-%m-%d")
          df_vtex = df_vtex[df_vtex["Codigo"].astype(str).str.isdigit()]
          df_vtex = df_vtex.drop_duplicates(subset=[df_vtex.columns[col_idx[0]]], keep='first')
          vetex_sum = df_vtex.groupby(["Codigo", "DataStr"], as_index=False)["Valor_num"].sum()
          vetex_sum.rename(columns={"Valor_num": "VTEX"}, inplace=True)

          self.update_log("Lendo GIX...")
          df_gix = ler_csv_robust(gix_path, "GIX")
          col_vend = df_gix.columns[0]
          for col in df_gix.columns[:5]:
              amostra = df_gix[col].dropna().astype(str)
              if len(amostra) > 0 and amostra.str.contains(r"^\s*0*[0-9]+\s*[-–]\s*.+", regex=True).sum() > len(
                      amostra) * 0.1:
                  col_vend = col;
                  break

          # Detecção Robusta de Coluna de Data
          col_dt = df_gix.columns[1]
          for col in df_gix.columns:
              if "DATA" in str(col).upper() or "EMISS" in str(col).upper(): col_dt = col; break

          # Detecção Robusta de Coluna de Valor (FIX)
          col_val = None
          possible_names = ["VALORNOTAS", "VALOR", "TOTAL", "LIQUIDO"]
          for name in possible_names:
              for col in df_gix.columns:
                  if name in str(col).upper().replace(" ", ""):
                      col_val = col
                      break
              if col_val: break

          if not col_val:
              # Se não achou por nome, tenta a última que não seja vazia
              for i in range(len(df_gix.columns) - 1, -1, -1):
                  if "UNNAMED" not in str(df_gix.columns[i]).upper():
                      col_val = df_gix.columns[i]
                      break

          if not col_val: col_val = df_gix.columns[-1]
          self.update_log(f"GIX Valor: {col_val}")

          codes, names = [], []
          for v in df_gix[col_vend].astype(str):
              c, n = extract_code_and_name_gix(v)
              codes.append(tratar_numero_vtex(c))
              names.append(n)

          gix = pd.DataFrame({"Codigo": codes, "Nome": names,
                              "DataObj": pd.to_datetime(df_gix[col_dt], dayfirst=True, errors="coerce")})
          gix["GIX"] = df_gix[col_val].apply(normalize_amount)
          gix = gix.dropna(subset=["DataObj"])
          gix["DataStr"] = gix["DataObj"].dt.strftime("%Y-%m-%d")
          gix["Nome"] = gix.apply(lambda r: TABELA_MESTRE_MANUAL.get(str(r["Codigo"]), r["Nome"]), axis=1)
          gix = gix.groupby(["Codigo", "Nome", "DataStr"], as_index=False)["GIX"].sum()

          self.update_log("Consolidando...")
          mapa_nomes = gix.set_index("Codigo")["Nome"].to_dict()
          mapa_nomes.update(TABELA_MESTRE_MANUAL)
          gix["Codigo"] = gix["Codigo"].astype(str).str.strip()
          vetex_sum["Codigo"] = vetex_sum["Codigo"].astype(str).str.strip()
          df_final = pd.merge(gix, vetex_sum, on=["Codigo", "DataStr"], how="outer")
          df_final[["GIX", "VTEX"]] = df_final[["GIX", "VTEX"]].fillna(0.0)
          df_final["TOTAL"] = df_final["GIX"] + df_final["VTEX"]
          df_final["Nome"] = df_final.apply(
              lambda r: TABELA_MESTRE_MANUAL.get(str(r["Codigo"]), mapa_nomes.get(str(r["Codigo"]), r["Nome"])),
              axis=1)
          df_final["Data"] = pd.to_datetime(df_final["DataStr"]).dt.date
          df_final = df_final.dropna(subset=["Data"]).sort_values(["Codigo", "Data"])

          self.update_log("Escrevendo Excel...")
          wb = load_workbook(modelo_xlsx)
          sheet_names = wb.sheetnames
          cols = {"Data": 1, "Meta": 2, "Vtex": 3, "Gix": 4, "Total": 5, "Pct": 6}
          meta_mem, codes_mem, tpl_mem = {}, {}, {}

          for sheet in sheet_names:
              if sheet.upper() == "GERAL": continue
              ws = wb[sheet]
              for r in range(2, ws.max_row + 1):
                  dt_val = ws.cell(row=r, column=cols["Data"]).value
                  if dt_val:
                      try:
                          dt_obj = dt_val.date() if isinstance(dt_val, datetime) else pd.to_datetime(str(dt_val),
                                                                                                    errors="coerce").date()
                          if not pd.isna(dt_obj):
                              if ws.cell(row=r, column=cols["Meta"]).value: meta_mem[(sheet, dt_obj)] = ws.cell(row=r,
                                                                                                                column=
                                                                                                                cols[
                                                                                                                    "Meta"]).value
                              codes_vals = {c: ws.cell(row=r, column=c).value for c in range(9, 15)}
                              if any(codes_vals.values()): codes_mem[(sheet, dt_obj)] = codes_vals
                      except:
                          pass
              if ws.max_row > 2: ws.delete_rows(3, ws.max_row - 2)
              tpl_mem[sheet] = {"meta": ws.cell(row=2, column=cols["Meta"]).value, "max_col": max(ws.max_column, 15)}

          for (cod, nome), grp in df_final.groupby(["Codigo", "Nome"]):
              target = find_sheet_for_name(wb, nome)
              if not target:
                  for s in sheet_names:
                      if str(cod) in s: target = s; break
              if not target or target.upper() == "GERAL": continue
              ws = wb[target]
              row_idx = 2
              grp = grp.sort_values("Data")
              for _, row in grp.iterrows():
                  if row_idx > 2:
                      for c in range(1, tpl_mem[target]["max_col"] + 1): copy_cell_style(ws.cell(row=2, column=c),
                                                                                        ws.cell(row=row_idx,
                                                                                                column=c))
                  ws.cell(row=row_idx, column=cols["Data"]).value = row["Data"]
                  m_val = meta_mem.get((target, row["Data"]))
                  ws.cell(row=row_idx, column=cols["Meta"]).value = m_val if m_val else tpl_mem[target]["meta"]
                  ws.cell(row=row_idx, column=cols["Vtex"]).value = row["VTEX"]
                  ws.cell(row=row_idx, column=cols["Gix"]).value = row["GIX"]
                  ws.cell(row=row_idx, column=cols["Total"]).value = row["TOTAL"]
                  b, e = f"{get_column_letter(cols['Meta'])}{row_idx}", f"{get_column_letter(cols['Total'])}{row_idx}"
                  ws.cell(row=row_idx, column=cols["Pct"]).value = f"=IF(OR({b}=\"\",{b}=0),0,{e}/{b})"
                  ws.cell(row=row_idx, column=cols["Pct"]).number_format = "0.00%"
                  for c_mon in [3, 4, 5]: ws.cell(row=row_idx, column=c_mon).number_format = "#,##0.00"
                  if (target, row["Data"]) in codes_mem:
                      for c, v in codes_mem[(target, row["Data"])].items(): ws.cell(row=row_idx, column=c).value = v
                  else:
                      for c_clean in range(9, 16): clear_cell_style(ws.cell(row=row_idx, column=c_clean))
                  row_idx += 1
              tot_row = max(32, row_idx + 1)
              start, end = 2, row_idx - 1
              if end >= start:
                  for c in [2, 3, 4, 5]:
                      l = get_column_letter(c)
                      ws.cell(row=tot_row, column=c).value = f"=SUM({l}{start}:{l}{end})"
                      ws.cell(row=tot_row, column=c).number_format = "#,##0.00"
                  ws.cell(row=tot_row,
                          column=6).value = f"=IF({get_column_letter(2)}{tot_row}=0,0,{get_column_letter(5)}{tot_row}/{get_column_letter(2)}{tot_row})"
                  ws.cell(row=tot_row, column=6).number_format = "0.00%"

          # CORREÇÃO E14: Usa as colunas detectadas dinamicamente
          self.update_log("Calculando E14...")
          try:
              if "GERAL" in wb.sheetnames:
                  # Filtra usando col_vend detectada e soma usando col_val detectada
                  mask = df_gix[col_vend].astype(str).str.contains("0001063", na=False)
                  soma_1063 = df_gix.loc[mask, col_val].apply(normalize_amount).sum() if not df_gix.empty else 0.0

                  wb["GERAL"]["E14"].value = soma_1063
                  wb["GERAL"]["E14"].number_format = "#,##0.00"
          except Exception as e_e14:
              self.update_log(f"Aviso E14: {e_e14}")

          wb.save(arquivo_saida)
          self.update_log("Finalizado!")
          self.app_queue.put(("finish", (True, "Sucesso", arquivo_saida)))

      except Exception as e:
          err_msg = str(e)
          self.update_log(f"Erro: {err_msg}")
          self.app_queue.put(("finish", (False, err_msg, None)))