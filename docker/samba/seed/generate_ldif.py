#!/usr/bin/env python3
"""Generate the fake directory for the development/CI Samba AD DC.

Output is an LDIF for ``ldbmodify`` (every record has a changetype).
Everything here is invented: names are drawn from short lists with a fixed
seed, so every run produces the same directory. The layout mimics the
*shape* of the real csedu domain (legacy OUs and groups) plus the new
``OU=Cerbero`` tree, without copying any real data.
"""

from __future__ import annotations

import argparse
import base64
import random
from dataclasses import dataclass, field

SEED = 2026

FIRST_NAMES = [
    "Alessandro", "Anna", "Antonio", "Chiara", "Davide", "Elena", "Federica",
    "Francesco", "Gabriele", "Giulia", "Giuseppe", "Ilaria", "Lorenzo", "Luca",
    "Marco", "Maria", "Martina", "Matteo", "Paola", "Pietro", "Raffaele",
    "Roberta", "Salvatore", "Sara", "Simone", "Sofia", "Teresa", "Vincenzo",
]
LAST_NAMES = [
    "Amato", "Bianchi", "Caputo", "Colombo", "Conte", "D'Amico", "De Luca",
    "Esposito", "Ferrara", "Gallo", "Greco", "Iannone", "Lombardi", "Mancini",
    "Marino", "Napolitano", "Palumbo", "Romano", "Rossi", "Russo", "Santoro",
    "Sorrentino", "Vitale", "Zito",
]

UAC_ENABLED = 512
UAC_DISABLED = 514
GLOBAL_SECURITY = -2147483646
NEVER_EXPIRES = 9223372036854775807


@dataclass
class User:
    sam: str
    ou: str  # RDN path below the base DN, e.g. "OU=studenti"
    given: str
    sn: str
    mail: str | None = None
    description: str | None = None
    title: str | None = None
    department: str | None = None
    enabled: bool = True
    groups: list[str] = field(default_factory=list)

    def dn(self, base: str) -> str:
        return f"CN={escape_rdn(self.given + ' ' + self.sn + ' ' + self.sam)},{self.ou},{base}"


def escape_rdn(value: str) -> str:
    out = value
    for ch in ("\\", ",", "+", '"', "<", ">", ";", "="):
        out = out.replace(ch, "\\" + ch)
    return out


def slug(text: str) -> str:
    return "".join(c for c in text.lower() if c.isalnum())


def b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def attr(name: str, value: str) -> str:
    if value.isascii() and not value.startswith((" ", ":", "<")):
        return f"{name}: {value}"
    return f"{name}:: {b64(value)}"


def unicode_pwd(password: str) -> str:
    raw = f'"{password}"'.encode("utf-16-le")
    return "unicodePwd:: " + base64.b64encode(raw).decode("ascii")


def build(rng: random.Random) -> tuple[list[str], list[User], dict[str, list[str]]]:
    """Return (OU rdn paths, users, legacy group -> member sams)."""
    used: set[str] = set()

    def person(prefix_digits: bool) -> tuple[str, str, str]:
        while True:
            given, sn = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
            sam = f"{given[0].lower()}.{slug(sn)}"
            if prefix_digits:
                sam += str(rng.randint(1, 999))
            if sam not in used and len(sam) <= 20:
                used.add(sam)
                return given, sn, sam

    legacy_ous = [
        "OU=studenti",
        "OU=Matematica",
        "OU=PersonaleDocente",
        "OU=PersonaleTecnico",
        "OU=ViewDesktop",
        "OU=Laboratorio Esame Informatica,OU=ViewDesktop",
        "OU=Laboratorio TOLC,OU=ViewDesktop",
    ]
    cerbero_ous = [
        "OU=Cerbero",
        "OU=Gruppi,OU=Cerbero",
        "OU=Studenti,OU=Cerbero",
        "OU=DI,OU=Studenti,OU=Cerbero",
        "OU=Matematica,OU=Studenti,OU=Cerbero",
        "OU=Erasmus,OU=Studenti,OU=Cerbero",
        "OU=AltriCorsi,OU=Studenti,OU=Cerbero",
        "OU=Docenti,OU=Cerbero",
        "OU=Dottorandi,OU=Cerbero",
        "OU=Assegnisti,OU=Cerbero",
        "OU=Ricercatori,OU=Cerbero",
        "OU=DI,OU=Ricercatori,OU=Cerbero",
        "OU=Esterni,OU=Ricercatori,OU=Cerbero",
        "OU=PersonaleTecnico,OU=Cerbero",
        "OU=Ospiti,OU=Cerbero",
        "OU=Temporanei,OU=Cerbero",
        "OU=Laboratori,OU=Cerbero",
        "OU=Esame,OU=Laboratori,OU=Cerbero",
        "OU=TOLC,OU=Laboratori,OU=Cerbero",
        "OU=Servizio,OU=Cerbero",
        "OU=DaClassificare,OU=Cerbero",
        "OU=Cessati,OU=Cerbero",
    ]

    users: list[User] = []
    years = ["2019/2020", "2020/2021", "2021/2022", "2022/2023", "2023/2024", "2024/2025"]
    cohorts = ["", "", "", " NF", " FS", " FIS", " MAT", " DISA-MIS", " FCINF"]

    # Legacy students: ~70% enabled, descriptions with academic year and cohort codes.
    for _ in range(200):
        g, s, sam = person(prefix_digits=True)
        desc = rng.choice(years) + rng.choice(cohorts)
        users.append(User(sam, "OU=studenti", g, s, f"{sam}@studenti.unisa.it", desc,
                          department=f"X{rng.randint(10000, 99999)}",
                          enabled=rng.random() < 0.7, groups=["studenti"]))
    users[0].description = "erasmus"
    users[1].description = "Dottoranda"
    users[2].description = "Ripristino"

    # Legacy Matematica: mostly "dc20", a third in no category group.
    for i in range(17):
        g, s, sam = person(prefix_digits=True)
        users.append(User(sam, "OU=Matematica", g, s, f"{sam}@studenti.unisa.it",
                          "matematica" if i < 1 else "dc20",
                          groups=["studenti"] if i % 3 else []))

    # Legacy teaching staff: mixed descriptions, some empty.
    docente_desc = ["Docente", "Docente DI", "dottorando", "Dottoranda", "ricercatore",
                    "Ricercatore esterno con referente", "Ospite (referente: prof. Rossi)",
                    "Assegnista", "Utente Server GPU", None, None, None, "Docente", "Docente DI"]
    for i, desc in enumerate(docente_desc):
        g, s, sam = person(prefix_digits=False)
        groups = ["docente"] + (["prof"] if i % 2 == 0 else [])
        users.append(User(sam, "OU=PersonaleDocente", g, s, f"{sam}@unisa.it", desc,
                          title="Docente", department="Docente", enabled=i != 9, groups=groups))

    # Legacy technical staff: one of them is a domain admin and must never be touched.
    for i in range(3):
        g, s, sam = person(prefix_digits=False)
        users.append(User(sam, "OU=PersonaleTecnico", g, s, f"{sam}@unisa.it",
                          title="Staff", department="Staff", groups=["staff", "active"]))
    users.append(User("admin.tecnico", "OU=PersonaleTecnico", "Admin", "Tecnico", None,
                      "Privileged account: Cerbero must never manage it",
                      groups=["staff", "Domain Admins"]))

    # Exam pool userNNN (note the upper-case USER107) and TOLC pool.
    for n in range(101, 116):
        sam = "USER107" if n == 107 else f"user{n}"
        users.append(User(sam, "OU=Laboratorio Esame Informatica,OU=ViewDesktop", "Esame", str(n),
                          groups=["esame_group"]))
    for n in range(1, 6):
        users.append(User(f"tolc{n:02d}", "OU=Laboratorio TOLC,OU=ViewDesktop", "TOLC", f"{n:02d}",
                          groups=["tolc_group"]))

    # Stray accounts in the default container.
    for i in range(3):
        g, s, sam = person(prefix_digits=False)
        users.append(User(sam, "CN=Users", g, s, None, "latex" if i == 0 else None,
                          enabled=i == 0, groups=["VDI User"] if i else []))

    # Demo accounts already in the new tree, one per Cerbero role.
    demo = [
        ("studente.demo", "OU=DI,OU=Studenti,OU=Cerbero", "Studente", "Demo", "studenti.unisa.it", ["GG-Studenti-DI"]),
        ("docente.demo", "OU=Docenti,OU=Cerbero", "Docente", "Demo", "unisa.it", ["GG-Docenti"]),
        ("operatore.demo", "OU=PersonaleTecnico,OU=Cerbero", "Operatore", "Demo", "unisa.it", ["GG-PersonaleTecnico"]),
        ("admin.demo", "OU=PersonaleTecnico,OU=Cerbero", "Amministratore", "Demo", "unisa.it",
         ["GG-PersonaleTecnico", "GG-Cerbero-Admin"]),
    ]
    for sam, ou, g, s, dom, groups in demo:
        users.append(User(sam, ou, g, s, f"{sam}@{dom}", "Demo account (fake)", groups=groups))

    # Resource groups, deliberately inconsistent: one hpc member lacks render.
    teachers = [u for u in users if u.ou == "OU=PersonaleDocente"]
    for u in teachers[:4]:
        u.groups += ["hpc", "video"] + (["render"] if u is not teachers[0] else [])
    for u in teachers[4:6]:
        u.groups += ["render", "video"]
    for u in teachers[6:8]:
        u.groups += ["amministratori-iot"]
    teachers[8].groups.append("hack_group")

    legacy_groups = ["studenti", "docente", "prof", "staff", "esame_group", "tolc_group", "hpc",
                     "render", "video", "hack_group", "amministratori-iot", "linux", "active",
                     "view-users", "Utilities", "VDI User", "kasm.users", "progweb16"]
    members: dict[str, list[str]] = {name: [] for name in legacy_groups}
    for u in users:
        for name in u.groups:
            members.setdefault(name, []).append(u.sam)

    return legacy_ous + cerbero_ous, users, members


SHADOW_GROUPS = {
    "GG-Studenti": "OU=Studenti", "GG-Studenti-DI": "OU=DI,OU=Studenti",
    "GG-Studenti-MAT": "OU=Matematica,OU=Studenti", "GG-Studenti-Erasmus": "OU=Erasmus,OU=Studenti",
    "GG-Studenti-Altri": "OU=AltriCorsi,OU=Studenti", "GG-Docenti": "OU=Docenti",
    "GG-Dottorandi": "OU=Dottorandi", "GG-Assegnisti": "OU=Assegnisti",
    "GG-Ricercatori-DI": "OU=DI,OU=Ricercatori", "GG-Ricercatori-Esterni": "OU=Esterni,OU=Ricercatori",
    "GG-PersonaleTecnico": "OU=PersonaleTecnico", "GG-Ospiti": "OU=Ospiti",
    "GG-Temporanei": "OU=Temporanei", "GG-Servizio": "OU=Servizio",
}
NESTED = {
    "GG-Studenti": ["GG-Studenti-DI", "GG-Studenti-MAT", "GG-Studenti-Erasmus", "GG-Studenti-Altri"],
    "GG-Ricercatori": ["GG-Ricercatori-DI", "GG-Ricercatori-Esterni"],
    "GG-Ricerca": ["GG-Docenti", "GG-Assegnisti", "GG-Ricercatori", "GG-Dottorandi"],
    "GG-Didattica": ["GG-Studenti", "GG-Docenti"],
    "GG-Cerbero-Admin": [],
}
BUILTIN = {"Domain Admins"}


def render(base: str, password: str) -> str:
    rng = random.Random(SEED)
    ous, users, members = build(rng)
    by_sam = {u.sam: u for u in users}
    out: list[str] = []

    def rec(lines: list[str]) -> None:
        out.append("\n".join(lines) + "\n")

    for ou in ous:
        name = ou.split(",")[0].split("=", 1)[1]
        rec([f"dn: {ou},{base}", "changetype: add", "objectClass: organizationalUnit", attr("ou", name)])

    for u in users:
        lines = [
            attr("dn", u.dn(base)), "changetype: add", "objectClass: user",
            f"sAMAccountName: {u.sam}", f"userPrincipalName: {u.sam}@{base_to_realm(base)}",
            attr("givenName", u.given), attr("sn", u.sn), attr("displayName", f"{u.given} {u.sn}"),
            unicode_pwd(password), f"userAccountControl: {UAC_ENABLED if u.enabled else UAC_DISABLED}",
        ]
        for key, value in (("mail", u.mail), ("description", u.description), ("title", u.title),
                           ("department", u.department)):
            if value:
                lines.append(attr(key, value))
        rec(lines)

    def group_dn(name: str) -> str:
        if name in members and name not in SHADOW_GROUPS and name not in NESTED:
            return f"CN={name},CN=Users,{base}"
        return f"CN={name},OU=Gruppi,OU=Cerbero,{base}"

    for name, sams in members.items():
        if name in BUILTIN or name.startswith("GG-"):
            continue
        lines = [f"dn: {group_dn(name)}", "changetype: add", "objectClass: group",
                 f"sAMAccountName: {name}", f"groupType: {GLOBAL_SECURITY}"]
        lines += [attr("member", by_sam[s].dn(base)) for s in sams]
        rec(lines)

    # Shadow groups and the cross-cutting groups (members added below).
    for name in list(SHADOW_GROUPS) + ["GG-Ricercatori", "GG-Ricerca", "GG-Didattica", "GG-Cerbero-Admin"]:
        lines = [f"dn: CN={name},OU=Gruppi,OU=Cerbero,{base}", "changetype: add", "objectClass: group",
                 f"sAMAccountName: {name}", f"groupType: {GLOBAL_SECURITY}"]
        if name in SHADOW_GROUPS:
            lines.append(f"description: Shadow group of {SHADOW_GROUPS[name]},OU=Cerbero")
        lines += [attr("member", by_sam[s].dn(base)) for s in members.get(name, [])]
        rec(lines)

    # Nesting is added once every group exists.
    for name, children in NESTED.items():
        if children:
            rec([f"dn: CN={name},OU=Gruppi,OU=Cerbero,{base}", "changetype: modify", "add: member",
                 *[f"member: CN={c},OU=Gruppi,OU=Cerbero,{base}" for c in children], "-"])

    # Legacy groups keep containing the new shadow groups (decision 10 of the spec).
    for legacy, shadow in (("studenti", "GG-Studenti"), ("docente", "GG-Docenti"),
                           ("staff", "GG-PersonaleTecnico")):
        rec([f"dn: {group_dn(legacy)}", "changetype: modify", "add: member",
             f"member: CN={shadow},OU=Gruppi,OU=Cerbero,{base}", "-"])

    for name in BUILTIN:
        sams = members.get(name, [])
        if sams:
            rec([f"dn: CN={name},CN=Users,{base}", "changetype: modify", "add: member",
                 *[attr("member", by_sam[s].dn(base)) for s in sams], "-"])

    return "\n".join(out)


def base_to_realm(base: str) -> str:
    return ".".join(part.split("=", 1)[1] for part in base.split(","))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dn", required=True)
    parser.add_argument("--password", required=True, help="password for every fake account")
    args = parser.parse_args()
    print(render(args.base_dn, args.password))


if __name__ == "__main__":
    main()
