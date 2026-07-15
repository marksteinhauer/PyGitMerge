# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Proxy configuration detection and management for PyGitMerge.

Detects proxy settings from:
1. Environment variables (http_proxy, https_proxy, HTTP_PROXY, HTTPS_PROXY)
2. System settings (Windows Registry, macOS/Linux gsettings)
3. Browser settings (Firefox, Chrome/Chromium)

Provides proxy-aware URL opener for downloads.
"""

import json
import logging
import os
import re
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ProxyConfig:
    """Proxy configuration."""

    http_proxy: str | None = None
    https_proxy: str | None = None
    no_proxy: str | None = None
    requires_auth: bool = False
    source: str = "none"  # Where the proxy was detected from

    def is_configured(self) -> bool:
        """Check if any proxy is configured."""
        return bool(self.http_proxy or self.https_proxy)

    def get_proxy_for_url(self, url: str) -> str | None:
        """Get the appropriate proxy for a URL."""
        if url.startswith("https://"):
            return self.https_proxy or self.http_proxy
        return self.http_proxy


def detect_proxy_from_environment() -> ProxyConfig | None:
    """Detect proxy from environment variables.

    Checks: http_proxy, https_proxy, HTTP_PROXY, HTTPS_PROXY, no_proxy, NO_PROXY
    """
    http_proxy = os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY")
    https_proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    no_proxy = os.environ.get("no_proxy") or os.environ.get("NO_PROXY")

    if http_proxy or https_proxy:
        logger.info(f"Detected proxy from environment: http={http_proxy}, https={https_proxy}")
        return ProxyConfig(
            http_proxy=http_proxy,
            https_proxy=https_proxy,
            no_proxy=no_proxy,
            source="environment",
        )
    return None


def detect_proxy_from_windows_registry() -> ProxyConfig | None:
    """Detect proxy from Windows Internet Settings registry.

    Supports both manual proxy configuration (ProxyServer) and
    automatic configuration via PAC/WPAD (AutoConfigURL).
    """
    if sys.platform != "win32":
        return None

    try:
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            # First check for AutoConfigURL (PAC file) - common in corporate environments
            try:
                auto_config_url, _ = winreg.QueryValueEx(key, "AutoConfigURL")
                if auto_config_url:
                    # PAC file detected - try to use system proxy handler
                    logger.info(f"Detected PAC file: {auto_config_url}")
                    # For PAC files, we use Python's default proxy handler which
                    # respects system settings on Windows
                    return ProxyConfig(
                        http_proxy="system",  # Special marker for system proxy
                        https_proxy="system",
                        source="windows_pac",
                    )
            except FileNotFoundError:
                pass

            # Check manual proxy settings
            proxy_enable, _ = winreg.QueryValueEx(key, "ProxyEnable")
            if not proxy_enable:
                return None

            proxy_server, _ = winreg.QueryValueEx(key, "ProxyServer")
            if not proxy_server:
                return None

            # Parse proxy server string
            # Can be: "server:port" or "http=server:port;https=server:port"
            http_proxy = None
            https_proxy = None

            if "=" in proxy_server:
                # Multiple protocols specified
                for part in proxy_server.split(";"):
                    if "=" in part:
                        proto, addr = part.split("=", 1)
                        if proto.lower() == "http":
                            http_proxy = f"http://{addr}"
                        elif proto.lower() == "https":
                            https_proxy = f"http://{addr}"  # HTTPS proxy is still http://
            else:
                # Single proxy for all
                if not proxy_server.startswith("http"):
                    proxy_server = f"http://{proxy_server}"
                http_proxy = proxy_server
                https_proxy = proxy_server

            # Get proxy bypass list
            try:
                no_proxy, _ = winreg.QueryValueEx(key, "ProxyOverride")
                # Convert Windows format (semicolon-separated) to standard (comma-separated)
                no_proxy = no_proxy.replace(";", ",") if no_proxy else None
            except FileNotFoundError:
                no_proxy = None

            logger.info(f"Detected proxy from Windows Registry: http={http_proxy}")
            return ProxyConfig(
                http_proxy=http_proxy,
                https_proxy=https_proxy,
                no_proxy=no_proxy,
                source="windows_registry",
            )

    except (ImportError, FileNotFoundError, OSError) as e:
        logger.debug(f"Could not read Windows proxy settings: {e}")
        return None


def detect_proxy_from_gnome() -> ProxyConfig | None:
    """Detect proxy from GNOME/gsettings on Linux."""
    if sys.platform != "linux":
        return None

    try:
        import subprocess

        # Check if gsettings is available and proxy is enabled
        result = subprocess.run(
            ["gsettings", "get", "org.gnome.system.proxy", "mode"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        mode = result.stdout.strip().strip("'")

        if mode != "manual":
            return None

        # Get HTTP proxy
        http_host = (
            subprocess.run(
                ["gsettings", "get", "org.gnome.system.proxy.http", "host"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            .stdout.strip()
            .strip("'")
        )

        http_port = subprocess.run(
            ["gsettings", "get", "org.gnome.system.proxy.http", "port"],
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()

        # Get HTTPS proxy
        https_host = (
            subprocess.run(
                ["gsettings", "get", "org.gnome.system.proxy.https", "host"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            .stdout.strip()
            .strip("'")
        )

        https_port = subprocess.run(
            ["gsettings", "get", "org.gnome.system.proxy.https", "port"],
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()

        http_proxy = f"http://{http_host}:{http_port}" if http_host else None
        https_proxy = f"http://{https_host}:{https_port}" if https_host else None

        if http_proxy or https_proxy:
            logger.info(f"Detected proxy from GNOME settings: http={http_proxy}")
            return ProxyConfig(
                http_proxy=http_proxy,
                https_proxy=https_proxy,
                source="gnome",
            )

    except (subprocess.SubprocessError, FileNotFoundError, OSError) as e:
        logger.debug(f"Could not read GNOME proxy settings: {e}")

    return None


def detect_proxy_from_kde() -> ProxyConfig | None:
    """Detect proxy from KDE settings on Linux."""
    if sys.platform != "linux":
        return None

    try:
        # KDE stores proxy settings in kioslaverc
        config_path = Path.home() / ".config" / "kioslaverc"
        if not config_path.exists():
            return None

        import configparser

        config = configparser.ConfigParser()
        config.read(config_path)

        if "Proxy Settings" not in config:
            return None

        proxy_type = config.get("Proxy Settings", "ProxyType", fallback="0")
        if proxy_type != "1":  # 1 = manual proxy
            return None

        http_proxy = config.get("Proxy Settings", "httpProxy", fallback=None)
        https_proxy = config.get("Proxy Settings", "httpsProxy", fallback=None)

        if http_proxy or https_proxy:
            logger.info(f"Detected proxy from KDE settings: http={http_proxy}")
            return ProxyConfig(
                http_proxy=http_proxy,
                https_proxy=https_proxy,
                source="kde",
            )

    except Exception as e:
        logger.debug(f"Could not read KDE proxy settings: {e}")

    return None


def detect_proxy_from_firefox() -> ProxyConfig | None:
    """Detect proxy from Firefox preferences."""
    try:
        # Find Firefox profile directory
        if sys.platform == "win32":
            profiles_dir = Path(os.environ.get("APPDATA", "")) / "Mozilla" / "Firefox" / "Profiles"
        elif sys.platform == "darwin":
            profiles_dir = Path.home() / "Library" / "Application Support" / "Firefox" / "Profiles"
        else:
            profiles_dir = Path.home() / ".mozilla" / "firefox"

        if not profiles_dir.exists():
            return None

        # Find the default profile (usually ends with .default or .default-release)
        profile_dir = None
        for p in profiles_dir.iterdir():
            if p.is_dir() and ("default" in p.name.lower()):
                profile_dir = p
                break

        if not profile_dir:
            return None

        # Read prefs.js
        prefs_file = profile_dir / "prefs.js"
        if not prefs_file.exists():
            return None

        content = prefs_file.read_text(encoding="utf-8", errors="ignore")

        # Parse Firefox prefs
        # network.proxy.type: 0=no proxy, 1=manual, 2=PAC, 4=WPAD, 5=system
        proxy_type_match = re.search(r'user_pref\("network\.proxy\.type",\s*(\d+)\)', content)
        if not proxy_type_match or proxy_type_match.group(1) != "1":
            return None  # Not manual proxy

        # Get HTTP proxy
        http_host_match = re.search(r'user_pref\("network\.proxy\.http",\s*"([^"]+)"\)', content)
        http_port_match = re.search(r'user_pref\("network\.proxy\.http_port",\s*(\d+)\)', content)

        # Get SSL/HTTPS proxy
        ssl_host_match = re.search(r'user_pref\("network\.proxy\.ssl",\s*"([^"]+)"\)', content)
        ssl_port_match = re.search(r'user_pref\("network\.proxy\.ssl_port",\s*(\d+)\)', content)

        http_proxy = None
        https_proxy = None

        if http_host_match and http_port_match:
            http_proxy = f"http://{http_host_match.group(1)}:{http_port_match.group(1)}"

        if ssl_host_match and ssl_port_match:
            https_proxy = f"http://{ssl_host_match.group(1)}:{ssl_port_match.group(1)}"

        if http_proxy or https_proxy:
            logger.info(f"Detected proxy from Firefox: http={http_proxy}")
            return ProxyConfig(
                http_proxy=http_proxy,
                https_proxy=https_proxy,
                source="firefox",
            )

    except Exception as e:
        logger.debug(f"Could not read Firefox proxy settings: {e}")

    return None


def detect_proxy_from_chrome() -> ProxyConfig | None:
    """Detect proxy from Chrome/Chromium preferences.

    Note: Chrome typically uses system proxy settings, but can have
    command-line overrides or extension-based proxy configs.
    """
    try:
        # Find Chrome preferences
        if sys.platform == "win32":
            chrome_dirs = [
                Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data",
                Path(os.environ.get("LOCALAPPDATA", "")) / "Chromium" / "User Data",
            ]
        elif sys.platform == "darwin":
            chrome_dirs = [
                Path.home() / "Library" / "Application Support" / "Google" / "Chrome",
                Path.home() / "Library" / "Application Support" / "Chromium",
            ]
        else:
            chrome_dirs = [
                Path.home() / ".config" / "google-chrome",
                Path.home() / ".config" / "chromium",
            ]

        for chrome_dir in chrome_dirs:
            prefs_file = chrome_dir / "Default" / "Preferences"
            if prefs_file.exists():
                content = prefs_file.read_text(encoding="utf-8", errors="ignore")
                try:
                    prefs = json.loads(content)
                    # Chrome stores proxy in different ways, check for extension proxies
                    # This is a simplified check - Chrome usually uses system settings
                    proxy = prefs.get("proxy", {})
                    if proxy and proxy.get("mode") == "fixed_servers":
                        server = proxy.get("server")
                        if server:
                            if not server.startswith("http"):
                                server = f"http://{server}"
                            logger.info(f"Detected proxy from Chrome: {server}")
                            return ProxyConfig(
                                http_proxy=server,
                                https_proxy=server,
                                source="chrome",
                            )
                except json.JSONDecodeError:
                    pass

    except Exception as e:
        logger.debug(f"Could not read Chrome proxy settings: {e}")

    return None


def detect_proxy() -> ProxyConfig:
    """Detect proxy settings from all available sources.

    Checks in order of priority:
    1. Environment variables
    2. System settings (Windows Registry, GNOME, KDE)
    3. Browser settings (Firefox, Chrome)

    Returns:
        ProxyConfig with detected settings, or empty config if no proxy found
    """
    # Try each source in order
    detectors = [
        detect_proxy_from_environment,
        detect_proxy_from_windows_registry,
        detect_proxy_from_gnome,
        detect_proxy_from_kde,
        detect_proxy_from_firefox,
        detect_proxy_from_chrome,
    ]

    for detector in detectors:
        try:
            config = detector()
            if config and config.is_configured():
                return config
        except Exception as e:
            logger.debug(f"Error in proxy detector {detector.__name__}: {e}")

    logger.debug("No proxy configuration detected")
    return ProxyConfig()


def create_proxy_opener(
    proxy_config: ProxyConfig,
    username: str | None = None,
    password: str | None = None,
) -> urllib.request.OpenerDirector:
    """Create a urllib opener with proxy configuration.

    Args:
        proxy_config: Proxy configuration
        username: Optional proxy username for authentication
        password: Optional proxy password for authentication

    Returns:
        Configured OpenerDirector
    """
    handlers: list = []

    if proxy_config.is_configured():
        # Check for "system" proxy marker (PAC/WPAD)
        if proxy_config.http_proxy == "system" or proxy_config.https_proxy == "system":
            # Use system proxy settings - don't add any ProxyHandler
            # This lets Python/urllib use the OS proxy configuration
            logger.info("Using system proxy configuration (PAC/WPAD)")
            # Return default opener which respects system proxy on Windows
            return urllib.request.build_opener()

        proxies = {}
        if proxy_config.http_proxy:
            proxies["http"] = proxy_config.http_proxy
        if proxy_config.https_proxy:
            proxies["https"] = proxy_config.https_proxy

        # Add credentials to proxy URL if provided
        if username and password:
            for proto, proxy_url in proxies.items():
                # Insert credentials into proxy URL
                # http://proxy:port -> http://user:pass@proxy:port
                if "@" not in proxy_url:
                    proto_prefix = "http://"
                    if proxy_url.startswith(proto_prefix):
                        proxies[proto] = (
                            f"{proto_prefix}{username}:{password}@{proxy_url[len(proto_prefix) :]}"
                        )

        proxy_handler = urllib.request.ProxyHandler(proxies)
        handlers.append(proxy_handler)

        # Add basic auth handler for proxy
        if username and password:
            password_mgr = urllib.request.HTTPPasswordMgrWithDefaultRealm()
            # Add credentials for both HTTP and HTTPS proxies
            for proxy_url in set(proxies.values()):
                password_mgr.add_password(None, proxy_url, username, password)
            auth_handler = urllib.request.ProxyBasicAuthHandler(password_mgr)
            handlers.append(auth_handler)

        logger.info(f"Created proxy opener with proxies: {list(proxies.keys())}")
    else:
        # No proxy - use direct connection
        handlers.append(urllib.request.ProxyHandler({}))

    return urllib.request.build_opener(*handlers)


def test_internet_connectivity(timeout: int = 5) -> tuple[bool, str]:
    """Test if internet is available by pinging a reliable host.

    Tries multiple reliable hosts to ensure we don't get false negatives.

    Args:
        timeout: Connection timeout in seconds

    Returns:
        Tuple of (success, message)
    """
    # Test multiple reliable hosts for better reliability
    test_hosts = [
        "https://www.telekom.de",
        "https://www.google.com",
        "https://www.cloudflare.com",
    ]

    for host in test_hosts:
        try:
            request = urllib.request.Request(host, method="HEAD")
            request.add_header("User-Agent", "PyGitMerge/1.0")

            # Use default opener (respects system proxy on Windows)
            with urllib.request.urlopen(request, timeout=timeout) as response:
                if response.status in (200, 301, 302, 303):
                    logger.info(f"Internet connectivity confirmed via {host}")
                    return True, f"Internetverbindung verfügbar (via {host})"

        except Exception:
            # Try next host
            continue

    # All hosts failed
    logger.warning("No internet connectivity detected - all test hosts failed")
    return False, "Keine Internetverbindung verfügbar"


def test_connection_with_proxy(
    url: str,
    proxy_config: ProxyConfig,
    username: str | None = None,
    password: str | None = None,
    timeout: int = 10,
) -> tuple[bool, str]:
    """Test if a URL is reachable with the given proxy configuration.

    Args:
        url: URL to test
        proxy_config: Proxy configuration to use
        username: Optional proxy username
        password: Optional proxy password
        timeout: Connection timeout in seconds

    Returns:
        Tuple of (success, message)
    """
    try:
        opener = create_proxy_opener(proxy_config, username, password)
        request = urllib.request.Request(url, method="HEAD")
        request.add_header("User-Agent", "PyGitMerge/1.0")

        with opener.open(request, timeout=timeout) as response:
            if response.status == 200:
                return True, "Verbindung erfolgreich"
            elif response.status == 407:
                return False, "Proxy-Authentifizierung erforderlich"
            else:
                return True, f"Verbindung OK (Status: {response.status})"

    except urllib.error.HTTPError as e:
        if e.code == 407:
            return False, "Proxy-Authentifizierung erforderlich"
        return False, f"HTTP-Fehler: {e.code} {e.reason}"
    except urllib.error.URLError as e:
        reason = str(e.reason)
        if "407" in reason or "Proxy Authentication Required" in reason:
            return False, "Proxy-Authentifizierung erforderlich"
        return False, f"Verbindungsfehler: {reason}"
    except Exception as e:
        return False, f"Fehler: {e}"
