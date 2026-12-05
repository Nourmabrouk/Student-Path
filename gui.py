"""
MEMBER 5 - GUI DEVELOPER  (Tkinter)

Screens (tabs):
  1. Student Profile        - registration + interests + skills / courses / projects done
  2. Career Selection       - recommended careers + free choice of any career
  3. Learning Roadmap       - progress, skill gap, ordered steps, visual diagram
  4. Courses & Projects     - courses and suggested projects for the roadmap

Run:  python gui.py
"""
import tkinter as tk
from tkinter import ttk, messagebox

from prolog_bridge import (PrologBridge, PrologError, ValidationError,
                           validate_student)

MAJORS = ["Computer Science", "Information Technology", "Software Engineering",
          "Data Science", "Mathematics", "Other"]


def pretty(atom):
    return atom.replace("_", " ").title()


# ======================================================================
#  Small reusable widget: scrollable multi-select list
# ======================================================================
class MultiList(ttk.LabelFrame):
    def __init__(self, parent, title, items, height=11):
        """items = [(atom, label), ...]"""
        super().__init__(parent, text=title)
        self.atoms = [a for a, _ in items]
        self.lb = tk.Listbox(self, selectmode="multiple", exportselection=False,
                             height=height, width=34)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.lb.yview)
        self.lb.configure(yscrollcommand=sb.set)
        self.lb.pack(side="left", fill="both", expand=True, padx=(4, 0), pady=4)
        sb.pack(side="right", fill="y", pady=4)
        for _, label in items:
            self.lb.insert("end", label)

    def get(self):
        return [self.atoms[i] for i in self.lb.curselection()]

    def set(self, chosen):
        self.lb.selection_clear(0, "end")
        for i, a in enumerate(self.atoms):
            if a in chosen:
                self.lb.selection_set(i)

    def clear(self):
        self.lb.selection_clear(0, "end")


# ======================================================================
class App(tk.Tk):
    def __init__(self, bridge, catalog):
        super().__init__()
        self.bridge = bridge
        self.catalog = catalog
        self.career_names = {pretty(c): c for c in catalog["careers"]}
        self.students = {}        # registered students  {name_atom: dict}
        self.student = None       # student used for the last recommendation

        self.title("Personalized Learning Roadmap  -  Prolog + Tkinter")
        self.geometry("1120x780")
        self.minsize(980, 700)

        style = ttk.Style(self)
        style.configure("Title.TLabel", font=("Segoe UI", 13, "bold"))
        style.configure("Big.TButton", font=("Segoe UI", 10, "bold"), padding=6)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)
        self.tab_profile = ttk.Frame(self.notebook)
        self.tab_careers = ttk.Frame(self.notebook)
        self.tab_roadmap = ttk.Frame(self.notebook)
        self.tab_resources = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_profile, text="1. Student Profile")
        self.notebook.add(self.tab_careers, text="2. Career Selection")
        self.notebook.add(self.tab_roadmap, text="3. Learning Roadmap")
        self.notebook.add(self.tab_resources, text="4. Courses & Projects")

        self._build_profile()
        self._build_careers()
        self._build_roadmap()
        self._build_resources()

    # ==================================================================
    #  SCREEN 1 - Student registration / profile
    # ==================================================================
    def _build_profile(self):
        f = self.tab_profile

        reg = ttk.LabelFrame(f, text="Student registration")
        reg.pack(fill="x", padx=10, pady=8)

        ttk.Label(reg, text="Name (English):").grid(row=0, column=0, sticky="w", padx=6, pady=6)
        self.name_var = tk.StringVar()
        ttk.Entry(reg, textvariable=self.name_var, width=22).grid(row=0, column=1, padx=6)

        ttk.Label(reg, text="Academic year:").grid(row=0, column=2, sticky="w", padx=6)
        self.year_var = tk.StringVar(value="1")
        ttk.Combobox(reg, textvariable=self.year_var, values=["1", "2", "3", "4", "5"],
                     state="readonly", width=5).grid(row=0, column=3, padx=6)

        ttk.Label(reg, text="Major:").grid(row=0, column=4, sticky="w", padx=6)
        self.major_var = tk.StringVar(value=MAJORS[0])
        ttk.Combobox(reg, textvariable=self.major_var, values=MAJORS,
                     state="readonly", width=22).grid(row=0, column=5, padx=6)

        ttk.Button(reg, text="Register / update student",
                   command=self.on_register).grid(row=0, column=6, padx=10)

        ttk.Label(reg, text="Registered students:").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.reg_var = tk.StringVar()
        self.reg_combo = ttk.Combobox(reg, textvariable=self.reg_var, state="readonly",
                                      values=[], width=22)
        self.reg_combo.grid(row=1, column=1, padx=6)
        self.reg_combo.bind("<<ComboboxSelected>>", self.on_load_student)
        ttk.Button(reg, text="New / clear form", command=self.on_clear).grid(
            row=1, column=2, columnspan=2, padx=6)

        # interests
        box = ttk.LabelFrame(f, text="Your interests (tick all that apply)")
        box.pack(fill="x", padx=10, pady=6)
        self.interest_vars = {}
        for i, it in enumerate(self.catalog["interests"]):
            v = tk.BooleanVar()
            self.interest_vars[it] = v
            ttk.Checkbutton(box, text=pretty(it), variable=v).grid(
                row=0, column=i, sticky="w", padx=10, pady=4)

        # what the student already has
        lists = ttk.Frame(f)
        lists.pack(fill="both", expand=True, padx=10, pady=4)
        self.skill_list = MultiList(
            lists, "Skills you already have (Ctrl/click to select several)",
            [(s, pretty(s)) for s in self.catalog["skills"]])
        self.course_list = MultiList(
            lists, "Courses you completed",
            [(c, f"{pretty(c)}  [{pretty(s)}]") for c, s in self.catalog["courses"]])
        self.project_list = MultiList(
            lists, "Projects you completed",
            [(p, f"{pretty(p)}  [{pretty(s)}]") for p, s in self.catalog["projects"]])
        for w in (self.skill_list, self.course_list, self.project_list):
            w.pack(side="left", fill="both", expand=True, padx=4)

        ttk.Button(f, text="Save profile  >>  Recommend careers", style="Big.TButton",
                   command=self.on_recommend).pack(pady=10)

    def _collect_student(self):
        return {
            "name": self.name_var.get(),
            "year": self.year_var.get(),
            "major": self.major_var.get(),
            "interests": [k for k, v in self.interest_vars.items() if v.get()],
            "skills": self.skill_list.get(),
            "courses": self.course_list.get(),
            "projects": self.project_list.get(),
        }

    def _fill_form(self, s):
        self.name_var.set(s["name"])
        self.year_var.set(str(s["year"]))
        self.major_var.set(s["major"] or MAJORS[0])
        for k, v in self.interest_vars.items():
            v.set(k in s["interests"])
        self.skill_list.set(s["skills"])
        self.course_list.set(s["courses"])
        self.project_list.set(s["projects"])

    def on_register(self):
        try:
            clean = validate_student(self._collect_student())
        except ValidationError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        self.students[clean["name"]] = clean
        self.reg_combo.configure(values=sorted(self.students))
        self.reg_var.set(clean["name"])
        messagebox.showinfo("Registered", f"Student '{pretty(clean['name'])}' saved.")

    def on_load_student(self, _event=None):
        s = self.students.get(self.reg_var.get())
        if s:
            self._fill_form(s)

    def on_clear(self):
        self.name_var.set("")
        self.year_var.set("1")
        self.major_var.set(MAJORS[0])
        for v in self.interest_vars.values():
            v.set(False)
        for w in (self.skill_list, self.course_list, self.project_list):
            w.clear()
        self.reg_var.set("")

    # ==================================================================
    #  SCREEN 2 - Career selection / recommendation
    # ==================================================================
    def _build_careers(self):
        f = self.tab_careers
        ttk.Label(f, text="Recommended careers (best match first)",
                  style="Title.TLabel").pack(anchor="w", padx=10, pady=8)

        cols = ("career", "score", "skills", "interests")
        self.rec_tree = ttk.Treeview(f, columns=cols, show="headings", height=7)
        for c, t, w in (("career", "Career", 230), ("score", "Score", 70),
                        ("skills", "Required skills you have", 200),
                        ("interests", "Matching interests", 380)):
            self.rec_tree.heading(c, text=t)
            self.rec_tree.column(c, width=w, anchor="w")
        self.rec_tree.pack(fill="x", padx=10)
        self.rec_tree.bind("<<TreeviewSelect>>", self.on_rec_select)

        self.rec_note = ttk.Label(f, text="", foreground="#b45309")
        self.rec_note.pack(anchor="w", padx=10, pady=4)

        pick = ttk.LabelFrame(f, text="Choose your target career")
        pick.pack(fill="x", padx=10, pady=8)
        self.career_var = tk.StringVar()
        combo = ttk.Combobox(pick, textvariable=self.career_var, state="readonly",
                             values=sorted(self.career_names), width=34)
        combo.pack(side="left", padx=8, pady=8)
        combo.bind("<<ComboboxSelected>>", lambda e: self._update_required())
        ttk.Button(pick, text="Build learning roadmap  >>", style="Big.TButton",
                   command=self.on_roadmap).pack(side="left", padx=8)

        req = ttk.LabelFrame(f, text="Skills required for the selected career")
        req.pack(fill="x", padx=10, pady=6)
        self.req_label = ttk.Label(req, text="-", wraplength=1000, justify="left")
        self.req_label.pack(anchor="w", padx=8, pady=8)

    def _update_required(self):
        career = self.career_names.get(self.career_var.get())
        skills = self.catalog["career_skills"].get(career, [])
        self.req_label.config(text=", ".join(pretty(s) for s in skills) or "-")

    def on_recommend(self):
        student = self._collect_student()
        try:
            recs = self.bridge.recommend(student)
            clean = validate_student(student)
        except (ValidationError, PrologError) as e:
            messagebox.showerror("Error", str(e))
            return
        self.student = clean
        self.students[clean["name"]] = clean
        self.reg_combo.configure(values=sorted(self.students))
        self.reg_var.set(clean["name"])

        self.rec_tree.delete(*self.rec_tree.get_children())
        for r in recs:
            self.rec_tree.insert("", "end", iid=r["career"], values=(
                pretty(r["career"]), r["score"], f"{r['percent']}%",
                ", ".join(pretty(x) for x in r["shared"]) or "-"))
        if recs:
            self.rec_note.config(text="")
            self.rec_tree.selection_set(recs[0]["career"])
        else:
            self.rec_note.config(
                text="No career matched your interests/skills - pick any career below.")
        self.notebook.select(self.tab_careers)

    def on_rec_select(self, _event):
        sel = self.rec_tree.selection()
        if sel:
            self.career_var.set(pretty(sel[0]))
            self._update_required()

    # ==================================================================
    #  SCREEN 3 - Learning roadmap
    # ==================================================================
    def _build_roadmap(self):
        f = self.tab_roadmap
        self.road_title = ttk.Label(f, text="No roadmap yet - choose a career first",
                                    style="Title.TLabel")
        self.road_title.pack(anchor="w", padx=10, pady=6)

        prog = ttk.Frame(f)
        prog.pack(fill="x", padx=10)
        self.progress = ttk.Progressbar(prog, length=420, maximum=100)
        self.progress.pack(side="left")
        self.prog_label = ttk.Label(prog, text="")
        self.prog_label.pack(side="left", padx=10)

        lists = ttk.Frame(f)
        lists.pack(fill="x", padx=10, pady=6)
        self.have_list = self._listbox(lists, "Required skills you already have")
        self.missing_list = self._listbox(lists, "Required skills still missing")

        cols = ("n", "skill", "prereq", "courses", "projects", "status")
        self.step_tree = ttk.Treeview(f, columns=cols, show="headings", height=6)
        for c, t, w in (("n", "#", 35), ("skill", "Skill", 150),
                        ("prereq", "Prerequisites", 190), ("courses", "Course", 210),
                        ("projects", "Suggested project", 240), ("status", "Status", 120)):
            self.step_tree.heading(c, text=t)
            self.step_tree.column(c, width=w, anchor="w")
        self.step_tree.pack(fill="x", padx=10)
        self.step_tree.tag_configure("ready", background="#dcfce7")

        self.legend = ttk.Label(
            f, text="Diagram:  green = you can start now   |   blue = unlocks after its prerequisites")
        self.legend.pack(anchor="w", padx=10, pady=(6, 0))

        holder = ttk.Frame(f)
        holder.pack(fill="both", expand=True, padx=10, pady=6)
        self.canvas = tk.Canvas(holder, height=200, bg="white", highlightthickness=1,
                                highlightbackground="#cbd5e1")
        xs = ttk.Scrollbar(holder, orient="horizontal", command=self.canvas.xview)
        ys = ttk.Scrollbar(holder, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=xs.set, yscrollcommand=ys.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        holder.rowconfigure(0, weight=1)
        holder.columnconfigure(0, weight=1)

    def _listbox(self, parent, title):
        fr = ttk.LabelFrame(parent, text=title)
        fr.pack(side="left", fill="x", expand=True, padx=4)
        lb = tk.Listbox(fr, height=5)
        lb.pack(fill="x", padx=4, pady=4)
        return lb

    def on_roadmap(self):
        if self.student is None:
            messagebox.showwarning("Profile needed", "Save your profile first.")
            self.notebook.select(self.tab_profile)
            return
        chosen = self.career_var.get()
        if not chosen:
            messagebox.showwarning("Career needed", "Choose a target career.")
            return
        try:
            data = self.bridge.roadmap(self.student, self.career_names[chosen])
        except (ValidationError, PrologError) as e:
            messagebox.showerror("Error", str(e))
            return
        self._show_roadmap(chosen, data)
        self._fill_resources(chosen, data["steps"])
        self.notebook.select(self.tab_roadmap)

    def _show_roadmap(self, career_name, d):
        self.road_title.config(
            text=f"Roadmap for {pretty(self.student['name'])}  ->  {career_name}")
        self.progress["value"] = d["percent"]
        self.prog_label.config(
            text=f"{d['done_count']} / {d['total']} required skills covered  ({d['percent']}%)")

        for lb, items in ((self.have_list, d["have"]), (self.missing_list, d["missing"])):
            lb.delete(0, "end")
            for s in items:
                lb.insert("end", pretty(s))

        self.step_tree.delete(*self.step_tree.get_children())
        for s in d["steps"]:
            self.step_tree.insert("", "end", tags=("ready",) if s["ready"] else (), values=(
                s["n"], pretty(s["skill"]),
                ", ".join(pretty(p) for p in s["prereqs"]) or "-",
                ", ".join(pretty(c) for c in s["courses"]) or "-",
                ", ".join(pretty(p) for p in s["projects"]) or "-",
                "Start now" if s["ready"] else "After prerequisites"))
        self._draw_roadmap(d["steps"])

    # ---- visual roadmap: one column per "wave", arrows = prerequisites ----
    def _draw_roadmap(self, steps):
        c = self.canvas
        c.delete("all")
        if not steps:
            c.create_text(20, 20, anchor="nw", font=("Segoe UI", 11, "bold"),
                          text="Nothing left to learn - all required skills are covered!")
            c.configure(scrollregion=(0, 0, 500, 80))
            return

        bw, bh, gap_x, gap_y = 175, 46, 70, 14
        wave = {}
        for s in steps:                       # steps are already in learning order
            before = [wave[p] for p in s["prereqs"] if p in wave]
            wave[s["skill"]] = 1 + max(before) if before else 0

        count, pos = {}, {}
        for s in steps:
            w = wave[s["skill"]]
            k = count.get(w, 0)
            count[w] = k + 1
            pos[s["skill"]] = (20 + w * (bw + gap_x), 20 + k * (bh + gap_y))

        for w in range(max(wave.values()) + 1):          # column titles
            c.create_text(20 + w * (bw + gap_x) + bw / 2, 8, text=f"Stage {w + 1}",
                          font=("Segoe UI", 8, "bold"), fill="#475569")

        for s in steps:                                    # arrows first
            x, y = pos[s["skill"]]
            for p in s["prereqs"]:
                if p in pos:
                    px, py = pos[p]
                    c.create_line(px + bw, py + bh / 2, x, y + bh / 2,
                                  arrow=tk.LAST, fill="#64748b", width=1.5)

        for s in steps:                                    # boxes on top
            x, y = pos[s["skill"]]
            fill, edge = ("#bbf7d0", "#15803d") if s["ready"] else ("#dbeafe", "#1d4ed8")
            c.create_rectangle(x, y, x + bw, y + bh, fill=fill, outline=edge, width=2)
            c.create_text(x + bw / 2, y + bh / 2, width=bw - 10,
                          text=f"{s['n']}. {pretty(s['skill'])}")

        box = c.bbox("all")
        c.configure(scrollregion=(0, 0, box[2] + 20, box[3] + 20))

    # ==================================================================
    #  SCREEN 4 - Courses and suggested projects
    # ==================================================================
    def _build_resources(self):
        f = self.tab_resources
        self.res_title = ttk.Label(f, text="Build a roadmap to see its courses and projects",
                                   style="Title.TLabel")
        self.res_title.pack(anchor="w", padx=10, pady=8)

        self.course_tree = self._table(f, "Courses to take",
                                       (("course", "Course", 330), ("skill", "Teaches skill", 220),
                                        ("status", "Status", 120)))
        self.project_tree = self._table(f, "Suggested projects",
                                        (("project", "Project", 330), ("skill", "Practices skill", 220),
                                         ("status", "Status", 120)))

    def _table(self, parent, title, columns):
        fr = ttk.LabelFrame(parent, text=title)
        fr.pack(fill="both", expand=True, padx=10, pady=6)
        tree = ttk.Treeview(fr, columns=[c[0] for c in columns], show="headings", height=8)
        for cid, text, w in columns:
            tree.heading(cid, text=text)
            tree.column(cid, width=w, anchor="w")
        sb = ttk.Scrollbar(fr, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True, padx=(4, 0), pady=4)
        sb.pack(side="right", fill="y", pady=4)
        tree.tag_configure("done", foreground="#15803d")
        return tree

    def _fill_resources(self, career_name, steps):
        self.res_title.config(text=f"Courses and projects for: {career_name}")
        done_c = set(self.student["courses"])
        done_p = set(self.student["projects"])
        for t in (self.course_tree, self.project_tree):
            t.delete(*t.get_children())
        for s in steps:
            for c in s["courses"]:
                d = c in done_c
                self.course_tree.insert("", "end", tags=("done",) if d else (),
                                        values=(pretty(c), pretty(s["skill"]),
                                                "Completed" if d else "To do"))
            for p in s["projects"]:
                d = p in done_p
                self.project_tree.insert("", "end", tags=("done",) if d else (),
                                         values=(pretty(p), pretty(s["skill"]),
                                                 "Completed" if d else "Suggested"))


def main():
    try:
        bridge = PrologBridge()
        catalog = bridge.catalog()
    except PrologError as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("SWI-Prolog problem", str(e))
        return
    App(bridge, catalog).mainloop()


if __name__ == "__main__":
    main()
