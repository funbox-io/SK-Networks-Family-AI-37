---
day: 076
date: 2026-12-24
weekday: 목
week: 17
phase: AI 활용 애플리케이션 개발
title: 리눅스 1일차 — WSL 실습 환경 · 커널과 셸 · 셸과 터미널 · 기본 명령어 · echo / cat 리다이렉션 · here document · 파일 권한 · chmod · umask · sudo 실습 (adduser · su · usermod -aG)
tags: linux, ubuntu, wsl, wsl2, powershell, kernel, shell, bash, terminal, tty, pty, system-call, strace, execve, pwd, cd, ls, file, mkdir, touch, cp, mv, rm, rmdir, ln, wildcard, type, which, help, man, alias, echo, printf, quoting, cat, redirection, stdout, stderr, here-document, eof, noclobber, permissions, rwx, chmod, umask, sudo, sudoers, su, adduser, usermod, gpasswd, groups, id, apt-update, deluser, pexpect
---

# Day 076 · 2026-12-24 (목)

`AI 활용 애플리케이션 개발` · 17주차

> **한 줄 요약** — 리눅스 첫 시간. Windows 에 **WSL**(`wsl --install`)로 Ubuntu 를 깔고, 명령 한 줄이 `사용자 → 터미널 → 셸(bash) → 프로그램 → 커널` 로 내려가는 길을 `strace` 로 확인했다. `mkdir my_folder` 를 치면 셸이 `/usr/bin/mkdir` 을 실행(`execve`)하고, 그 프로그램이 시스템 콜 `mkdir("my_folder", 0777) = 0` 으로 커널에 요청한다. 리다이렉션에서는 `>` 를 두 번 쓰자 첫 문장이 경고 없이 사라졌고(`>>` 는 덧붙임), `cat > study.txt <<EOF` 는 **줄 전체가 `EOF`** 인 줄에서만 끝나서 `EOF가 나오면 …` 줄은 내용으로 들어갔다. **sudo 5단계** 실습에서는 student 가 처음에 `student is not in the sudoers file.` 로 거절됐다가, `usermod -aG sudo` 뒤 **다시 로그인하자** `apt update` 가 됐다. 이미 로그인해 있던 셸은 그룹이 바뀐 뒤에도 계속 거절했고, `-a` 를 빼면 `sudo` · `users` 그룹이 사라졌다.

📂 실습 노트북
- [`lecture/linux_shell_basic_commands.ipynb`](./lecture/linux_shell_basic_commands.ipynb) — WSL · 리눅스 기본 개념 · 커널과 셸, 셸과 터미널(`tty` · `strace`) · 위치 · 둘러보기 · 파일 · 디렉터리 · 명령어 알아보기 · `echo` / `cat` · 리다이렉션 · here document
- [`lecture/linux_permissions_sudo.ipynb`](./lecture/linux_permissions_sudo.ipynb) — sudo 실습 5단계 · 파일 권한 · `chmod` · `umask` · 다른 계정에서 보기 · 그룹 바꾸기의 함정 두 가지 · 실습 계정 정리

📝 메모 → [`lecture/리눅스_echo_cat_명령어_수정본.md`](./lecture/리눅스_echo_cat_명령어_수정본.md) (정리 자료 `리눅스: echo/cat 명령어` 를 실행해 보고 고친 것)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션 5개 (GIF · mp4 영상)** (Manim 으로 제작 · 터미널 글자는 모두 노트북의 실제 출력)
📖 교재 → `교재15 · 31. 리눅스` 슬라이드 **p.1~9 전체** — p.3 WSL · p.4 기본 개념(리눅스 교재 **p.16~17**) · p.5 커널과 셸, 셸과 터미널(**p.45~49**) · p.6 실습(**3 · 4 · 5장 · 6장 6.1절까지 · 9장**) · p.7~8 sudo 실습. 리눅스 교재 PDF 는 받지 않아 장마다의 범위는 확인하지 못했다
⚙️ **설치 · 실행** — PowerShell(관리자)에서 `wsl --install` → 재부팅 → Ubuntu 창에서 사용자 이름 · 비밀번호. 노트북은 WSL Ubuntu 에서 `sudo apt install python3-venv strace` → `python3 -m venv ~/venv && source ~/venv/bin/activate` → `pip install notebook pexpect` → 위에서부터 실행 (가상 터미널에 실제 명령을 입력 · 비밀번호는 무작위로 만들고 찍지 않음 · 실습 계정과 파일은 마지막 칸에서 지움)

> **받은 자료** — 슬라이드 `linux교재.pdf`(교재15 · 9쪽)와 정리 자료 `리눅스_ echo_cat 명령어.pdf`(2쪽). 교재 · 자료 PDF 는 저장소에 올리지 않았고, 정리 자료는 고친 내용을 [수정본](./lecture/리눅스_echo_cat_명령어_수정본.md)으로 올렸다.

> **출력 표시** — `wsluser@PC:~$ 명령` 은 터미널에 입력한 줄, 그 아래는 터미널에 나온 그대로다. 작업 공간은 WSL 이 아닌 Ubuntu 24.04.5 이고, 컴퓨터 이름만 `PC` 로 바꿨다. `wsluser` 는 'WSL 설치 때 만든 내 계정' 역할이다. `📝` 는 고칠 점 · 보충.

---

## 1. WSL 실습 환경 (슬라이드 p.3)

```powershell
# PowerShell 을 '관리자 권한으로 실행'
wsl --install        # WSL 2 + 기본 배포판 Ubuntu
# 재부팅 → 자동으로 열리는 Ubuntu 창에서 사용자 이름 · 비밀번호 (비밀번호는 화면에 안 보이는 것이 정상)
wsl -l -v            # 확인 : 배포판 · 상태 · VERSION 2
```

- 📝 가상화(BIOS 의 VT-x / AMD-V)가 꺼져 있으면 Ubuntu 첫 실행에서 `0x80370102` 오류가 난다 → BIOS 에서 켜기 ([WSL 문제 해결](https://learn.microsoft.com/ko-kr/windows/wsl/troubleshooting)).
- 📝 사용자 이름은 **소문자로 시작**해야 한다(Ubuntu `adduser` 규칙). 여기서 정한 비밀번호는 Windows 비밀번호와 별개이고, 앞으로 `sudo` 가 물을 때 쓰는 **내 비밀번호**다.
- 📝 슬라이드 머리글의 `Famiy` 는 `Family` 오타.

## 2. 커널과 셸, 셸과 터미널 (슬라이드 p.5 · 교재 p.45~49)

```
[ 사용자 ]         키보드로 mkdir my_folder
   ▼
[ 터미널 ]         글자를 셸에 넘기고 결과를 화면에 그리는 창          tty → /dev/pts/0
   ▼
[ 셸 (bash) ]      명령 줄을 해석 → mkdir 프로그램을 찾아 실행         type mkdir → /usr/bin/mkdir
   ▼
[ mkdir 프로그램 ]  커널에 요청 = 시스템 콜 mkdir()
   ▼
[ 커널 ]           파일 시스템에 기록 → 디스크
```

```
$ strace -f -e trace=execve,mkdir /bin/bash -c 'mkdir my_folder'
execve("/bin/bash", ["/bin/bash", "-c", "mkdir my_folder"], …) = 0
execve("/usr/bin/mkdir", ["mkdir", "my_folder"], …) = 0
mkdir("my_folder", 0777)                = 0
```

![셸과 커널](./lecture/images/anim_01_shell_kernel.gif)

🎥 [영상(mp4) 바로 재생](https://cdn.jsdelivr.net/gh/funbox-io/SK-Networks-Family-AI-37@c274f3ded2/days/2026-12-24/lecture/images/anim_01_shell_kernel.mp4) · [파일](./lecture/images/anim_01_shell_kernel.mp4)

🎬 `mkdir my_folder` 한 줄이 내려가는 다섯 단계. 터미널(`/dev/pts/0`), 셸(`execve /bin/bash`), 프로그램(`execve /usr/bin/mkdir`), 커널(`mkdir("my_folder", 0777) = 0`), 디스크(`ls -d my_folder`) 순서이고, 단계마다 오른쪽은 그 순간의 실제 출력이다.

- 📝 슬라이드 그림(`사용자 → 배쉬 → 커널 → 하드웨어`)에는 제목에 나오는 **터미널이 없다**. 또 셸이 커널에 '번역된 신호' 를 보내는 것이 아니다. 셸은 **프로그램을 실행**하고, 그 프로그램이 **시스템 콜**로 커널에 요청한다.
- 노트북이 터미널 없이 `tty` 를 실행하면 `not a tty` 가 나온다. 셸 · 명령은 터미널 없이도 돌고, 터미널은 입출력 창일 뿐이다. `cd` 는 셸 안의 명령(builtin)이고 `mkdir` 은 별도 프로그램이다.

## 3. 기본 명령어 (실습 범위 교재 3~5장)

| 묶음 | 명령 | 해 본 결과 |
|---|---|---|
| 위치 · 둘러보기 | `pwd` · `cd /etc` · `cd -` · `cd ..` · `ls -a` · `ls -l` · `ls -ld` · `file` | `/etc/os-release -> ../usr/lib/os-release` (바로 가기) · `/tmp` 는 `drwxrwxrwt` · 홈은 `drwxr-x---` |
| 파일 · 디렉터리 | `mkdir -p` · `touch` · `cp` · `cp -r` · `mv` · `rm` · `rmdir` · `rm -r` · `ln -s` · `*` | `rm 폴더` → `Is a directory` · `rmdir` → `Directory not empty` · `rm -r` 로 삭제 |
| 명령어 알아보기 | `type` · `which` · `help` · `--help` · `man` · `alias` | `ll is aliased to 'ls -alF'` · 작업 공간은 최소 설치라 `man` 대신 `unminimize` 안내 |

![파일 명령](./lecture/images/anim_02_file_commands.gif)

🎥 [영상(mp4) 바로 재생](https://cdn.jsdelivr.net/gh/funbox-io/SK-Networks-Family-AI-37@c274f3ded2/days/2026-12-24/lecture/images/anim_02_file_commands.mp4) · [파일](./lecture/images/anim_02_file_commands.mp4)

🎬 명령 8개를 차례로 실행하면서 매번 `find project | sort` 로 본 폴더 나무다. 새로 생긴 것은 초록, 지워진 것은 빨강이고, 실패한 `rm project/backup` 은 터미널에 빨간 오류로 남는다.

- 📝 `cp new.txt keep.txt` 는 **묻지 않고 덮어썼다** (`cp -i` 는 물어봄). `rm` 은 **휴지통이 없다**.

## 4. `echo` · `cat` · 리다이렉션 (정리 자료 · 교재 6.1절)

```bash
echo "저장할 한 줄 문자열입니다." > memo.txt   # 만들기
echo "두 번째 문장" > memo.txt               # 다시 > → 첫 문장이 사라짐
echo "세 번째 문장" >> memo.txt              # >> → 덧붙임 (2줄)

cat > study.txt <<EOF                        # 정리 자료의 예 그대로
리눅스 리다이렉션 실습 중입니다.
첫 번째 줄은 표준 출력(stdout)을 파일로 보냅니다.
EOF가 나오면 입력을 자동으로 종료합니다.
EOF
```

![리다이렉션](./lecture/images/anim_03_redirection.gif)

🎥 [영상(mp4) 바로 재생](https://cdn.jsdelivr.net/gh/funbox-io/SK-Networks-Family-AI-37@c274f3ded2/days/2026-12-24/lecture/images/anim_03_redirection.mp4) · [파일](./lecture/images/anim_03_redirection.mp4)

🎬 `>` · `>>` · `<<EOF` 를 쓸 때마다 파일 내용(실제 `cat` 출력)이 어떻게 바뀌는지 보여 준다. 덮어써서 지워진 줄은 빨강, 새로 들어간 줄은 초록이다. 노랑은 끝 표시처럼 보이지만 내용으로 들어간 줄(`EOF가 …` · `  EOF`)이다.

| 실험 | 결과 |
|---|---|
| `echo 안녕하세요      리눅스` / `"…"` | `안녕하세요 리눅스` (공백 한 칸) / 공백 그대로 |
| `echo "$HOME"` / `echo '$HOME'` | `/home/wsluser` / `$HOME` |
| `cat <<EOF` / `cat <<'EOF'` 안의 `$USER` · `$(date +%Y)` | `wsluser` · `2026` / 글자 그대로 |
| `  EOF`(앞에 공백) | 끝 표시가 아니라 **내용**으로 들어감 |
| `cat 없는파일.txt > out.txt` | 오류는 화면에 · `out.txt` 는 **0바이트**로 생김 → 오류는 `2>` |
| `set -o noclobber` 뒤 `>` | `cannot overwrite existing file` · `>|` 로만 덮어씀 |

- 📝 '큰 따옴표 사용' 은 필수가 아니다. 큰따옴표는 공백을 지키되 `$변수` 를 값으로 바꾸고, 작은따옴표는 글자 그대로 둔다.
- 📝 '파일 생성 및 내용 **추가**' 인데 예시는 `>`(덮어쓰기)뿐이다. 추가는 **`>>`**.
- 📝 '`<<EOF` 와 `EOF` 사이의 문자열 **저장**' — `<<EOF` 는 그 줄들을 `cat` 의 **입력으로 넣고**, 저장은 `> 파일` 이 한다. 입력은 **줄 전체가 정확히 `EOF`** 인 줄에서만 끝난다.

## 5. 권한 체계와 `sudo` 실습 5단계 (슬라이드 p.7~8)

| 단계 | 명령 | 실제 결과 |
|---|---|---|
| 1 | `sudo adduser student` | `[sudo] password for wsluser:` → 그룹 · 사용자 · 홈 생성 → `New password:` ×2 → 이름 등 Enter → `Y` → `users` 그룹에 추가 |
| 2 | `su - student` | `Password:`(student 의 것) → `student@PC:~$` · `groups=1002(student),100(users)` |
| 3 | `sudo apt update` | `[sudo] password for student:` → **`student is not in the sudoers file.`** (종료 코드 1) |
| 4 | `exit` → `sudo usermod -aG sudo student` | 비밀번호를 **다시 묻지 않음**(15분 기억) · `id student` 에 `27(sudo)` |
| 5 | `su - student` → `sudo apt update` | `To run a command as administrator …` 안내 → `Hit:1 …` → `Reading package lists... Done` → 성공 |

![sudo 5단계](./lecture/images/anim_04_sudo_five_steps.gif)

🎥 [영상(mp4) 바로 재생](https://cdn.jsdelivr.net/gh/funbox-io/SK-Networks-Family-AI-37@c274f3ded2/days/2026-12-24/lecture/images/anim_04_sudo_five_steps.mp4) · [파일](./lecture/images/anim_04_sudo_five_steps.mp4)

🎬 슬라이드의 5단계를 터미널에서 그대로 따라 한 화면이다. 단계마다 지금 누구인지(`wsluser` / `student`), student 의 그룹(4단계에서 `sudo` 가 생김), `sudo` 의 결과(거절 → 성공)가 바뀐다.

- 📝 `su` 는 **바꿀 계정의 비밀번호**를, `sudo` 는 **내 비밀번호**를 묻는다. Ubuntu sudo 는 확인한 뒤 같은 터미널에서 15분 동안 다시 묻지 않는다(`Authentication timestamp timeout: 15.0 minutes`).
- 📝 실습이 끝나면 sudo 를 가진 연습 계정을 남기지 않는다: `sudo deluser --remove-home student` (sudo 만 뺄 때는 `sudo deluser student sudo`). `apt update` 는 패키지 **목록만** 새로 받는다.

## 6. 파일 권한 · `chmod` · `umask` (교재 9장)

| 실험 | 결과 |
|---|---|
| `ls -l /etc/shadow` · `head -1 /etc/shadow` | `-rw-r----- root shadow` → `Permission denied` · `sudo wc -l` 로는 읽힘 |
| `./hello.sh` → `chmod u+x` | `Permission denied` → `-rwxrw-r--` 후 `안녕하세요, wsluser 님` |
| `chmod 600` / `644` / `u=rwx,g=rx,o=` | `-rw-------` / `-rw-r--r--` / `-rwxr-x---` (`750`) |
| `umask` → 새 파일 · 폴더 | `0002` → `-rw-rw-r--`(664) · `drwxrwxr-x`(775) |
| student 가 `600` 파일 `cat` → `644` 로 바꾼 뒤 | `Permission denied` → `비밀 메모` · `>>` 는 여전히 `Permission denied` |
| student 가 `ls /home/wsluser` · `sudo ls /home/wsluser` | `Permission denied`(홈 `750`) · root 로는 `perm_practice` |

![파일 권한](./lecture/images/anim_05_permissions.gif)

🎥 [영상(mp4) 바로 재생](https://cdn.jsdelivr.net/gh/funbox-io/SK-Networks-Family-AI-37@c274f3ded2/days/2026-12-24/lecture/images/anim_05_permissions.mp4) · [파일](./lecture/images/anim_05_permissions.mp4)

🎬 `secret.txt` 의 권한 9칸이 `600` → `644` 로 바뀔 때 student 터미널의 결과가 어떻게 달라지는지 보여 준다. 나머지(o)의 `r` 이 켜지자 `cat` 은 읽혔지만 `w` 가 없어서 `>>` 는 거절됐다. 마지막 장면은 권한 칸을 보지 않는 root(`sudo`)다.

- `r 4 · w 2 · x 1` 을 자리마다 더한다: `7 rwx · 6 rw- · 5 r-x · 4 r--`.
- 프로그램은 폴더를 `0777` 로 달라고 하고(2절의 `strace`), 커널은 `umask` 에 켜진 권한을 빼고 만든다. 그래서 `775` 가 됐다.

## 7. 그룹 바꾸기의 함정 두 가지

| 실험 | 결과 |
|---|---|
| student 가 로그인해 있는 동안 `sudo usermod -aG sudo student` | 그 셸의 `id -nG` 는 `student users`, `id -nG student` 는 `student sudo users`. 그 셸의 `sudo whoami` 는 **`not in the sudoers file`** |
| 다시 `su - student` | `id -nG` 에 `sudo` 가 생기고 `sudo whoami` → `root` |
| `usermod -aG dev` 와 `usermod -G dev` 비교 | `-aG` 는 `student sudo users dev`, `-G` 만 쓰면 **`student dev`** (sudo · users 가 사라짐) |

- 📝 그래서 슬라이드 4단계의 `exit` 와 5단계의 `su -` 가 꼭 필요하다. 그룹은 **새 로그인부터** 반영된다. 내 계정에 `-a` 없이 `-G` 를 쓰면 **내가 sudo 를 잃는다**.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| WSL | `wsl --install` → 재부팅 → Ubuntu 계정 · 비밀번호는 sudo 용 · 확인 `wsl -l -v` |
| 커널 · 셸 · 터미널 | 터미널 = 입출력 창 · 셸 = 명령 해석 · 프로그램 실행(`execve`) · 커널 = 시스템 콜 처리 |
| 기본 명령 | `pwd` `cd` `ls -l` · `mkdir -p` `cp -r` `mv` `rm -r` · `type` `which` `--help` · `cp` · `rm` 은 묻지 않음 |
| 리다이렉션 | `>` 덮어쓰기(먼저 비움) · `>>` 덧붙이기 · `2>` 오류 · `noclobber` |
| here document | `<<EOF` 는 입력 · 줄 전체가 `EOF` 일 때 끝 · `<<'EOF'` 는 글자 그대로 |
| 권한 | `rwx` × 주인 · 그룹 · 나머지 · `chmod 644 / 755 / 600` · `umask` |
| sudo | `sudo` 그룹이면 root 로 실행 · `su` 는 남의 비밀번호, `sudo` 는 내 비밀번호 · `usermod -aG` + 다시 로그인 |

## 🔁 복습

**수업 자료에서 고친 부분 (📝)**
- [x] 슬라이드 p.3 : WSL 가상화 오류 `0x80370102` · 사용자 이름은 소문자로 시작 · 이 비밀번호가 sudo 비밀번호
- [x] 슬라이드 머리글 : `Famiy` → `Family`
- [x] 슬라이드 p.5 그림 : 사용자와 셸 사이에 **터미널** · 셸은 프로그램을 실행하고 프로그램이 **시스템 콜**로 요청 (`strace` 로 확인)
- [x] 정리 자료 `echo` 1) '큰 따옴표 사용' → 필수 아님 · 공백 · `$변수` · `*` 처리가 달라짐
- [x] 정리 자료 `echo` 2) 'print 와 같은 역할' → 줄바꿈을 붙이는 점이 같음 · 형식은 `printf`
- [x] 정리 자료 '파일 생성 및 내용 추가' → 추가는 `>>`
- [x] 정리 자료 `cat` '`<<EOF` 와 `EOF` 사이의 문자열 저장' → `<<EOF` 는 입력, 저장은 `> 파일`
- [x] 정리 자료 `cat` 'EOF 가 나오면 자동 종료' → 줄 전체가 정확히 `EOF` 일 때만 · `<<'EOF'`
- [x] 슬라이드 p.8 4단계 : `-a` 를 빼면 기존 보조 그룹이 사라짐 · 그룹은 다시 로그인해야 반영
- [x] 실습 뒤 연습 계정 지우기 `sudo deluser --remove-home student`

**직접 해본 것**
- `pexpect` 로 가상 터미널에 로그인 셸을 띄워 슬라이드 명령을 그대로 입력했다. 비밀번호는 무작위로 만들어 노트북이 대신 답했다
- `tty` 를 터미널 안과 밖에서 비교하고, `strace` 로 `execve` → `mkdir()` 시스템 콜을 확인했다
- `cp` 덮어쓰기 · `cp -i` · `rm` / `rmdir` 오류, 따옴표 · `*` · `echo -n` · `printf`
- `>` 두 번 · `>>` · here document(덧붙이기 · `'EOF'` · 공백 있는 `EOF`) · `cat > 파일` + Ctrl+D · `2>` · `noclobber`
- sudo 5단계를 그대로 하고, 터미널 두 개로 student 의 권한(600 / 644 · 남의 홈 · `sudo`) · 로그인해 있던 셸의 그룹 · `-G` 와 `-aG` 를 비교했다

**막혔던 부분 / 질문**
- [ ] 교재 6장의 6.2절 이후(파이프 `|` · `2>&1` · `tee`)는 다음 시간에 나갈까?
- [ ] 교재 9장의 `chown` · `chgrp` · 특수 권한(`setuid` · sticky bit `t`)은 어디까지 다룰까?
- [ ] WSL 에서 Windows 파일(`/mnt/c/…`)을 열면 권한이 어떻게 보일까?
- [ ] `sudo` 대신 `su -` 로 root 셸을 여는 것과는 무엇이 다를까? (로그 · 실수 위험)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- WSL — [설치 (Microsoft Learn)](https://learn.microsoft.com/ko-kr/windows/wsl/install) · [문제 해결 (`0x80370102` 등)](https://learn.microsoft.com/ko-kr/windows/wsl/troubleshooting) · [Ubuntu on WSL 문서](https://documentation.ubuntu.com/wsl/latest/)
- Bash 설명서 — [리다이렉션 · Here Documents](https://www.gnu.org/software/bash/manual/html_node/Redirections.html) · [따옴표 (Quoting)](https://www.gnu.org/software/bash/manual/html_node/Quoting.html)
- 명령 설명서 — [`chmod`](https://man7.org/linux/man-pages/man1/chmod.1.html) · [`umask`](https://man7.org/linux/man-pages/man2/umask.2.html) · [`usermod`](https://man7.org/linux/man-pages/man8/usermod.8.html) · [`su`](https://man7.org/linux/man-pages/man1/su.1.html) · [`adduser` (Ubuntu 24.04)](https://manpages.ubuntu.com/manpages/noble/man8/adduser.8.html) · [`strace`](https://man7.org/linux/man-pages/man1/strace.1.html) · [`execve(2)`](https://man7.org/linux/man-pages/man2/execve.2.html) · [`mkdir(2)`](https://man7.org/linux/man-pages/man2/mkdir.2.html)
- sudo — [`sudo` 설명서](https://www.sudo.ws/docs/man/sudo.man/) · [`sudoers` 설명서](https://www.sudo.ws/docs/man/sudoers.man/)
- 더 읽기 — [The Linux Command Line (William Shotts, 무료 공개)](https://linuxcommand.org/tlcl.php) · [pexpect 문서](https://pexpect.readthedocs.io/en/stable/)
