import subprocess
import sys
from pathlib import Path
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import threading
import schedule
import time
import os
import json



# Ensure spotdl is installed.
def ensure_spotdl_installed():
    try:
        subprocess.run(["spotdl", "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("✅ spotdl is already installed.")
    except FileNotFoundError:
        print("⬇️ Installing spotdl...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "spotdl"])

def ensure_ffmpeg_installed():
    """Checks whether FFmpeg is installed and installs it if needed."""
    try:
        # Check whether FFmpeg is installed
        subprocess.run(["ffmpeg", "-version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("✅ FFmpeg is already installed.")
    except FileNotFoundError:
        print("⬇️ Installing FFmpeg with `spotdl --download-ffmpeg`...")
        try:
            # Install FFmpeg using spotdl.
            subprocess.run(["spotdl", "--download-ffmpeg"], check=True)
            print("✅ FFmpeg was installed successfully with `spotdl`.")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error: Could not install FFmpeg with `spotdl`: {e}")
            sys.exit(1)

def get_config_path():
    """Returns the path to the configuration file."""
    if getattr(sys, 'frozen', False):  # Wenn als EXE ausgeführt
        base_path = sys._MEIPASS
    else:  # Wenn als Python-Skript ausgeführt
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, "config.json")

def get_playlists_state_path():
    """Returns the path to the playlist state file."""
    if getattr(sys, 'frozen', False):  # Wenn als EXE ausgeführt
        base_path = sys._MEIPASS
    else:  # Wenn als Python-Skript ausgeführt
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, "playlists_state.json")

def load_playlists_state():
    """Loads the saved playlist state. Creates the file if it does not exist."""
    state_path = get_playlists_state_path()
    try:
        with open(state_path, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        print("⚠️ Warning: 'playlists_state.json' was not found. Creating a new file.")
        with open(state_path, "w") as file:
            json.dump({}, file, indent=4)
        return {}

def save_playlists_state(state):
    """Saves the current playlist state."""
    state_path = get_playlists_state_path()
    with open(state_path, "w") as file:
        json.dump(state, file, indent=4)

# Save credentials to a file.
def save_credentials(client_id, client_secret):
    """Saves credentials to a JSON file."""
    config_path = get_config_path()
    with open(config_path, "w") as file:
        json.dump({"client_id": client_id, "client_secret": client_secret}, file)

# Load credentials from the file.
def load_credentials():
    """Loads credentials from the JSON file."""
    config_path = get_config_path()
    try:
        with open(config_path, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return None

# GUI for entering credentials.
def get_credentials_gui():
    credentials = {}

    def on_submit():
        client_id = client_id_entry.get().strip()
        client_secret = client_secret_entry.get().strip()

        if not client_id or not client_secret:
            messagebox.showerror("Error", "Client ID and Client Secret cannot be empty!")
            return

        credentials["client_id"] = client_id
        credentials["client_secret"] = client_secret
        save_credentials(client_id, client_secret)
        window.destroy()

    window = tk.Tk()
    window.title("Spotify API Credentials")
    window.geometry("400x250")
    window.configure(bg="#122112")

    tk.Label(window, text="Enter your Spotify API credentials:", font=("Arial", 12), bg="#122112", fg="white").pack(pady=10)

    tk.Label(window, text="Client ID:", bg="#122112", fg="white").pack(anchor="w", padx=10)
    client_id_entry = tk.Entry(window, width=40, bg="#254626", fg="white", insertbackground="white")
    client_id_entry.pack(padx=10, pady=5)

    tk.Label(window, text="Client Secret:", bg="#122112", fg="white").pack(anchor="w", padx=10)
    client_secret_entry = tk.Entry(window, width=40, show="*", bg="#254626", fg="white", insertbackground="white")
    client_secret_entry.pack(padx=10, pady=5)

    submit_button = tk.Button(window, text="Confirm", command=on_submit, bg="#18b41d", fg="white", font=("Arial", 10, "bold"))
    submit_button.pack(pady=20)

    window.mainloop()
    return credentials

def get_all_playlists(sp):
    playlists = []
    results = sp.current_user_playlists()
    while results:
        playlists.extend(results["items"])
        results = sp.next(results) if results["next"] else None


    if not playlists:
        messagebox.showinfo("No Playlists", "No playlists were found.")
        return []
    


    return playlists

def choose_playlists_gui(playlists):
    selected_indexes = []

    def on_confirm():
        for idx, var in enumerate(variables):
            if var.get():
                selected_indexes.append(idx)
        window.destroy()

    window = tk.Tk()
    window.title("🎵 Select Your Playlists")

    canvas = tk.Canvas(window)
    frame = ttk.Frame(canvas)
    scrollbar = ttk.Scrollbar(window, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    canvas.create_window((0, 0), window=frame, anchor="nw")

    variables = []
    for playlist in playlists:
        var = tk.BooleanVar()
        cb = ttk.Checkbutton(frame, text=playlist.get('name', 'Unknown Playlist'), variable=var)
        cb.pack(anchor="w", padx=10, pady=2)
        variables.append(var)

    confirm_btn = ttk.Button(window, text="Download", command=on_confirm)
    confirm_btn.pack(pady=10)

    def on_frame_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    frame.bind("<Configure>", on_frame_configure)
    window.mainloop()

    return [playlists[i] for i in selected_indexes]

def download_playlist(playlist, output_folder):
    name = playlist.get('name', 'Unknown').strip().replace("/", "_")
    url = playlist.get('external_urls', {}).get('spotify', '')

    if not url:
        print(f"⚠️ Playlist '{name}' has no valid URL. Skipping.")
        return

    folder = output_folder / name
    folder.mkdir(exist_ok=True)

    print(f"\n▶ Downloading playlist: {name}")
    try:
        subprocess.run(["spotdl", url, "--output", str(folder)], check=True)
        print(f"✅ Playlist '{name}' downloaded successfully.")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error beim Download der Playlist '{name}': {e}")

def update_playlists(client_id, client_secret):
    """Updates playlists by adding new songs and removing old ones."""
    try:
        sp = Spotify(auth_manager=SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri="http://127.0.0.1:8888/callback",
            scope="playlist-read-private playlist-read-collaborative",
            cache_path=".cache-" + client_id[:8]
        ))
    except Exception as e:
        messagebox.showerror("Error", f"Authentication failed: {e}")
        return

    all_playlists = get_all_playlists(sp)
    if not all_playlists:
        messagebox.showinfo("No Playlists", "No playlists were found.")
        return

    # Load the saved playlist state.
    playlists_state = load_playlists_state()

    desktop_path = Path.home() / "Desktop" / "Playlists"
    desktop_path.mkdir(parents=True, exist_ok=True)

    for playlist in all_playlists:
        playlist_name = playlist.get('name', 'Unknown').strip().replace("/", "_")
        playlist_id = playlist.get('id')
        playlist_folder = desktop_path / playlist_name
        playlist_folder.mkdir(exist_ok=True)

        # Get the current playlist tracks.
        results = sp.playlist_tracks(playlist_id)
        current_tracks = {track['track']['id']: track['track']['name'] for track in results['items']}

        # Compare with the saved state.
        previous_tracks = playlists_state.get(playlist_id, {})
        new_tracks = {track_id: name for track_id, name in current_tracks.items() if track_id not in previous_tracks}
        removed_tracks = {track_id: name for track_id, name in previous_tracks.items() if track_id not in current_tracks}

        # Download new songs.
        for track_id, track_name in new_tracks.items():
            print(f"⬇️ Downloading new track: {track_name}")
            # Add the download command for the song here.
            # Example: subprocess.run(["spotdl", track_name, "--output", str(playlist_folder)], check=True)

        # Remove old songs.
        for track_id, track_name in removed_tracks.items():
            print(f"❌ Removing old track: {track_name}")
         # Find the file in the folder.
        for file in playlist_folder.iterdir():
        # Check whether the filename contains the track name.
            if track_name in file.stem:  # Vergleiche den Namen ohne Erweiterung
                print(f"🗑️ Deleting file: {file}")
                file.unlink()  # Delete the file
            break

        # Aktualisiere den gespeicherten Zustand
        playlists_state[playlist_id] = current_tracks

    # Save the updated playlist state.
    save_playlists_state(playlists_state)

    messagebox.showinfo("Done", "Playlists have been updated.")

def job():
    print("Automatic update started...")
    update_playlists(CLIENT_ID, CLIENT_SECRET)
    print("Automatic update completed.")

def schedule_updates():
    """Schedules hourly playlist updates."""
    # Schedule an update every hour.
    schedule.every().hour.do(job)

    def run_schedule():
        while True:
            schedule.run_pending()
            time.sleep(1)

    thread = threading.Thread(target=run_schedule, daemon=True)
    thread.start()

def create_combined_gui(client_id, client_secret):
    """Creates a combined GUI for playlist selection and credential entry."""
    selected_indexes = []
    playlists = []

    def load_playlists():
        """Loads the user's playlists."""
        try:
            sp = Spotify(auth_manager=SpotifyOAuth(
                client_id=client_id,
                client_secret=client_secret,
                redirect_uri="http://127.0.0.1:8888/callback",
                scope="playlist-read-private playlist-read-collaborative",
                cache_path=".cache-" + client_id[:8]
            ))
            return get_all_playlists(sp)
        except Exception as e:
            messagebox.showerror("Error", f"Authentication failed: {e}")
            return []

    def on_download_click():
        """Starts downloading the selected playlists."""
        if not selected_indexes:
            messagebox.showinfo("Notice", "Please select at least one playlist.")
            return

        desktop_path = Path.home() / "Desktop" / "Playlists"
        desktop_path.mkdir(parents=True, exist_ok=True)

        for index in selected_indexes:
            playlist = playlists[index]
            print(f"▶ Downloading playlist: {playlist.get('name', 'Unknown')}")
            download_playlist(playlist, desktop_path)

        messagebox.showinfo("Done", "The selected playlists have been downloaded.")

    def on_update_click():
        """Starts updating the selected playlists."""
        if not selected_indexes:
            messagebox.showinfo("Notice", "Please select at least one playlist.")
            return

        update_playlists(client_id, client_secret)

    def on_playlist_select():
        """Updates the list of selected playlists."""
        nonlocal selected_indexes
        selected_indexes = [idx for idx, var in enumerate(variables) if var.get()]

    def on_save_credentials():
        """Saves the entered credentials."""
        new_client_id = client_id_entry.get().strip()
        new_client_secret = client_secret_entry.get().strip()

        if not new_client_id or not new_client_secret:
            messagebox.showerror("Error", "Client ID and Client Secret cannot be empty!")
            return

        save_credentials(new_client_id, new_client_secret)
        messagebox.showinfo("Success", "Credentials have been saved.")
        nonlocal client_id, client_secret
        client_id = new_client_id
        client_secret = new_client_secret

    # Main window.
    window = tk.Tk()
    window.title("Playlist-Manager")
    window.geometry("700x600")
    window.configure(bg="#f0f0f0")  # Hintergrundfarbe

    # Heading.
    tk.Label(window, text="Playlist-Manager", font=("Arial", 18, "bold"), bg="#f0f0f0", fg="#333").pack(pady=10)

    # Canvas for playlist selection.
    canvas = tk.Canvas(window, bg="#ffffff", highlightthickness=0)
    frame = ttk.Frame(canvas)
    scrollbar = ttk.Scrollbar(window, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
    canvas.create_window((0, 0), window=frame, anchor="nw")

    variables = []
    playlists = load_playlists()

    for playlist in playlists:
        var = tk.BooleanVar()
        cb = ttk.Checkbutton(frame, text=playlist.get('name', 'Unknown Playlist'), variable=var, command=on_playlist_select)
        cb.pack(anchor="w", padx=10, pady=2)
        variables.append(var)

    def on_frame_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    frame.bind("<Configure>", on_frame_configure)

    # Buttons.
    button_frame = tk.Frame(window, bg="#f0f0f0")
    button_frame.pack(pady=20)

    download_button = tk.Button(
        button_frame,
        text="Download Playlists",
        command=on_download_click,
        font=("Arial", 12, "bold"),
        bg="#4CAF50",
        fg="white",
        width=20,
        height=2
    )
    download_button.grid(row=0, column=0, padx=10)

    update_button = tk.Button(
        button_frame,
        text="Update Playlists",
        command=on_update_click,
        font=("Arial", 12, "bold"),
        bg="#2196F3",
        fg="white",
        width=20,
        height=2
    )
    update_button.grid(row=0, column=1, padx=10)

    # Credential input fields.
    credentials_frame = tk.Frame(window, bg="#f0f0f0")
    credentials_frame.pack(side="bottom", pady=20, anchor="e", padx=20)

    tk.Label(credentials_frame, text="Client ID:", bg="#f0f0f0", fg="#333").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    client_id_entry = tk.Entry(credentials_frame, width=30, bg="#ffffff", fg="#333")
    client_id_entry.insert(0, client_id)
    client_id_entry.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(credentials_frame, text="Client Secret:", bg="#f0f0f0", fg="#333").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    client_secret_entry = tk.Entry(credentials_frame, width=30, show="*", bg="#ffffff", fg="#333")
    client_secret_entry.insert(0, client_secret)
    client_secret_entry.grid(row=1, column=1, padx=5, pady=5)

    save_button = tk.Button(
        credentials_frame,
        text="Save",
        command=on_save_credentials,
        font=("Arial", 10, "bold"),
        bg="#4CAF50",
        fg="white"
    )
    save_button.grid(row=2, column=1, pady=10, sticky="e")

    window.mainloop()

def ensure_library_installed(library_name):
    """Checks whether a library is installed and installs it if needed."""
    try:
        __import__(library_name)
        print(f"✅ {library_name} is already installed.")
    except ImportError:
        print(f"⬇️ Installing {library_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", library_name])

if __name__ == "__main__":
    # Check and install all required libraries.
    required_libraries = ["spotipy", "schedule", "requests"]
    for lib in required_libraries:
        ensure_library_installed(lib)

    # Ensure spotdl is installed.
    ensure_spotdl_installed()

    # Ensure FFmpeg is installed.
    ensure_ffmpeg_installed()

    # Load or request credentials.
    credentials = load_credentials()
    if credentials:
        client_id = credentials["client_id"]
        client_secret = credentials["client_secret"]
    else:
        credentials = get_credentials_gui()
        client_id = credentials.get("client_id")
        client_secret = credentials.get("client_secret")
        save_credentials(client_id, client_secret)

    # Set credentials as global variables.
    global CLIENT_ID, CLIENT_SECRET
    CLIENT_ID = client_id
    CLIENT_SECRET = client_secret

    if not CLIENT_ID or not CLIENT_SECRET:
        print("❌ Error: Client ID and Client Secret are required.")
        sys.exit(1)

    # Schedule automatic updates.
    schedule_updates()

    # Start the combined GUI.
    create_combined_gui(CLIENT_ID, CLIENT_SECRET)