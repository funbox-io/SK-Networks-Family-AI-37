# 2026-12-24 수업 실습 — 리눅스 1일차 : WSL · 커널과 셸 · 기본 명령어 · `echo` / `cat` 리다이렉션 · 파일 권한과 `sudo`

| 파일 | 내용 |
|---|---|
| [`linux_shell_basic_commands.ipynb`](./linux_shell_basic_commands.ipynb) | WSL 설치(⏳ Windows 단계) → 리눅스 기본 개념(`uname` · `/etc/os-release`) → **커널과 셸, 셸과 터미널** (`tty` · 터미널 없이 `not a tty` · `strace` 로 `execve` → `mkdir()`) → 위치 · 둘러보기 → 파일 · 디렉터리 (`cp` 덮어쓰기 실험) → 명령어 알아보기 → **`echo` · `cat` · 리다이렉션 · here document** (`>` / `>>` / `2>` / `noclobber` / `<<EOF` / `<<'EOF'` / 공백 있는 `EOF`) |
| [`linux_permissions_sudo.ipynb`](./linux_permissions_sudo.ipynb) | 슬라이드 p.7~8 **sudo 실습 5단계** 그대로 → 파일 권한 읽기(`/etc/shadow`) → `chmod`(숫자 · 글자) → `umask` → 터미널 두 개로 **다른 계정에서 보기** → **그룹 바꾸기의 함정** (로그인해 있던 셸 · `-G` vs `-aG`) → 실습 계정 · 파일 정리 |
| [`리눅스_echo_cat_명령어_수정본.md`](./리눅스_echo_cat_명령어_수정본.md) | 수업 정리 자료 `리눅스_ echo_cat 명령어.pdf` 를 실행해 보고 고친 것 (📝 표시) |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션 5개 — GIF 와 같은 이름의 mp4 영상 (Manim 으로 제작) — 터미널 글자는 모두 노트북 실제 출력 (`anim_02` 는 같은 명령을 다시 실행해 노트북 출력과 같은지 확인) |

**받은 자료** — 슬라이드 `linux교재.pdf` (`교재15 · 31. 리눅스`, 9쪽)와 정리 자료 `리눅스_ echo_cat 명령어.pdf` (2쪽). 교재 · 자료 PDF 는 올리지 않았다. 슬라이드가 쪽 · 장 번호로 가리키는 **리눅스 교재는 받지 않았다**.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `wsluser@PC:~/linux_practice$ 명령` | 터미널에 입력한 줄. 프롬프트는 `계정@컴퓨터:현재 폴더$` |
| 그 아래 줄 | 터미널에 나온 그대로 (컴퓨터 이름만 `PC` 로 바꿈) |
| `> ` 로 시작하는 줄 | 명령이 덜 끝나 셸이 다음 줄을 기다리는 이어 쓰기 프롬프트 (here document) |
| `[sudo] password for …:` · `Password:` · `New password:` | 비밀번호를 묻는 줄. 노트북이 무작위 비밀번호로 대신 답하고, 비밀번호는 화면에 나오지 않는다 (실제 터미널과 같음) |
| ⏳ | 실행하지 않음 (Windows PowerShell 단계) |
| `📝` | 수업 자료에서 고칠 점 · 보충 |

두 노트북 모두 실제로 끝까지 실행했고 파이썬 오류는 0개다. `Permission denied` · `not in the sudoers file` · `Is a directory` 같은 오류는 실험으로 일부러 낸 결과다.

정리한 곳은 WSL 이 아니라 작업 공간(클라우드 리눅스, Ubuntu 24.04.5)이라 커널 버전이 `6.18.44-fc-v5705` 로 나온다(WSL 은 `…-microsoft-standard-WSL2`). 작업 공간은 root 로 돌아서 'WSL 설치 때 만든 내 계정' 역할의 `wsluser`(sudo 그룹)를 만들어 썼고, 마지막에 `student` · `wsluser` · 실습 파일을 모두 지웠다.

## 실행 방법
1. 수업 방식 : PowerShell(관리자) `wsl --install` → 재부팅 → Ubuntu 창에서 사용자 이름 · 비밀번호 → 명령을 한 줄씩 입력
2. 노트북 : WSL Ubuntu 에서 `sudo apt install python3-venv strace` → `python3 -m venv ~/venv && source ~/venv/bin/activate` → `pip install notebook pexpect` → `jupyter notebook` → 위에서부터 실행. 각각 약 20초 걸리고, `linux_permissions_sudo` 는 처음에 **내 sudo 비밀번호**를 한 번 묻는다
3. 정리 환경 : Ubuntu 24.04.5 LTS · bash 5.2.21 · sudo 1.9.15p5 · adduser 3.137ubuntu1 · Python 3.13 · pexpect 4.9

## 교재 범위
| 슬라이드 (`교재15 · 31. 리눅스`) | 가리키는 리눅스 교재 | 오늘 노트 |
|---|---|---|
| p.3 리눅스 실습 환경 설정 | — | `linux_shell_basic_commands` 0절 |
| p.4 리눅스 기본 개념 | p.16~17 | 1절 |
| p.5 커널과 셸, 셸과 터미널 | p.45~49 | 2절 |
| p.6 실습 : 리눅스 기본 명령어 | 3 · 4 · 5장 · 6장(6.1절까지) · 9장 | 3~6절 · `linux_permissions_sudo` 2~4절 |
| p.7~8 권한 체계와 sudo 명령어 실습 | — | `linux_permissions_sudo` 1 · 5 · 6절 |

교재 원문을 받지 않아 장마다의 정확한 범위는 확인하지 못했다. 그래서 노트는 실습 명령 위주로 묶었다.

## 결과 요약
| 실습 | 결과 |
|---|---|
| 커널 · 배포판 | `Linux 6.18.44-fc-v5705` (작업 공간) · `Ubuntu 24.04.5 LTS` |
| 터미널 | `tty` → `/dev/pts/0` · 터미널 없이 → `not a tty` (종료 코드 1) |
| 셸 → 프로그램 → 커널 | `execve("/usr/bin/mkdir", ["mkdir", "my_folder"], …) = 0` → `mkdir("my_folder", 0777) = 0` |
| 파일 명령 | `rm project/backup` → `Is a directory` · `rmdir` → `Directory not empty` · `cp` 는 묻지 않고 덮어씀 · `cp -i` → `n` 이면 그대로 |
| `echo` | 따옴표 없음 → 공백 한 칸 · `"$HOME"` → `/home/wsluser` · `'$HOME'` → `$HOME` · `echo *` → 파일 이름들 |
| `>` / `>>` | 두 번째 `>` 에서 첫 문장이 사라짐 · `>>` 뒤 `wc -l` → **2** |
| here document | 정리 자료의 예 → **3줄** (`EOF가 …` 도 내용) · `<<'EOF'` → `$USER` 그대로 · `  EOF` → 내용 |
| 오류 · 덮어쓰기 막기 | `cat 없는파일 > out.txt` → `0 out.txt` · `2> err.txt` 에 오류 · `noclobber` → `cannot overwrite existing file` |
| sudo 1~2단계 | `adduser` : 그룹 · 사용자 1002 · 홈 · `users` 그룹 · `su -` 후 `groups=1002(student),100(users)` |
| sudo 3단계 | **`student is not in the sudoers file.`** · `echo $?` → `1` |
| sudo 4~5단계 | `sudo usermod` 는 비밀번호를 다시 묻지 않음 · `27(sudo)` · 다시 로그인 후 `apt update` 성공 (`Reading package lists... Done`) |
| 파일 권한 | `/etc/shadow` `-rw-r----- root shadow` → `Permission denied` · `chmod u+x` 뒤 스크립트 실행 · `umask 0002` → 664 / 775 |
| 다른 계정 | `600` → student `Permission denied` · `644` → 읽힘, `>>` 는 거절 · 남의 홈 `750` → 거절 · `sudo ls` → 열림 |
| 그룹 함정 | 로그인해 있던 셸은 `usermod -aG sudo` 뒤에도 `not in the sudoers file` → 다시 로그인하면 `root` · `-G dev` 만 → `student dev` |
