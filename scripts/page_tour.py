import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app.db import Database
from app.models import Student
from app.ui.app import RiaziyarApp

OUT = os.path.join(ROOT, 'reports', 'pages')
os.makedirs(OUT, exist_ok=True)


def shot(app, name):
    app.update_idletasks()
    app.update()
    path = os.path.join(OUT, f'{name}.png')
    try:
        import mss
        import mss.tools
        mon = {
            'left': int(app.winfo_rootx()),
            'top': int(app.winfo_rooty()),
            'width': int(app.winfo_width()),
            'height': int(app.winfo_height()),
        }
        with mss.mss() as sct:
            img = sct.grab(mon)
            mss.tools.to_png(img.rgb, img.size, output=path)
        print('saved', path, flush=True)
    except Exception as e:
        print('shot_fail', name, e, flush=True)


def main():
    Database.init()
    app = RiaziyarApp()
    app.geometry('1180x760+60+30')
    app.lift()
    try:
        app.attributes('-topmost', True)
    except Exception:
        pass
    app.update()
    students = Student.all()
    if students:
        app.set_student(students[0]['id'])

    pages = [
        ('01_home', 'HomeView'),
        ('02_students', 'StudentSelectView'),
        ('03_dashboard', 'DashboardView'),
        ('04_diagnostic', 'DiagnosticView'),
        ('05_practice', 'PracticeView'),
        ('06_report', 'ReportView'),
    ]

    def step(i=0):
        if i >= len(pages):
            try:
                app.attributes('-topmost', False)
            except Exception:
                pass
            print('TOUR_DONE', flush=True)
            return
        name, view = pages[i]
        print('show', name, flush=True)
        app.show(view)
        app.update()
        shot(app, name)
        app.after(2500, lambda: step(i + 1))

    app.after(700, step)
    app.mainloop()


if __name__ == '__main__':
    main()
