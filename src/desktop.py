import argparse
import ctypes
import ipaddress
import json
import msvcrt
import os
import socket
import sys
import threading
import time
import traceback
from contextlib import closing
from pathlib import Path

import qrcode
from qrcode.image.pure import PyPNGImage

from server import Server, connect, initialize, online_count, store_password


LOCAL = '127.0.0.1'


def addresses():
    ips = {LOCAL}
    # Windows may omit hotspot interfaces from hostname resolution.
    size = ctypes.c_ulong()
    get_table = ctypes.windll.iphlpapi.GetIpAddrTable
    if get_table(None, ctypes.byref(size), 0) == 122:
        buffer = ctypes.create_string_buffer(size.value)
        if get_table(buffer, ctypes.byref(size), 0) == 0:
            data = buffer.raw
            count = int.from_bytes(data[:4], 'little')
            for index in range(count):
                offset = 4 + 24 * index
                address = ipaddress.IPv4Address(data[offset:offset + 4])
                if not (address.is_loopback or address.is_link_local or address.is_unspecified):
                    ips.add(str(address))
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = ipaddress.IPv4Address(info[4][0])
            if not (address.is_loopback or address.is_link_local or address.is_unspecified):
                ips.add(str(address))
    except OSError:
        pass
    return sorted(ips, key=lambda ip: (ip != '192.168.137.1', ip == LOCAL,
                                       not ipaddress.IPv4Address(ip).is_private, ip))


def publish_dashboard(data, port, db_path, stop, server):
    status_path = data / 'dashboard.json'
    temporary = status_path.with_suffix('.tmp')
    images = {}
    while not stop.is_set():
        urls = []
        for ip in addresses():
            url = f'http://{ip}:{port}'
            image = f'qr-{ip}-{port}.png'
            if url not in images:
                matrix = qrcode.QRCode(box_size=6, border=4)
                matrix.add_data(url)
                with (data / image).open('wb') as stream:
                    matrix.make_image(image_factory=PyPNGImage).save(stream)
                images[url] = image
            urls.append({'Url': url, 'Image': image})
        with closing(connect(db_path)) as db:
            now = time.monotonic()
            remote = sum(now - seen <= 120 for seen in server.remote_seen.copy().values())
            snapshot = {'Online': online_count(db), 'Addresses': urls, 'Port': port, 'Remote': remote}
        temporary.write_text(json.dumps(snapshot), encoding='utf-8')
        try:
            os.replace(temporary, status_path)
        except PermissionError:
            pass
        stop.wait(3)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path(__file__).resolve().parents[1] / 'data')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--headless', action='store_true')
    parser.add_argument('--managed', action='store_true')
    utility = parser.add_mutually_exclusive_group()
    utility.add_argument('--reset-teacher', action='store_true')
    utility.add_argument('--import-aos', action='store_true')
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    path = args.data / 'classroom.sqlite3'
    if args.reset_teacher or args.import_aos:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    if args.reset_teacher:
        secret = sys.stdin.buffer.read().decode('utf-8-sig').strip()
        if not 8 <= len(secret) <= 200:
            raise ValueError('Пароль должен содержать от 8 до 200 символов.')
        initialize(path)
        with closing(connect(path)) as db, db:
            db.execute("INSERT INTO settings VALUES ('password', ?) "
                       "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (store_password(secret),))
            db.execute('DELETE FROM sessions WHERE student_id IS NULL')
        print('Пароль преподавателя изменён.')
        return
    if args.import_aos:
        from aos import import_courses

        selected = sys.stdin.buffer.read().decode('utf-8-sig').rstrip('\r\n')
        if not selected:
            raise ValueError('Выберите папку курса.')
        source = Path(selected)
        result = import_courses(source, path)
        print(f"Добавлено черновиков: {result['courses']}. Уроков: {result['lessons']}. "
              f"Заданий с ручной проверкой: {result['checks']}. Уже были импортированы: {result['skipped']}.")
        return
    with (args.data / 'server.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        with Server(('0.0.0.0', args.port), path) as server:
            port = server.server_address[1]
            stop = threading.Event()
            board = threading.Thread(target=publish_dashboard, args=(args.data, port, path, stop, server), daemon=True)
            board.start()
            if args.managed:
                def stop_on_close():
                    sys.stdin.buffer.read()
                    server.shutdown()

                threading.Thread(target=stop_on_close, daemon=True).start()
            print(f'Listening on port {port}', flush=True)
            try:
                server.serve_forever()
            finally:
                stop.set()
                board.join(timeout=4)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        if '--managed' in sys.argv:
            log = Path(__file__).resolve().parents[1] / 'startup.log'
            log.write_text(traceback.format_exc(), encoding='utf-8')
        raise
