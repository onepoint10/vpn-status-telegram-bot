#!/usr/bin/env python3
"""
VPN Status Monitoring Script

This script monitors the server's VPN connection status by analyzing the external
public IP address and checking general internet connectivity. It sends Telegram
notifications only when the connection status changes, preventing notification spam.

Intended to be executed periodically via Cron job.

Cross-Platform Compatible:
- Works on Linux, macOS, and Windows
- Uses user home directory for file storage
- All paths are system-independent using pathlib
"""

import os
import sys
import platform
import subprocess
import threading
import time
from pathlib import Path
from typing import Optional

import requests


# ============================================================================
# CONFIGURATION CONSTANTS
# ============================================================================

# The server's known static external IP address when VPN is OFF
NO_VPN_STATIC_IP: str = "YOUR.STATIC.IP"

# A reliable, public domain to check for basic internet connectivity
PING_CHECK_TARGET: str = "google.com"

# URL of a service that returns the current external IP (assumes 'ip' key in JSON)
IP_CHECK_SERVICE_URL: str = "https://api.ipify.org?format=json"

# Telegram Bot API token
TELEGRAM_TOKEN: str = "InsetYourTelegramAPITokenHere"

# ============================================================================
# DYNAMIC PATH CONFIGURATION (Cross-Platform)
# ============================================================================

# Use user's home directory for better compatibility across all systems
CONFIG_DIR = Path.home() / ".vpn_monitor"

# Create config directory if it doesn't exist
try:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
except (IOError, OSError) as e:
    print(f"Warning: Could not create config directory {CONFIG_DIR}: {e}", file=sys.stderr)
    CONFIG_DIR = Path.home()

# File paths for status and configuration
STATUS_FILE_PATH: str = str(CONFIG_DIR / "vpn_status.txt")
CONFIG_FILE_PATH: str = str(CONFIG_DIR / "telegram_config.txt")

# Request timeout in seconds
REQUEST_TIMEOUT: int = 10

# Ping timeout in seconds (used in the ping command)
PING_TIMEOUT: int = 3

# Telegram Chat ID will be loaded from config file at runtime
TELEGRAM_CHAT_ID: Optional[str] = None

# Loop control flags
RUNNING: bool = True
CHECK_INTERVAL: int = 10  # Seconds between each VPN check


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def send_telegram_message(message: str) -> None:
    """
    Posts a message to the Telegram Bot API.

    Args:
        message: The message content to send.

    Returns:
        None
    """
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
    }

    try:
        response = requests.post(url, json=payload, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error sending Telegram message: {e}", file=sys.stderr)


def get_current_status(file_path: Path) -> str:
    """
    Reads the current status from the status file.

    If the file does not exist, is empty, or there's a read error,
    returns 'UNKNOWN'.

    Args:
        file_path: Path object pointing to the status file.

    Returns:
        The current status as a string, or 'UNKNOWN' if file is missing/empty/error.
    """
    try:
        content = file_path.read_text(encoding="utf-8").strip()
        if content:
            return content
        return "UNKNOWN"
    except (FileNotFoundError, IOError, OSError):
        return "UNKNOWN"


def write_new_status(file_path: Path, status: str) -> None:
    """
    Writes the new status to the status file, overwriting any previous content.

    Args:
        file_path: Path object pointing to the status file.
        status: The new status string to write.

    Returns:
        None
    """
    try:
        file_path.write_text(status, encoding="utf-8")
    except (IOError, OSError) as e:
        print(f"Error writing status to file: {e}", file=sys.stderr)


def get_external_ip() -> Optional[str]:
    """
    Fetches the current external IP address from the IP check service.

    Args:
        None

    Returns:
        The external IP address as a string, or None if the request fails.
    """
    try:
        response = requests.get(IP_CHECK_SERVICE_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        return data.get("ip")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching external IP: {e}", file=sys.stderr)
        return None


def get_saved_chat_id() -> Optional[str]:
    """
    Retrieves the saved Telegram Chat ID from the config file.

    Returns:
        The Chat ID as a string, or None if not found.
    """
    try:
        config_file = Path(CONFIG_FILE_PATH)
        content = config_file.read_text(encoding="utf-8").strip()
        if content:
            return content
        return None
    except (FileNotFoundError, IOError, OSError):
        return None


def save_chat_id(chat_id: str) -> bool:
    """
    Saves the Telegram Chat ID to the config file.

    Args:
        chat_id: The Chat ID to save.

    Returns:
        True if successfully saved, False otherwise.
    """
    try:
        config_file = Path(CONFIG_FILE_PATH)
        config_file.write_text(chat_id, encoding="utf-8")
        print(f"Chat ID saved to {CONFIG_FILE_PATH}: {chat_id}")
        return True
    except (IOError, OSError) as e:
        print(f"Error saving Chat ID to config file: {e}", file=sys.stderr)
        return False


def fetch_chat_id_from_telegram() -> Optional[str]:
    """
    Fetches the Chat ID from the first incoming message from the bot.

    This function retrieves recent messages and extracts the Chat ID from
    the first message. Useful for automatic setup without manual configuration.

    Returns:
        The Chat ID as a string, or None if no messages are found.
    """
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        if data.get("ok") and data.get("result"):
            # Get the first message
            first_message = data["result"][0]
            chat_id = first_message.get("message", {}).get("chat", {}).get("id")

            if chat_id:
                return str(chat_id)
        
        print("No incoming messages found. Please send a message to your bot first.", file=sys.stderr)
        return None

    except requests.exceptions.RequestException as e:
        print(f"Error fetching updates from Telegram: {e}", file=sys.stderr)
        return None


def initialize_chat_id() -> bool:
    """
    Initializes the Telegram Chat ID by either loading it from config
    or fetching it from the first incoming message.

    Returns:
        True if Chat ID is successfully initialized, False otherwise.
    """
    global TELEGRAM_CHAT_ID

    # Try to load from saved config
    saved_chat_id = get_saved_chat_id()
    if saved_chat_id:
        TELEGRAM_CHAT_ID = saved_chat_id
        print(f"Chat ID loaded from config: {TELEGRAM_CHAT_ID}")
        return True

    # If not saved, try to fetch from Telegram
    print("Chat ID not found in config. Attempting to fetch from incoming messages...")
    fetched_chat_id = fetch_chat_id_from_telegram()

    if fetched_chat_id:
        if save_chat_id(fetched_chat_id):
            TELEGRAM_CHAT_ID = fetched_chat_id
            print(f"Chat ID automatically configured: {TELEGRAM_CHAT_ID}")
            return True

    print("Failed to initialize Chat ID. Please send a message to your bot and try again.", file=sys.stderr)
    return False


def is_reachable(host: str, timeout: int = REQUEST_TIMEOUT) -> bool:
    """
    Cross-platform reachability check using the system ping command.

    Uses subprocess.run with a Python-level timeout to avoid shell redirection
    differences between platforms. Returns True if ping succeeds (exit code 0),
    False otherwise.
    """
    if platform.system() == "Windows":
        cmd = ["ping", "-n", "1", host]
    else:
        cmd = ["ping", "-c", "1", host]

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    except Exception as e:
        print(f"Error running ping command: {e}", file=sys.stderr)
        return False


def get_current_network_status() -> str:
    """
    Gets the current network and VPN status as a formatted string.

    Returns:
        A formatted status message for Telegram.
    """
    status_file = Path(STATUS_FILE_PATH)
    current_status = get_current_status(status_file)
    
    # Get current external IP
    current_external_ip = get_external_ip()
    
    if current_external_ip is None:
        current_external_ip = "Unable to fetch"
    
    # Build status message
    status_messages = {
        "UP": f"✅ <b>VPN Status: CONNECTED</b>\n\nExternal IP: <code>{current_external_ip}</code>\n\n<i>Your connection is routed through VPN.</i>",
        "DOWN": f"🚨 <b>VPN Status: DISCONNECTED</b>\n\nExternal IP: <code>{current_external_ip}</code>\n\n<i>Warning: You are using your direct ISP connection!</i>",
        "NO_INTERNET": "🛑 <b>Network Status: NO INTERNET</b>\n\n<i>The server has lost internet connectivity.</i>",
        "NETWORK_ERROR": "⚠️ <b>Network Status: ERROR</b>\n\n<i>Unable to determine network status. Please check server connectivity.</i>",
        "UNKNOWN": "❓ <b>Network Status: UNKNOWN</b>\n\n<i>Status has not been recorded yet. Run the VPN check script first.</i>"
    }
    
    return status_messages.get(current_status, f"<b>Status:</b> {current_status}")


def handle_status_command() -> None:
    """
    Handles the /status command from Telegram.
    
    Retrieves the current network status and sends it to the user via Telegram.
    This function is typically called when the user sends /status to the bot.
    """
    if not TELEGRAM_CHAT_ID:
        print("Chat ID not available. Cannot send status.", file=sys.stderr)
        return
    
    status_message = get_current_network_status()
    send_telegram_message(status_message)
    print(f"Status message sent to Telegram")


def process_telegram_updates() -> None:
    """
    Processes incoming Telegram updates and handles commands.
    
    This function polls for updates and handles the /status command.
    Useful for creating an interactive bot interface.
    """
    if not initialize_chat_id():
        print("Cannot proceed without Telegram Chat ID.", file=sys.stderr)
        return
    
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        if not data.get("ok") or not data.get("result"):
            print("No new updates found.")
            return
        
        # Process each update
        for update in data["result"]:
            message = update.get("message", {})
            text = message.get("text", "").strip()
            
            # Handle /status command
            if text.lower() == "/status":
                print(f"Received /status command from Chat ID: {TELEGRAM_CHAT_ID}")
                handle_status_command()
            elif text.lower().startswith("/"):
                # Handle unknown commands
                response_msg = f"Unknown command: {text}\n\nAvailable commands:\n/status - Get current VPN status"
                send_telegram_message(response_msg)
    
    except requests.exceptions.RequestException as e:
        print(f"Error processing Telegram updates: {e}", file=sys.stderr)


# ============================================================================
# MAIN LOGIC
# ============================================================================

def check_vpn() -> None:
    """
    Main function to check VPN status and send notifications on status change.

    Sequential logic:
    1. Initialize Chat ID (from config or first message)
    2. Read current status from status file
    3. Check internet reachability via ping
    4. If no internet, notify and exit
    5. Fetch external IP address
    6. If network error, notify and exit
    7. Compare IP with NO_VPN_STATIC_IP to determine VPN status
    8. Send notification only if status changed
    9. Write new status to file

    Returns:
        None
    """
    # Initialize Chat ID before proceeding
    if not initialize_chat_id():
        print("Cannot proceed without Telegram Chat ID. Please send a message to your bot first.", file=sys.stderr)
        sys.exit(1)

    status_file = Path(STATUS_FILE_PATH)

    # Step 1: Read current status
    current_status = get_current_status(status_file)
    print(f"Current status from file: {current_status}")

    # Step 2: Check internet reachability using cross-platform is_reachable
    reachable = is_reachable(PING_CHECK_TARGET, timeout=PING_TIMEOUT)

    if not reachable:
        # Ping failed - no internet access
        new_status = "NO_INTERNET"
        if current_status != "NO_INTERNET":
            message = (
                f"🛑 CRITICAL ERROR: Server has lost internet access "
                f"(cannot reach {PING_CHECK_TARGET})."
            )
            print(f"Status changed: {current_status} -> {new_status}")
            print(f"Sending Telegram message: {message}")
            send_telegram_message(message)

        write_new_status(status_file, new_status)
        print(f"Status written to file: {new_status}")
        return

    # Step 3: Determine external IP address
    current_external_ip = get_external_ip()

    if current_external_ip is None:
        # Failed to retrieve external IP
        new_status = "NETWORK_ERROR"
        if current_status != "NETWORK_ERROR":
            message = (
                "⚠️ NETWORK ERROR: Failed to retrieve external IP. "
                "Check network configuration or IP service availability."
            )
            print(f"Status changed: {current_status} -> {new_status}")
            print(f"Sending Telegram message: {message}")
            send_telegram_message(message)

        write_new_status(status_file, new_status)
        print(f"Status written to file: {new_status}")
        return

    print(f"Current external IP: {current_external_ip}")

    # Step 4: Compare IP and determine VPN status
    if current_external_ip == NO_VPN_STATIC_IP:
        # VPN is DOWN (we're using the no-VPN IP)
        new_status = "DOWN"
        if current_status != "DOWN":
            message = (
                f"🚨 WARNING: VPN connection has dropped! "
                f"Current IP address: {current_external_ip}"
            )
            print(f"Status changed: {current_status} -> {new_status}")
            print(f"Sending Telegram message: {message}")
            send_telegram_message(message)
    else:
        # VPN is UP (we're using a different IP)
        new_status = "UP"
        if current_status != "UP":
            message = (
                f"✅ VPN connection successfully restored. "
                f"Current IP address: {current_external_ip}"
            )
            print(f"Status changed: {current_status} -> {new_status}")
            print(f"Sending Telegram message: {message}")
            send_telegram_message(message)

    # Step 5: Write new state
    write_new_status(status_file, new_status)
    print(f"Status written to file: {new_status}")


def background_vpn_check_loop() -> None:
    """
    Background thread function that runs check_vpn() every CHECK_INTERVAL seconds.
    
    This function continuously checks the VPN status at regular intervals while
    the main thread handles Telegram commands.
    """
    global RUNNING
    
    print(f"[Background] VPN check loop started. Running every {CHECK_INTERVAL} seconds...")
    print("[Background] Press Ctrl+C to stop.\n")
    
    while RUNNING:
        try:
            print(f"[{time.strftime('%H:%M:%S')}] Running VPN check...")
            check_vpn()
            print(f"[{time.strftime('%H:%M:%S')}] VPN check completed. Next check in {CHECK_INTERVAL}s.\n")
        except Exception as e:
            print(f"[Error] Unexpected error in background loop: {e}", file=sys.stderr)
        
        # Sleep in small intervals to allow quick shutdown
        for _ in range(CHECK_INTERVAL):
            if not RUNNING:
                break
            time.sleep(1)


def background_telegram_listener() -> None:
    """
    Background thread function that listens for incoming Telegram messages.
    
    This allows the /status command to be processed while the VPN check loop
    runs in the background.
    """
    global RUNNING
    
    if not initialize_chat_id():
        print("[Telegram] Cannot proceed without Chat ID.", file=sys.stderr)
        return
    
    print("[Telegram] Listener started. Waiting for /status commands...\n")
    
    last_update_id = None
    
    while RUNNING:
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
            params = {"timeout": 5}  # Long polling with 5-second timeout
            
            if last_update_id:
                params["offset"] = last_update_id + 1
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("ok") and data.get("result"):
                for update in data["result"]:
                    last_update_id = update.get("update_id")
                    message = update.get("message", {})
                    text = message.get("text", "").strip()
                    
                    if text == "/status":
                        print(f"[Telegram] Received /status command")
                        handle_status_command()
                    elif text.startswith("/"):
                        print(f"[Telegram] Received unknown command: {text}")
                        send_telegram_message(
                            f"❓ Unknown command: <code>{text}</code>\n\n"
                            f"Available commands:\n"
                            f"• /status - Get current VPN status"
                        )
        
        except requests.exceptions.RequestException as e:
            print(f"[Telegram] Error fetching updates: {e}", file=sys.stderr)
        except Exception as e:
            print(f"[Telegram] Unexpected error: {e}", file=sys.stderr)
        
        # Small delay to prevent tight loop
        time.sleep(0.5)


def signal_handler(sig, frame) -> None:
    """
    Handle Ctrl+C signal for graceful shutdown.
    """
    global RUNNING
    print("\n[Main] Shutting down gracefully...")
    RUNNING = False


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import signal
    
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    # Check for command-line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "loop":
            # Run VPN check loop with Telegram listener
            if not initialize_chat_id():
                print("Cannot proceed without Telegram Chat ID. Please send a message to your bot first.", file=sys.stderr)
                sys.exit(1)
            
            # Create background threads
            check_thread = threading.Thread(target=background_vpn_check_loop, daemon=False)
            listener_thread = threading.Thread(target=background_telegram_listener, daemon=False)
            
            # Start threads
            check_thread.start()
            listener_thread.start()
            
            # Wait for threads to finish (they won't unless RUNNING is set to False)
            try:
                check_thread.join()
                listener_thread.join()
            except KeyboardInterrupt:
                pass
            
            print("[Main] All threads stopped. Exiting.")
        
        elif command == "status":
            # Handle /status command - get current status and send to Telegram
            if not initialize_chat_id():
                print("Cannot proceed without Telegram Chat ID. Please send a message to your bot first.", file=sys.stderr)
                sys.exit(1)
            handle_status_command()
        elif command == "listen":
            # Listen for incoming Telegram messages and handle commands
            process_telegram_updates()
        elif command == "check":
            # Explicitly run the VPN check
            check_vpn()
        else:
            print(f"Unknown command: {command}")
            print("\nAvailable commands:")
            print("  python3 /tmp/vpn_check.py loop       - Run continuous loop (VPN check every 10s + /status listener)")
            print("  python3 /tmp/vpn_check.py check      - Run VPN check once (default)")
            print("  python3 /tmp/vpn_check.py status     - Get current status and send to Telegram")
            print("  python3 /tmp/vpn_check.py listen     - Listen for Telegram commands")
            sys.exit(1)
    else:
        # Default: run the VPN check once
        check_vpn()
