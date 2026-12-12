# launcher.py : 오늘의 코디를 독립된 창으로 띄워 주는 실행기
import os
import socket
import subprocess
import sys
import time

import webview  # 앱 창을 만들어 주는 라이브러리 (pywebview)

PORT = 8501  # streamlit 이 사용할 포트 번호

# 프로젝트 폴더로 이동 (exe 로 실행 중이면 exe 가 있는 폴더)
if getattr(sys, "frozen", False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(base_dir)


def _python_for_server() -> str:
    """streamlit 서버를 띄울 파이썬.

    이 launcher 를 실행한 파이썬(= pywebview 가 설치된 파이썬)을 그대로 씁니다. 그래야
    "py" 가 패키지가 없는 다른 파이썬을 가리켜도 streamlit 을 찾지 못하는 일이 없습니다.
    pythonw.exe 로 실행됐으면 같은 폴더의 python.exe 를 씁니다(창은 CREATE_NO_WINDOW 로 숨김).
    exe 로 묶여 실행 중이면 기존처럼 "py" 를 씁니다.
    """
    if getattr(sys, "frozen", False):
        return "py"
    exe_dir, exe_name = os.path.split(sys.executable)
    if exe_name.lower() == "pythonw.exe":
        console_python = os.path.join(exe_dir, "python.exe")
        if os.path.isfile(console_python):
            return console_python
    return sys.executable


# 1) streamlit 서버를 백그라운드로 실행 (브라우저는 열지 않음, 콘솔 창도 숨김)
server = subprocess.Popen(
    [_python_for_server(), "-m", "streamlit", "run", "app.py",
     "--server.port", str(PORT), "--server.headless", "true"],
    creationflags=subprocess.CREATE_NO_WINDOW,
)

# 2) 서버가 켜질 때까지 최대 30초 기다림
for _ in range(60):
    try:
        socket.create_connection(("localhost", PORT), timeout=1).close()
        break
    except OSError:
        time.sleep(0.5)

# 3) 전용 창으로 화면 표시
webview.create_window("오늘의 코디", f"http://localhost:{PORT}", width=520, height=820)
webview.start()

# 4) 창을 닫으면 서버도 같이 종료
server.terminate()
