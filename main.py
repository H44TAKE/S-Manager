import os
from .shared.constants import COLOR_ERROR, COLOR_ACCENT, COLOR_TEXT_DARK
from .app import RelatorioApp

def finish_process(self, success, msg, path=None):
    self.show_screen("result")
    if success:
        self.lbl_res_icon.configure(text="✅", text_color=COLOR_ACCENT)
        self.lbl_res_title.configure(text="Relatório Pronto!", text_color=COLOR_TEXT_DARK)
        self.lbl_res_msg.configure(text=f"Salvo em: {os.path.basename(path)}")

        def open_and_close():
            try:
                os.startfile(path)
                self.quit()
            except:
                pass

        self.btn_open_file.configure(state="normal", command=open_and_close, text="ABRIR E SAIR")
    else:
        self.lbl_res_icon.configure(text="❌", text_color=COLOR_ERROR)
        self.lbl_res_title.configure(text="Falha", text_color=COLOR_ERROR)
        self.lbl_res_msg.configure(text=msg)
        self.btn_open_file.configure(state="disabled", text="ERRO NO PROCESSO")
if __name__ == 'main':
    app = RelatorioApp()
    app.mainloop()
