import threading
import json
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import List

from scanner.discovery import get_local_network, discover_hosts
from scanner.portscan import tcp_connect_scan
from scanner.assess import assess_host_ports, sanitize
from scanner.nmap_integration import is_available
from scanner.ai import summarize_assessment


APP_TITLE = "CONCORD SCANNER"


class ScannerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title(APP_TITLE)
        self.cancel_event = threading.Event()
        self.scan_thread: threading.Thread | None = None

        frm = ttk.Frame(root, padding=10)
        frm.grid(row=0, column=0, sticky="nsew")

        # Controls
        ctl = ttk.Frame(frm)
        ctl.grid(row=0, column=0, sticky="ew")

        self.network_var = tk.StringVar()
        self.network_var.set(get_local_network() or "")
        ttk.Label(ctl, text="Network:").grid(row=0, column=0)
        self.net_entry = ttk.Entry(ctl, textvariable=self.network_var, width=20)
        self.net_entry.grid(row=0, column=1)

        self.use_nmap = tk.BooleanVar(value=False)
        ttk.Checkbutton(ctl, text="Use nmap", variable=self.use_nmap).grid(row=0, column=2, padx=8)

        self.start_btn = ttk.Button(ctl, text="Start Scan", command=self.start_scan)
        self.start_btn.grid(row=0, column=3, padx=6)
        self.stop_btn = ttk.Button(ctl, text="Stop Scan", command=self.stop_scan, state="disabled")
        self.stop_btn.grid(row=0, column=4)
        # Export controls
        self.export_fmt = tk.StringVar(value="json")
        fmt_menu = ttk.OptionMenu(ctl, self.export_fmt, "json", "json", "txt", "pdf")
        fmt_menu.grid(row=0, column=5, padx=6)
        self.export_btn = ttk.Button(ctl, text="Export All", command=self.export_all)
        self.export_btn.grid(row=0, column=6, padx=6)
        self.save_selected_btn = ttk.Button(ctl, text="Save Selected", command=self.save_selected)
        self.save_selected_btn.grid(row=0, column=7, padx=6)
        self.ai_btn = ttk.Button(ctl, text="AI Summary", command=self.ai_summary)
        self.ai_btn.grid(row=0, column=8, padx=6)

        # Summary and Hosts list
        summary_frame = ttk.Frame(frm)
        summary_frame.grid(row=1, column=0, sticky="ew", pady=4)
        ttk.Label(summary_frame, text="Summary:").grid(row=0, column=0, sticky="w")
        self.summary_labels = {}
        for i, key in enumerate(["total", "critical", "high", "medium", "low", "top"]):
            lbl = ttk.Label(summary_frame, text=f"{key.capitalize()}: 0")
            lbl.grid(row=0, column=i+1, padx=6)
            self.summary_labels[key] = lbl

        # Hosts list
        list_frame = ttk.Frame(frm)
        list_frame.grid(row=1, column=0, sticky="nsew", pady=8)
        ttk.Label(list_frame, text="Discovered Hosts:").grid(row=0, column=0, sticky="w")
        self.host_list = tk.Listbox(list_frame, height=10, width=50)
        self.host_list.grid(row=1, column=0, sticky="nsew")
        self.host_list.bind("<<ListboxSelect>>", self.on_select)

        # Details
        ttk.Label(frm, text="Details:").grid(row=2, column=0, sticky="w")
        self.details = tk.Text(frm, height=10, width=80)
        self.details.grid(row=3, column=0, sticky="nsew")

        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)

        self.discovered = []

    def start_scan(self):
        if self.scan_thread and self.scan_thread.is_alive():
            messagebox.showinfo(APP_TITLE, "Scan already running")
            return
        self.cancel_event.clear()
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.host_list.delete(0, tk.END)
        self.details.delete("1.0", tk.END)
        self.scan_thread = threading.Thread(target=self._run_scan, daemon=True)
        self.scan_thread.start()

    def stop_scan(self):
        self.cancel_event.set()
        self.stop_btn.config(state="disabled")
        self.start_btn.config(state="normal")

    def _run_scan(self):
        net = self.network_var.get().strip()
        if not net:
            net = get_local_network()
            if not net:
                messagebox.showerror(APP_TITLE, "Unable to determine local network; enter a network CIDR.")
                self.start_btn.config(state="normal")
                self.stop_btn.config(state="disabled")
                return

        self._append_details(f"Discovering hosts on {net}...\n")
        try:
            self.discovered = discover_hosts(net)
        except Exception as e:
            self._append_details(f"Discovery failed: {e}\n")
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            return

        for h in self.discovered:
            if self.cancel_event.is_set():
                self._append_details("Scan cancelled during discovery.\n")
                break
            self.host_list.insert(tk.END, h.get("ip"))

        # update summary after discovery
        self._update_summary()

        # perform port scans sequentially so we can cancel between hosts
        for h in self.discovered:
            if self.cancel_event.is_set():
                self._append_details("Scan cancelled.\n")
                break
            ip = h.get("ip")
            self._append_details(f"Scanning {ip}...\n")
            use_nmap = self.use_nmap.get()
            if use_nmap and not is_available():
                self._append_details("nmap not available; using internal scanner.\n")
            res = tcp_connect_scan(ip, [21,22,23,25,53,80,110,139,143,443,445,3306,3389,5432,5900,8080], cancel_event=self.cancel_event)
            assessment = assess_host_ports(ip, res)
            # attach assessment to discovered entry
            h["assessment"] = assessment
            self._append_details(f"Completed {ip} — {len(assessment['issues'])} issues.\n")
            # update dashboard after each host
            self._update_summary()

        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

    def _append_details(self, text: str):
        def cb():
            self.details.insert(tk.END, text)
            self.details.see(tk.END)
        self.root.after(0, cb)

    def _format_assessment_text(self, assessment: dict) -> str:
        lines = []
        lines.append(f"Host: {sanitize(assessment.get('host') or '')}")
        issues = assessment.get('issues', [])
        if not issues:
            lines.append("  No issues found.")
        for i in issues:
            svc = sanitize(i.get('service') or '')
            risk = sanitize(i.get('risk') or '')
            rem = sanitize(i.get('remediation') or '')
            banner = sanitize(i.get('banner') or '')
            lines.append(f"- Port {i.get('port')}: {svc} (severity: {i.get('severity')})")
            lines.append(f"    Risk: {risk}")
            if rem:
                lines.append(f"    Remediation: {rem}")
            if banner:
                lines.append(f"    Banner: {banner}")
        return "\n".join(lines)

    def save_selected(self):
        sel = self.host_list.curselection()
        if not sel:
            messagebox.showinfo(APP_TITLE, "No host selected")
            return
        idx = sel[0]
        entry = self.discovered[idx]
        assessment = entry.get('assessment')
        if not assessment:
            messagebox.showinfo(APP_TITLE, "No assessment available for selected host")
            return
        fmt = self.export_fmt.get()
        path = filedialog.asksaveasfilename(defaultextension='.'+fmt, filetypes=[(fmt.upper(), '*.'+fmt)])
        if not path:
            return
        try:
            self._export_to_file(fmt, path, assessment)
            messagebox.showinfo(APP_TITLE, f"Saved to {path}")
        except Exception as e:
            messagebox.showerror(APP_TITLE, f"Failed to save: {e}")

    def ai_summary(self):
        if not self.discovered:
            messagebox.showinfo(APP_TITLE, "No scan data available to summarize")
            return

        sel = self.host_list.curselection()

        def worker():
            try:
                if sel:
                    entry = self.discovered[sel[0]]
                    assessment = entry.get('assessment') or {"host": entry.get('ip'), "issues": []}
                    text = summarize_assessment(assessment)
                    title = f"AI Summary - {assessment.get('host')}"
                else:
                    # aggregate a simple combined assessment
                    agg = {"host": "multiple", "issues": []}
                    for h in self.discovered:
                        a = h.get('assessment') or {"host": h.get('ip'), "issues": []}
                        for it in a.get('issues', []):
                            agg['issues'].append(it)
                    text = summarize_assessment(agg)
                    title = "AI Summary - Combined"

                def show():
                    win = tk.Toplevel(self.root)
                    win.title(title)
                    txt = tk.Text(win, width=80, height=20)
                    txt.pack(fill='both', expand=True)
                    txt.insert(tk.END, text)
                    txt.config(state='disabled')
                self.root.after(0, show)
            except Exception as e:
                self._append_details(f"AI summary failed: {e}\n")
            finally:
                self.root.after(0, lambda: self.ai_btn.config(state="normal"))

        # disable button while running
        self.ai_btn.config(state="disabled")
        threading.Thread(target=worker, daemon=True).start()


    def check_ai_updates(self):
        # Prompt for URL (default from env) or use default
        url = os.environ.get('CONCORD_AI_UPDATE_URL')
        if not url:
            url = simpledialog.askstring(APP_TITLE, "Enter AI update URL (or leave blank for default):")
        def worker():
            try:
                self._append_details("Checking for AI updates...\n")
                res = is_online() and summarize_assessment and __import__('scanner.ai')
            except Exception:
                pass
            try:
                from scanner.ai import check_for_ai_updates, apply_ai_update
                result = check_for_ai_updates(url)
                if result.get('available') == 'yes':
                    ver = result.get('remote_version')
                    self.root.after(0, lambda: messagebox.askyesno(APP_TITLE, f"AI update available (v{ver}). Update now?") and threading.Thread(target=self._apply_ai_update, args=(url,), daemon=True).start())
                else:
                    msg = result.get('message') or 'No update available'
                    self._append_details(f"AI update check: {msg}\n")
            except Exception as e:
                self._append_details(f"AI update check failed: {e}\n")
            finally:
                self.root.after(0, lambda: self.ai_update_btn.config(state='normal'))

        self.ai_update_btn.config(state='disabled')
        threading.Thread(target=worker, daemon=True).start()

    def _apply_ai_update(self, url: str | None = None):
        try:
            from scanner.ai import apply_ai_update
            ok = apply_ai_update(url)
            if ok:
                self._append_details("AI rules updated successfully.\n")
                messagebox.showinfo(APP_TITLE, "AI rules updated successfully.")
            else:
                self._append_details("AI update failed.\n")
                messagebox.showerror(APP_TITLE, "AI update failed.")
        except Exception as e:
            self._append_details(f"AI update error: {e}\n")

    def export_all(self):
        if not self.discovered:
            messagebox.showinfo(APP_TITLE, "No scan data available to export")
            return
        fmt = self.export_fmt.get()
        path = filedialog.asksaveasfilename(defaultextension='.'+fmt, filetypes=[(fmt.upper(), '*.'+fmt)])
        if not path:
            return
        try:
            # prepare data: list of assessments (attach empty assessments if missing)
            data = []
            for h in self.discovered:
                a = h.get('assessment') or {"host": h.get('ip'), "issues": []}
                a['mac'] = h.get('mac')
                data.append(a)
            self._export_to_file(fmt, path, data)
            messagebox.showinfo(APP_TITLE, f"Exported to {path}")
        except Exception as e:
            messagebox.showerror(APP_TITLE, f"Failed to export: {e}")

    def _export_to_file(self, fmt: str, path: str, data):
        fmt = fmt.lower()
        if fmt == 'json':
            with open(path, 'w', encoding='utf-8') as f:
                import json

                json.dump(data, f, indent=2)
        elif fmt == 'txt':
            with open(path, 'w', encoding='utf-8') as f:
                if isinstance(data, list):
                    for item in data:
                        f.write(self._format_assessment_text(item))
                        f.write('\n\n')
                else:
                    f.write(self._format_assessment_text(data))
        elif fmt == 'pdf':
            try:
                from reportlab.lib.pagesizes import letter
                from reportlab.pdfgen import canvas
            except Exception:
                raise RuntimeError("reportlab not installed; install via 'pip install reportlab' to enable PDF export")
            c = canvas.Canvas(path, pagesize=letter)
            width, height = letter
            y = height - 40
            if isinstance(data, list):
                for item in data:
                    txt = self._format_assessment_text(item)
                    for line in txt.split('\n'):
                        c.drawString(40, y, line)
                        y -= 14
                        if y < 40:
                            c.showPage()
                            y = height - 40
                    y -= 10
            else:
                txt = self._format_assessment_text(data)
                for line in txt.split('\n'):
                    c.drawString(40, y, line)
                    y -= 14
                    if y < 40:
                        c.showPage()
                        y = height - 40
            c.save()
        else:
            raise RuntimeError(f"Unsupported export format: {fmt}")

    def on_select(self, evt):
        sel = evt.widget.curselection()
        if not sel:
            return
        idx = sel[0]
        entry = self.discovered[idx]
        assessment = entry.get("assessment")
        if not assessment:
            self.details.delete("1.0", tk.END)
            self.details.insert(tk.END, "No detailed assessment available for this host yet.\n")
            return
        pretty = json.dumps(assessment, indent=2)
        self.details.delete("1.0", tk.END)
        self.details.insert(tk.END, pretty)

    def _update_summary(self):
        # compute severity counts
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        top_host = None
        top_sev = None
        total = len(self.discovered)
        for h in self.discovered:
            a = h.get("assessment")
            if not a:
                continue
            for issue in a.get("issues", []):
                sev = issue.get("severity", "medium")
                if sev not in counts:
                    counts[sev] = counts.get(sev, 0) + 1
                else:
                    counts[sev] += 1
                # determine highest severity host
                level = {"low": 1, "medium": 2, "high": 3, "critical": 4}.get(sev, 2)
                if top_sev is None or level > top_sev:
                    top_sev = level
                    top_host = h.get("ip")

        # update labels
        self.summary_labels["total"].config(text=f"Total: {total}")
        for k in ["critical", "high", "medium", "low"]:
            self.summary_labels[k].config(text=f"{k.capitalize()}: {counts.get(k,0)}")
        self.summary_labels["top"].config(text=f"Top: {top_host or 'N/A'}")


def run():
    root = tk.Tk()
    app = ScannerApp(root)
    root.mainloop()
