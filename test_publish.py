import unittest
from unittest.mock import patch
from publish import publish


@patch("publish.FTP_TLS")
class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.env = dict(GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_REF="refs/heads/main",
                        GITHUB_RUN_ATTEMPT="1", MODE="Veröffentlichen", CONFIRMATION="fmaur.ch",
                        FTPS_HOST="test.invalid", FTPS_DIR="httpdocs", FTPS_USER="test",
                        FTPS_PASSWORD="dummy")

    def test_guards(self, client):
        for key, value in [("GITHUB_EVENT_NAME", "push"), ("GITHUB_REF", "refs/heads/redesign"),
                           ("GITHUB_RUN_ATTEMPT", "2"), ("CONFIRMATION", ""),
                           ("MODE", "unbekannt"), ("FTPS_PASSWORD", "")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                publish({**self.env, key: value})
        client.assert_not_called()

    def test_connection(self, client):
        ftp = client.return_value.__enter__.return_value
        ftp.pwd.return_value = "/httpdocs"
        ftp.nlst.return_value = ["index.html"]
        publish({**self.env, "MODE": "Verbindung testen"})
        ftp.prot_p.assert_called_once()
        ftp.storbinary.assert_not_called()
        ftp.mkd.assert_not_called()

    def test_target(self, client):
        ftp = client.return_value.__enter__.return_value
        ftp.pwd.return_value = "/"
        ftp.nlst.return_value = []
        with self.assertRaises(ValueError):
            publish(self.env)
        ftp.storbinary.assert_not_called()

    def test_upload(self, client):
        ftp = client.return_value.__enter__.return_value
        ftp.pwd.return_value = "/httpdocs"
        ftp.nlst.return_value = ["index.html"]
        publish(self.env)
        paths = [call.args[1].name for call in ftp.storbinary.call_args_list]
        from check import DIST, check
        self.assertEqual(paths, [str(DIST / name) for name in check()])
        self.assertEqual(paths[-1], str(DIST / "index.html"))
        ftp.delete.assert_not_called()
