import os
import ssl
from ftplib import FTP_TLS, error_perm
from check import DIST, check


def publish(env):
    if (env.get("GITHUB_EVENT_NAME"), env.get("GITHUB_REF"), env.get("GITHUB_RUN_ATTEMPT")) != (
            "workflow_dispatch", "refs/heads/main", "1"):
        raise ValueError("Nur ein neuer manueller Lauf auf main ist zulässig")
    upload = env["MODE"] == "Veröffentlichen"
    if upload and env.get("CONFIRMATION") != "fmaur.ch":
        raise ValueError("Bestätigung fehlt")
    if not upload and env["MODE"] != "Verbindung testen":
        raise ValueError("Unbekannte Aktion")
    for key in ("FTPS_HOST", "FTPS_DIR", "FTPS_USER", "FTPS_PASSWORD"):
        if not env.get(key):
            raise ValueError(f"{key} fehlt")
    files = check()
    with FTP_TLS(context=ssl.create_default_context(), timeout=30) as ftp:
        ftp.connect(env["FTPS_HOST"], int(env.get("FTPS_PORT") or 21))
        ftp.login(env["FTPS_USER"], env["FTPS_PASSWORD"])
        ftp.prot_p()
        ftp.cwd(env["FTPS_DIR"])
        base = ftp.pwd()
        if not base.startswith("/") or not any(n.split("/")[-1] == "index.html" for n in ftp.nlst()):
            raise ValueError("Zielordner mit bestehender index.html erwartet")
        print(f"FTPS bereit. Ziel: {base}")
        if not upload:
            return
        for name in files:
            ftp.cwd(base)
            *folders, filename = name.split("/")
            for folder in folders:
                try:
                    ftp.cwd(folder)
                except error_perm as exc:
                    if not str(exc).startswith("550"):
                        raise
                    ftp.mkd(folder)
                    ftp.cwd(folder)
            print(f"Übertrage {name}")
            with (DIST / name).open("rb") as stream:
                ftp.storbinary("STOR " + filename, stream)


if __name__ == "__main__":
    publish(os.environ)
