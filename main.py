import os
import threading
from kivy.config import Config
Config.set('graphics', 'multisamples', '0')
Config.set('graphics', 'resizable', '0')
from kivy.app import App
from kivy.core.window import Window
from kivy.utils import platform
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.clock import Clock
try:
    import yt_dlp
    YTDLP_OK = True
except Exception:
    YTDLP_OK = False

def get_dir():
    if platform == 'android':
        try:
            from android.storage import primary_external_storage_path
            d = os.path.join(primary_external_storage_path(), 'Download', 'TikTokDownloader')
            os.makedirs(d, exist_ok=True)
            return d
        except Exception:
            pass
    d = os.path.expanduser('~/TikTokDownloader')
    os.makedirs(d, exist_ok=True)
    return d

class Root(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation='vertical', padding=20, spacing=15, **kw)
        self.add_widget(Label(text='TikTok Downloader', font_size='24sp', size_hint_y=None, height=60))
        self.url = TextInput(hint_text='الصق رابط TikTok هنا', multiline=False, size_hint_y=None, height=50, font_size='16sp')
        self.add_widget(self.url)
        self.btn = Button(text='تنزيل', size_hint_y=None, height=55, font_size='18sp')
        self.btn.bind(on_press=self.start)
        self.add_widget(self.btn)
        self.bar = ProgressBar(max=100, size_hint_y=None, height=30)
        self.add_widget(self.bar)
        self.status = Label(text='جاهز', size_hint_y=None, height=40)
        self.add_widget(self.status)

    def start(self, inst):
        u = self.url.text.strip()
        if not u:
            self.status.text = 'أدخل الرابط'
            return
        self.btn.disabled = True
        self.status.text = 'جارٍ التنزيل...'
        threading.Thread(target=self.dl, args=(u,), daemon=True).start()

    def dl(self, url):
        d = get_dir()
        def hook(x):
            if x.get('status') == 'downloading':
                t = x.get('total_bytes') or x.get('total_bytes_estimate') or 0
                done = x.get('downloaded_bytes', 0)
                if t > 0:
                    p = int(done / t * 100)
                    Clock.schedule_once(lambda dt, v=p: setattr(self.bar, 'value', v))
        opts = {
            'format': 'bv*[format_id!^=download][vcodec^=h264]+ba/bv*[format_id!^=download]+ba/b[format_id!^=download]',
            'outtmpl': os.path.join(d, '%(id)s.%(ext)s'),
            'progress_hooks': [hook],
            'quiet': True, 'no_warnings': True, 'nocheckcertificate': True,
        }
        try:
            with yt_dlp.YoutubeDL(opts) as y:
                info = y.extract_info(url, download=True)
            Clock.schedule_once(lambda dt: setattr(self.status, 'text', 'تم: ' + str(info.get('id', '?'))))
        except Exception as e:
            Clock.schedule_once(lambda dt, err=str(e): setattr(self.status, 'text', 'فشل: ' + err))
        finally:
            Clock.schedule_once(lambda dt: setattr(self.btn, 'disabled', False))

class App2(App):
    def build(self):
        Window.clearcolor = (0.09, 0.09, 0.13, 1)
        return Root()

if __name__ == '__main__':
    App2().run()
