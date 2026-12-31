#!/usr/bin/env python3
"""Same-user update handshake and repair for the installed legacy helper."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import tempfile


INSTALL_DIR = Path('/usr/local/lib/machinista')
STATE_DIR = Path('/var/lib/machinista-updater')
LEASE = Path('/run/machinista-power/maintenance.lock')
LEGACY_HELPER_SHA256 = '651f5d98568b85876e9d5cd04448f3a7e5ab173d4eb33fdf2bf9d3359fe7b85c'


def control_socket(root):
    # The Sound runtime uses cache when samples is mounted from shared exFAT.
    directory = 'cache' if (root / 'samples').is_mount() else 'samples'
    return root / directory / '.sound-control.sock'


def prepare(root):
    endpoint = control_socket(root)
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(8)
        try:
            connection.connect(str(endpoint))
        except OSError as error:
            raise OSError(f'Cannot reach the Sound runtime at {endpoint}: {error.strerror}') from error
        connection.sendall(b'{"operation":"update_prepare"}\n')
        with connection.makefile('rb') as stream:
            raw = stream.readline(8193)
    if len(raw) > 8192 or not raw.endswith(b'\n'):
        raise ValueError('Update handshake did not return a complete response.')
    result = json.loads(raw)
    if not isinstance(result, dict) or result.get('ok') is not True:
        detail = result.get('error') if isinstance(result, dict) else None
        raise ValueError(detail or 'Application not ready.')


def require_root_path(path, kind):
    info = path.lstat()
    if not kind(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
        raise ValueError(f'Unexpected ownership or permissions: {path}')
    return info


def repair_installed():
    if os.geteuid() != 0:
        raise ValueError('Run the repair with sudo.')
    target = INSTALL_DIR / 'update_rpc.py'
    for folder in (INSTALL_DIR, STATE_DIR, LEASE.parent):
        if folder.resolve() != folder:
            raise ValueError(f'Unexpected symbolic link: {folder}')
        info = folder.lstat()
        # The power service allows the application group into its runtime directory.
        if folder == LEASE.parent:
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o002:
                raise ValueError(f'Unexpected ownership or permissions: {folder}')
        else:
            require_root_path(folder, stat.S_ISDIR)
    flags = os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(LEASE, flags, 0o600), 'wb') as lock:
        info = os.fstat(lock.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0:
            raise ValueError('Unexpected maintenance lock.')
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError('An update or power operation is running. Try again when it finishes.') from error
        if (STATE_DIR / 'transaction.json').exists():
            raise ValueError('The updater has an unfinished transaction. Let it recover first.')
        info = require_root_path(target, stat.S_ISREG)
        previous = target.read_bytes()
        replacement = Path(__file__).read_bytes()
        if previous == replacement:
            print('The updater helper is already repaired.')
            return
        if hashlib.sha256(previous).hexdigest() != LEGACY_HELPER_SHA256:
            raise ValueError('This installation has a different updater helper. No files were modified.')
        backup = STATE_DIR / 'update_rpc.py.before-shared-storage-repair'
        try:
            with backup.open('xb') as stream:
                stream.write(previous)
                stream.flush()
                os.fsync(stream.fileno())
        except FileExistsError:
            require_root_path(backup, stat.S_ISREG)
            if backup.read_bytes() != previous:
                raise ValueError(f'The existing backup differs: {backup}') from None
        with tempfile.NamedTemporaryFile(dir=INSTALL_DIR, delete=False) as stream:
            pending = Path(stream.name)
            try:
                stream.write(replacement)
                stream.flush()
                os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode))
                os.fsync(stream.fileno())
                os.replace(pending, target)
            finally:
                pending.unlink(missing_ok=True)
        for directory in (STATE_DIR, INSTALL_DIR):
            fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    print('Updater repaired. Run System → Update → Beta → Check → Install again.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--root', type=Path)
    action.add_argument('--repair-installed', action='store_true')
    args = parser.parse_args()
    try:
        if args.repair_installed:
            repair_installed()
        else:
            prepare(args.root)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
