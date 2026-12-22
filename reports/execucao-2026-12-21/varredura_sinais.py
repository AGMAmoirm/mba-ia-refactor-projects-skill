"""Varredura dos sinais do catalogo.md da skill refactor-arch. Uso: python3 varredura_sinais.py <diretorio-do-projeto>

Apenas localiza candidatos; cada candidato e confirmado pela leitura do trecho antes de virar finding.
"""
import pathlib
import re
import sys

SIGNALS = [
    ("AP-01 segredo literal",
     r"""(secret|_key|key\b|token|password|passwd|pass\b|pwd|senha|credential)\w*["'\]]*\s*[:=]\s*["'][^"']{3,}["']|pk_live_|sk_live_|set_password\(\s*["']|\(\s*["'][^"']+["']\s*,\s*["'][^"']+@[^"']+["']\s*,\s*["'][^"']+["']"""),
    ("AP-02 SQL concatenado",
     r"""(SELECT|INSERT|UPDATE|DELETE|WHERE|VALUES|SET)[^"']*["']\s*\+|^\s*["'],?\s*\w+\s*=\s*["']\s*\+|query\s*\+=|LIKE\s*'%["']\s*\+|\+\s*str\(\w+(\[["']\w+["']\])?\)\s*\+?\s*\)?$"""),
    ("AP-04 campo sensivel em serializacao/log/health",
     r"""["'](password|senha|secret_key|pass|db_path|debug)["']\s*:|console\.log\(.*\$\{(cc|card|config\.\w*Key)\}|print\(.*(email|senha)"""),
    ("AP-05 hash fraco / senha em texto",
     r"""md5|sha1\(|badCrypto|base64|senha\s*=\s*'["']\s*\+|\|\|\s*["']\d+["']"""),
    ("AP-06 endpoint admin/execucao arbitraria",
     r"""/admin|reset-db|execute\(query\)"""),
    ("AP-08 dependencia concreta instanciada internamente",
     r"""new sqlite3\.Database|sqlite3\.connect\(|smtplib\.SMTP\(|new AppManager"""),
    ("AP-09 estado global",
     r"""^\s*global\s|^let\s|^\w+\s*=\s*None\s*$|check_same_thread=False|globalCache"""),
    ("AP-10 escritas dependentes (commit/callback)",
     r"""\.commit\(\)|db\.run\("INSERT INTO (enrollments|payments|audit_logs)"""),
    ("AP-11 debug/config insegura",
     r"""debug\s*=\s*True|["']DEBUG["']\]\s*=\s*True|CORS\(app\)|["']debug["']\s*:\s*True"""),
    ("AP-12 consulta em laco",
     r"""cursor[23]\.execute|\.query\.get\(|filter_by\(\w+=\w\.id\)|len\(\w\.tasks\)|this\.db\.(get|all)\(["']SELECT .* WHERE \w+_id = \?|\.forEach\("""),
    ("AP-14 captura ampla / erro ignorado / str(e) ao cliente",
     r"""except\s*:|except Exception|\(err\)\s*=>\s*\{\s*$|str\(e\)"""),
    ("AP-16 APIs deprecated",
     r"""utcnow|\.query\.get\(|new Buffer\(|url\.parse|before_first_request|res\.send\(\d|\.query\.get_or_404"""),
    ("AP-18 magic numbers",
     r""">\s*200\b|<\s*3\b|>=\s*1 and|<=\s*5\b|<\s*1 or|>\s*5\b|\b10000\b|\b5000\b|\b1000\b|\*\s*0\.\d+|startsWith\(["']4["']\)|<\s*4\b|<=\s*2\b"""),
    ("AP-19 nomes opacos",
     r"""\blet (u|e|p|cc|cid)\b|const self\b|\bcursor[23]\b|\bp[1-5]\s*=|\bdef \w+\(id\b"""),
    ("AP-20 print/console.log",
     r"""^\s*print\(|console\.log\("""),
    ("AP-21 imports possivelmente mortos",
     r"""^import \w+\s*,|^import (os|sys|json|math|hashlib|time)\s*$|totalRevenue"""),
]

SECRET_RX = re.compile(SIGNALS[0][1], re.IGNORECASE)
QUOTED = re.compile(r"""([=:,(]\s*)(["'])[^"']{3,}\2""")


def mask(line):
    # Segredos: mostra so a localizacao e o nome; valores literais viram "***".
    return QUOTED.sub(r"\1\2***\2", line) if SECRET_RX.search(line) else line


EXCLUDE = {"node_modules", ".claude", ".agents", "__pycache__", ".git"}


def main(root):
    base = pathlib.Path(root)
    files = sorted(
        p for p in base.rglob("*")
        if p.is_file() and p.suffix in {".py", ".js", ".ts"} and not EXCLUDE & set(p.relative_to(base).parts)
    )
    print(f"# scan {base.name}: {len(files)} arquivos")
    for name, pattern in SIGNALS:
        rx = re.compile(pattern, re.IGNORECASE)
        print(f"\n== {name}")
        hits = 0
        for f in files:
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if rx.search(line):
                    hits += 1
                    print(f"{f.relative_to(base).as_posix()}:{n}: {mask(line.strip())[:160]}")
        if not hits:
            print("(sem ocorrencias)")


if __name__ == "__main__":
    main(sys.argv[1])
