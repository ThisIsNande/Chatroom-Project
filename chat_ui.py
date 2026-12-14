import queue
import socket
import threading
import customtkinter


class TextFrame(customtkinter.CTkFrame):
    def __init__(self, master, on_send, **kwargs):
        super().__init__(master, corner_radius=0, height=56, **kwargs)
        self.on_send = on_send
        self.grid_columnconfigure(0, weight=1)
        self.grid_propagate(False)

        self.msg_entry = customtkinter.CTkEntry(self, placeholder_text="Type a message...(Enter to send)", corner_radius=8, height=34)
        self.msg_entry.grid(row=0, column=0, padx=(0, 8), pady=12, sticky="ew")
        self.msg_entry.bind("<Return>", lambda e: self.on_send())

        self.send_btn = customtkinter.CTkButton(self, text="Send >", width=80, height=34, corner_radius=8, fg_color="#3a6fd8", hover_color="#2f5bbf", command=self.on_send)
        self.send_btn.grid(row=0, column=1, padx=(0, 8), pady=12)

        self.emoji_btn = customtkinter.CTkButton(self, text="Emoji", width=36, height=34, corner_radius=8, fg_color="#3a4555", hover_color="#4a5565")
        self.emoji_btn.grid(row=0, column=2, padx=(0, 12), pady=12)

    def get_message(self) -> str:
        return self.msg_entry.get().strip()

    def clear_message(self):
        self.msg_entry.delete(0, "end")


class ChatFrame(customtkinter.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, corner_radius=10, **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.chat_box = customtkinter.CTkTextbox(self, wrap='word', activate_scrollbars=True, corner_radius=10, state="disabled")
        self.chat_box.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")

    def append_message(self, message: str):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", message + "\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")

    def clear(self):
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")


class TopBar(customtkinter.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, corner_radius=0, height=40, **kwargs)
        self.grid_columnconfigure(1, weight=1)
        self.grid_propagate(False)

        self.room_label = customtkinter.CTkLabel(self, text="Room: Main Room", font=customtkinter.CTkFont(size=14, weight="bold"))
        self.room_label.grid(row=0, column=0, padx=16, pady=8, sticky="w")

        self.btn_frame = customtkinter.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=0, column=2, padx=12, pady=6, sticky="e")

        self.online_badge = customtkinter.CTkLabel(self.btn_frame, text="● Online", text_color="#2ecc71", font=customtkinter.CTkFont(size=14))
        self.online_badge.grid(row=0, column=0, padx=(0, 8))

        self.leave_btn = customtkinter.CTkButton(self.btn_frame, text="Leave", width=70, height=28, fg_color="#3a6fd8", hover_color="#2f5bbf", corner_radius=6)
        self.leave_btn.grid(row=0, column=1)


class OnlineFrame(customtkinter.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, corner_radius=10, **kwargs)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.online_label = customtkinter.CTkLabel(self, text="● Online", text_color="#2ecc71", font=customtkinter.CTkFont(size=12, weight="bold"), anchor="w")
        self.online_label.grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        self.user_box = customtkinter.CTkTextbox(self, wrap='word', activate_scrollbars=False, corner_radius=6, state="disabled")
        self.user_box.grid(row=1, column=0, padx=6, pady=(0, 6), sticky="nsew")

    def set_users(self, usernames):
        """Replace the whole list with what the server says is online."""
        self.user_box.configure(state="normal")
        self.user_box.delete("1.0", "end")
        for name in usernames:
            self.user_box.insert("end", name + " is online\n")
        self.user_box.configure(state="disabled")


class LogInFrame(customtkinter.CTkFrame):
    def __init__(self, master, join_command):
        super().__init__(master, corner_radius=24)

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(6, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.username = customtkinter.StringVar(value="")
        self.host = customtkinter.StringVar(value="127.0.0.1")
        self.port = customtkinter.StringVar(value="1234")

        self.title_lbl = customtkinter.CTkLabel(self, text="Log in", font=("Segoe UI", 28, "bold"))
        self.title_lbl.grid(row=1, column=0, pady=(40, 6), padx=24)

        self.subtitle = customtkinter.CTkLabel(self, text="Real-Time Chat", font=("Segoe UI", 14))
        self.subtitle.grid(row=2, column=0, pady=(0, 24), padx=24)

        self.card = customtkinter.CTkFrame(self, corner_radius=24)
        self.card.grid(row=3, column=0, padx=28, pady=12, sticky="n")
        self.card.grid_columnconfigure(1, weight=1)

        self.u_lbl = customtkinter.CTkLabel(self.card, text="Username")
        self.u_ent = customtkinter.CTkEntry(self.card, textvariable=self.username, placeholder_text="e.g., John Doe")
        self.h_lbl = customtkinter.CTkLabel(self.card, text="Server Host")
        self.h_ent = customtkinter.CTkEntry(self.card, textvariable=self.host)
        self.p_lbl = customtkinter.CTkLabel(self.card, text="Port")
        self.p_ent = customtkinter.CTkEntry(self.card, textvariable=self.port)
        self.btn = customtkinter.CTkButton(self.card, text="Join Chat ▶", height=42, command=join_command)

        self.u_lbl.grid(row=0, column=0, padx=(16, 12), pady=12, sticky="e")
        self.u_ent.grid(row=0, column=1, padx=(0, 16), pady=12, sticky="ew")
        self.h_lbl.grid(row=1, column=0, padx=(16, 12), pady=12, sticky="e")
        self.h_ent.grid(row=1, column=1, padx=(0, 16), pady=12, sticky="ew")
        self.p_lbl.grid(row=2, column=0, padx=(16, 12), pady=12, sticky="e")
        self.p_ent.grid(row=2, column=1, padx=(0, 16), pady=12, sticky="ew")
        self.btn.grid(row=3, column=0, columnspan=2, padx=16, pady=(12, 16), sticky="ew")

        for entry in (self.u_ent, self.h_ent, self.p_ent):
            entry.bind("<Return>", lambda e: join_command())

        self.error_lbl = customtkinter.CTkLabel(self, text="", text_color="#e74c3c")
        self.error_lbl.grid(row=4, column=0, pady=(0, 4))

        self.footer = customtkinter.CTkLabel(self, text="Connect, chat, and vibe in real time", font=("Segoe UI", 12))
        self.footer.grid(row=5, column=0, pady=(8, 24))

    def get_username(self):
        return self.username.get().strip()

    def get_host(self):
        return self.host.get().strip()

    def get_port(self):
        return self.port.get().strip()

    def show_error(self, text):
        self.error_lbl.configure(text=text)


class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("980x640")
        self.title("Chatroom")
        customtkinter.set_appearance_mode('dark')
        customtkinter.set_default_color_theme('blue')

        self.username = "Guest"
        self.sock = None
        self.incoming = queue.Queue()   # listener thread -> GUI thread

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.top_bar = TopBar(self)
        self.top_bar.leave_btn.configure(command=self.show_login)
        self.top_bar.grid_remove()

        self.login_frame = LogInFrame(self, join_command=self.show_chat)
        self.login_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")

        self.main_frame = customtkinter.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid_remove()
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=3)
        self.main_frame.grid_columnconfigure(1, weight=1)

        self.text_frame = TextFrame(self.main_frame, on_send=self.handle_send)
        self.text_frame.grid(row=1, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="ew")

        self.chat_frame = ChatFrame(self.main_frame)
        self.chat_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="nsew")

        self.online_frame = OnlineFrame(self.main_frame)
        self.online_frame.grid(row=0, column=1, padx=(0, 16), pady=12, sticky="nsew")

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(100, self.poll_incoming)

    # ---------- networking ----------
    def connect_to_server(self, host, port, username):
        """Connect, send the username, wait for OK/ERR. Returns (sock, reader)."""
        sock = socket.create_connection((host, port), timeout=5)
        try:
            sock.sendall((username + "\n").encode("utf-8"))
            reader = sock.makefile("r", encoding="utf-8", newline="\n")
            reply = reader.readline().strip()
            if reply != "OK":
                raise ConnectionError(reply[4:] if reply.startswith("ERR:") else "Server closed the connection")
            sock.settimeout(None)
            return sock, reader
        except Exception:
            sock.close()
            raise

    def listen_to_server(self, sock, reader):
        """Background thread: read lines and queue them. Never touch widgets here."""
        try:
            for line in reader:
                self.incoming.put((sock, line.rstrip("\n")))
        except (OSError, UnicodeDecodeError):
            pass
        self.incoming.put((sock, None))   # None = connection ended

    def poll_incoming(self):
        """GUI thread, every 100 ms: drain the queue and update widgets."""
        try:
            while True:
                sock, line = self.incoming.get_nowait()
                if sock is not self.sock:      # stale data from an old connection
                    continue
                if line is None:
                    self.show_login("Disconnected from server")
                elif line.startswith("MSG:"):
                    self.chat_frame.append_message(line[4:])
                elif line.startswith("SYS:"):
                    self.chat_frame.append_message(f"— {line[4:]} —")
                elif line.startswith("USERS:"):
                    names = [n for n in line[6:].split(",") if n]
                    self.online_frame.set_users(names)
        except queue.Empty:
            pass
        self.after(100, self.poll_incoming)

    def disconnect(self):
        sock, self.sock = self.sock, None
        if sock:
            try:
                sock.close()
            except OSError:
                pass

    # ---------- UI actions ----------
    def handle_send(self):
        msg = self.text_frame.get_message()
        if not msg or not self.sock:
            return
        try:
            self.sock.sendall((msg + "\n").encode("utf-8"))
        except OSError:
            self.show_login("Connection lost")
            return
        self.text_frame.clear_message()
        # No local append: the server broadcasts it back to everyone, including you.

    def show_chat(self):
        username = self.login_frame.get_username()
        host = self.login_frame.get_host()

        if not username:
            self.login_frame.show_error("Username cannot be empty")
            return
        try:
            port = int(self.login_frame.get_port())
        except ValueError:
            self.login_frame.show_error("Port must be a number")
            return

        try:
            sock, reader = self.connect_to_server(host, port, username)
        except (OSError, ConnectionError) as e:
            self.login_frame.show_error(f"Unable to connect: {e}")
            return

        self.sock = sock
        self.username = username
        threading.Thread(target=self.listen_to_server, args=(sock, reader), daemon=True).start()

        self.chat_frame.clear()
        self.login_frame.show_error("")
        self.login_frame.grid_remove()
        self.top_bar.grid(row=0, column=0, sticky="ew")
        self.main_frame.grid(row=1, column=0, sticky="nsew")

    def show_login(self, error=""):
        self.disconnect()
        self.top_bar.grid_remove()
        self.main_frame.grid_remove()
        self.login_frame.show_error(error if isinstance(error, str) else "")
        self.login_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")

    def on_close(self):
        self.disconnect()
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
