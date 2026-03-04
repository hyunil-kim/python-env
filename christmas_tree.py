#!/usr/bin/env python3
"""
눈 내리는 크리스마스 트리 - 터미널 애니메이션

사용법:
  python christmas_tree.py            # Ctrl-C로 종료
  python christmas_tree.py --duration 6   # 6초간 실행 후 종료 (테스트용)

"""
import sys
import time
import random
import shutil
import argparse
import wave
import struct
import math
import tempfile
import subprocess
import os

GREEN = '\033[32m'
YELLOW = '\033[33m'
WHITE = '\033[97m'
RESET = '\033[0m'


def build_tree(rows=12):
    """트리 모양을 문자열 행 리스트로 생성한다."""
    tree_lines = []
    for i in range(rows):
        leaves = '▲' * (2 * i + 1)
        tree_lines.append(leaves)
    # trunk
    trunk_width = max(1, rows // 4)
    trunk = '|' * trunk_width
    tree_lines.append(trunk)
    tree_lines.append(trunk)
    return tree_lines


def render_frame(tree_lines, snow, width, pad_left):
    """주어진 눈 위치로 화면 문자열을 생성한다."""
    h = len(tree_lines)
    out_lines = []
    for r in range(h):
        line = list(' ' * width)
        # center tree in its area
        t = tree_lines[r]
        start = (width - len(t)) // 2
        for i, ch in enumerate(t):
            # tree color
            if ch == '|' :
                line[start + i] = f"{YELLOW}{ch}{RESET}"
            else:
                line[start + i] = f"{GREEN}{ch}{RESET}"

        # overlay snow
        for (sx, sy) in snow:
            if sy == r and 0 <= sx < width:
                line[sx] = f"{WHITE}*{RESET}"

        out_lines.append(' ' * pad_left + ''.join(line))
    return '\n'.join(out_lines)


def run_animation(duration=None):
    cols, rows = shutil.get_terminal_size((80, 24))
    tree = build_tree(rows=12)
    width = max(len(line) for line in tree) + 10
    pad_left = max(0, (cols - width) // 2)

    snow = []  # list of (x, y)
    t0 = time.time()
    frame = 0
    try:
        while True:
            # spawn new snowflakes randomly across width
            for _ in range(random.randint(1, 3)):
                snow.append((random.randint(0, width - 1), 0))

            # clear screen
            sys.stdout.write('\033[H\033[J')

            # render
            print(render_frame(tree, snow, width, pad_left))
            print('\n' + ' ' * pad_left + "메리 크리스마스! (Ctrl-C로 종료)")

            # advance snow
            new_snow = []
            for (x, y) in snow:
                ny = y + 1
                # keep snow within tree height + margin
                if ny < len(tree) + 3:
                    new_snow.append((x, ny))
            snow = new_snow

            time.sleep(0.18)
            frame += 1

            if duration is not None and (time.time() - t0) >= duration:
                break
    except KeyboardInterrupt:
        pass


def play_melody():
    """간단한 'We Wish You a Merry Christmas' 멜로디를 WAV로 생성해 afplay로 재생합니다 (macOS 전용).

    afplay가 없으면 메시지 출력 후 건너뜁니다.
    """
    # 음계 주파수(평균 A4=440Hz 기준)
    NOTE_FREQ = {
        'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
        'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'F5': 698.46, 'G5': 783.99, 'A5': 880.00, 'B5': 987.77,
        'REST': None,
    }

    # 'Jingle Bells' (단순화된 캐롤 멜로디)
    # 음표는 (노트, 길이초)
    melody = [
        ('E4', 0.25), ('E4', 0.25), ('E4', 0.5),
        ('E4', 0.25), ('E4', 0.25), ('E4', 0.5),
        ('E4', 0.25), ('G4', 0.25), ('C4', 0.25), ('D4', 0.25), ('E4', 1.0),
        ('F4', 0.25), ('F4', 0.25), ('F4', 0.25), ('F4', 0.25), ('F4', 0.5),
        ('E4', 0.25), ('E4', 0.25), ('E4', 0.25), ('E4', 0.25), ('E4', 0.5),
        ('D4', 0.25), ('D4', 0.25), ('E4', 0.25), ('D4', 0.5), ('G4', 1.0),
    ]

    sample_rate = 44100
    amplitude = 0.5

    frames = []
    for note, dur in melody:
        samples = int(sample_rate * dur)
        freq = NOTE_FREQ.get(note)
        if freq is None:
            # REST
            frames.extend([0] * samples)
        else:
            for i in range(samples):
                t = i / sample_rate
                value = int(32767 * amplitude * math.sin(2 * math.pi * freq * t))
                frames.append(value)

    # write to temp wav
    try:
        fd, path = tempfile.mkstemp(suffix='.wav')
        os.close(fd)
        with wave.open(path, 'w') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(b''.join(struct.pack('<h', f) for f in frames))

        # play with afplay (macOS)
        if shutil.which('afplay'):
            subprocess.Popen(['afplay', path])
        else:
            print('afplay not found; skipping melody playback')
    finally:
        # remove file shortly after to allow playback to start
        def _cleanup(p):
            try:
                time.sleep(2.0)
                if os.path.exists(p):
                    os.remove(p)
            except Exception:
                pass

        # spawn cleanup in background
        try:
            import threading
            threading.Thread(target=_cleanup, args=(path,), daemon=True).start()
        except Exception:
            pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--duration', type=float, default=None, help='초 단위 실행 시간 (테스트용)')
    p.add_argument('--play-melody', action='store_true', help='프로그램 시작 시 캐롤(beep) 재생')
    args = p.parse_args()
    if args.play_melody:
        play_melody()
    run_animation(duration=args.duration)


if __name__ == '__main__':
    main()
