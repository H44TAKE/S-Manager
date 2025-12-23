from PIL import Image, ImageSequence
import os
from ..shared.ctk_custom import getCtk
# =============================================================================
# HELPER: REPRODUTOR DE GIF (BLINDADO)
# =============================================================================
ctk = getCtk()

class GifLabel(ctk.CTkLabel):
  def __init__(self, master, gif_path, width=None, height=None, delay=50, **kwargs):
      super().__init__(master, text="", **kwargs)
      self.gif_path = gif_path
      self.delay = delay
      self._frames = []
      self._frame_index = 0
      self._is_running = False

      if os.path.exists(gif_path):
          try:
              pil_image = Image.open(gif_path)
              for frame in ImageSequence.Iterator(pil_image):
                  frame = frame.convert("RGBA")
                  orig_w, orig_h = frame.size
                  new_size = (orig_w, orig_h)

                  if width and height:
                      new_size = (width, height)
                  elif width:
                      ratio = width / orig_w
                      new_size = (width, int(orig_h * ratio))
                  elif height:
                      ratio = height / orig_h
                      new_size = (int(orig_w * ratio), height)

                  frame = frame.resize(new_size, Image.Resampling.LANCZOS)
                  ctk_img = ctk.CTkImage(light_image=frame, dark_image=frame, size=new_size)
                  self._frames.append(ctk_img)

              if self._frames:
                  self.configure(image=self._frames[0])
                  self._is_running = True
                  self._animate()
          except Exception as e:
              print(f"Erro GIF: {e}")
              self.configure(text="Erro no GIF")
      else:
          self.configure(text="")

  def _animate(self):
      # PROTEÇÃO RIGOROSA: Verifica se o widget ainda existe antes de atualizar
      if not self._is_running: return
      try:
          if not self.winfo_exists():
              self._is_running = False
              return

          self._frame_index = (self._frame_index + 1) % len(self._frames)
          self.configure(image=self._frames[self._frame_index])
          self.after(self.delay, self._animate)
      except Exception:
          self._is_running = False