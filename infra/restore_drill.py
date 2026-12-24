"""Rehearse a PostgreSQL dump/restore and protected-file archive using disposable Docker Compose DB."""
import hashlib
import subprocess

PREFIX = ["docker", "compose", "exec", "-T"]


def run(service, *cmd, stdin=None):
    result = subprocess.run(PREFIX + [service] + list(cmd), input=stdin,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if result.returncode:
        raise RuntimeError((PREFIX + [service] + list(cmd), result.stderr.decode(errors="replace")[-1500:]))
    return result.stdout


def main():
    backup = run("db", "pg_dump", "-U", "munipermit", "-d", "munipermit", "--format=custom")
    if len(backup) < 1000:
        raise RuntimeError("Backup unexpectedly small")
    target = "munipermit_restore_test"
    run("db", "psql", "-U", "munipermit", "-d", "postgres", "-c", "CREATE DATABASE " + target)
    try:
        run("db", "pg_restore", "-U", "munipermit", "-d", target, "--no-owner", stdin=backup)
        def count(database):
            return int(run("db", "psql", "-U", "munipermit", "-d", database,
                           "-A", "-t", "-c", "SELECT COUNT(*) FROM permits_application").strip())
        original, copied = count("munipermit"), count(target)
        if original < 500 or original != copied:
            raise AssertionError(f"Application count mismatch original={original}, restored={copied}")
        script = (
            "from pathlib import Path; import tempfile,tarfile,hashlib;"
            "root=Path('/app/protected_uploads');"
            "assert root.exists();"
            "files=[p for p in root.rglob('*') if p.is_file()];"
            "assert files, 'No protected documents to back up';"
            "tmp=tempfile.TemporaryDirectory();"
            "arc=Path(tmp.name)/'documents.tar.gz';"
            "tar=tarfile.open(arc,'w:gz');tar.add(root,arcname='files');tar.close();"
            "target=Path(tmp.name)/'restored';target.mkdir();"
            "tar=tarfile.open(arc,'r:gz');tar.extractall(path=target,filter='data');tar.close();"
            "assert all(hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((target/'files'/p.relative_to(root)).read_bytes()).digest() for p in files);"
            "print('Protected-file archive and restore validated:',len(files))"
        )
        output = run("backend", "python", "-c", script).decode()
        print("PASS database dump/restore:", original, "applications; bytes:", len(backup))
        print(output.strip())
    finally:
        run("db", "psql", "-U", "munipermit", "-d", "postgres", "-c", "DROP DATABASE " + target)


if __name__ == "__main__":
    main()
