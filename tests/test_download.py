"""Offline tests for cookie-jar auto-download (issue #1).

No network and no real binaries: urllib is mocked and downloads go to a
temporary directory.
"""

import io
import json
from unittest import mock

import pytest

from yt_dlp_plugins.postprocessor import cookie_master as cm


@pytest.mark.parametrize(
    "plat, machine, expected",
    [
        ("linux", "x86_64", "cookie-jar-linux-x86_64"),
        ("linux", "AMD64", "cookie-jar-linux-x86_64"),
        ("darwin", "x86_64", "cookie-jar-macos-x86_64"),
        ("darwin", "arm64", "cookie-jar-macos-aarch64"),
        ("darwin", "aarch64", "cookie-jar-macos-aarch64"),
        ("win32", "AMD64", "cookie-jar-windows-x86_64.exe"),
        ("win32", "x86_64", "cookie-jar-windows-x86_64.exe"),
    ],
)
def test_asset_name_mapping(plat, machine, expected):
    assert cm._asset_name(plat, machine) == expected


@pytest.mark.parametrize(
    "plat, machine",
    [("linux", "aarch64"), ("win32", "ARM64"), ("freebsd14", "amd64"),
     ("linux", "")],
)
def test_asset_name_unsupported_points_to_releases(plat, machine):
    with pytest.raises(RuntimeError) as exc:
        cm._asset_name(plat, machine)
    assert cm.RELEASES_PAGE in str(exc.value)


def test_asset_name_defaults_to_running_platform(monkeypatch):
    monkeypatch.setattr(cm.sys, "platform", "darwin")
    monkeypatch.setattr(cm.platform, "machine", lambda: "arm64")
    assert cm._asset_name() == "cookie-jar-macos-aarch64"


def _release(*names):
    return {
        "tag_name": "v9.9.9",
        "assets": [
            {"name": n,
             "browser_download_url": f"https://example.com/download/{n}"}
            for n in names
        ],
    }


class _FakeUrlopen:
    """Serves the release JSON for the API URL and dummy bytes otherwise."""

    def __init__(self, release):
        self.release = release
        self.urls = []

    def __call__(self, req):
        url = getattr(req, "full_url", req)
        self.urls.append(url)
        if url == cm.LATEST_RELEASE_API:
            return io.BytesIO(json.dumps(self.release).encode())
        return io.BytesIO(b"#!dummy cookie-jar\n")


@pytest.fixture
def scratch_bin(tmp_path, monkeypatch):
    monkeypatch.setattr(cm, "BINARY_DIR", tmp_path / "bin")
    monkeypatch.setattr(cm.sys, "platform", "linux")
    monkeypatch.setattr(cm.platform, "machine", lambda: "x86_64")
    return tmp_path / "bin"


def test_download_picks_matching_asset_from_github(scratch_bin, monkeypatch):
    fake = _FakeUrlopen(_release(
        "cookie-grabber-chrome.zip",
        "cookie-jar-linux-x86_64",
        "cookie-jar-macos-aarch64",
    ))
    monkeypatch.setattr(cm.urllib.request, "urlopen", fake)

    path = cm._download_binary(mock.Mock())

    assert fake.urls == [
        cm.LATEST_RELEASE_API,
        "https://example.com/download/cookie-jar-linux-x86_64",
    ]
    assert "github.com" in cm.LATEST_RELEASE_API
    assert path == str(scratch_bin / "cookie-jar")
    with open(path, "rb") as f:
        assert f.read() == b"#!dummy cookie-jar\n"


def test_download_missing_asset_lists_available(scratch_bin, monkeypatch):
    fake = _FakeUrlopen(_release("cookie-jar-windows-x86_64.exe"))
    monkeypatch.setattr(cm.urllib.request, "urlopen", fake)

    with pytest.raises(RuntimeError) as exc:
        cm._download_binary(mock.Mock())

    msg = str(exc.value)
    assert "cookie-jar-linux-x86_64" in msg
    assert "cookie-jar-windows-x86_64.exe" in msg
    assert cm.RELEASES_PAGE in msg
    assert fake.urls == [cm.LATEST_RELEASE_API]
    assert not scratch_bin.exists()


def test_binary_on_path_beats_downloaded_copy(scratch_bin, monkeypatch):
    scratch_bin.mkdir()
    (scratch_bin / "cookie-jar").write_bytes(b"local")
    monkeypatch.setattr(cm.shutil, "which", lambda name: "/usr/bin/cookie-jar")
    assert cm._find_binary() == "/usr/bin/cookie-jar"

    monkeypatch.setattr(cm.shutil, "which", lambda name: None)
    assert cm._find_binary() == str(scratch_bin / "cookie-jar")
