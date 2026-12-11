#!/usr/bin/env python3
"""Base de conhecimento local: SQLite FTS5, sem dependências externas."""
import argparse
import re
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

DB = Path(__file__).resolve().parents[4] / "data" / "conhecimento.db"
EXT = {".pdf", ".md", ".txt", ".rst", ".csv", ".json", ".py", ".js", ".ts", ".html", ".sql", ".yml", ".yaml", ".log"}
MAX_CHARS = 1200


def conectar():
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS fontes (
            id INTEGER PRIMARY KEY, nome TEXT UNIQUE NOT NULL, tag TEXT, indexada_em TEXT NOT NULL);
        CREATE VIRTUAL TABLE IF NOT EXISTS trechos USING fts5(
            texto, fonte_id UNINDEXED, n UNINDEXED, tokenize='unicode61 remove_diacritics 2');
        """
    )
    return con


def dividir(texto):
    """Quebra por parágrafos, agrupando até ~MAX_CHARS."""
    partes, atual = [], ""
    for par in re.split(r"\n\s*\n", texto):
        par = par.strip()
        if not par:
            continue
        while len(par) > MAX_CHARS:  # parágrafo gigante
            partes_corte = par[:MAX_CHARS]
            corte = max(partes_corte.rfind(". "), partes_corte.rfind("\n"), MAX_CHARS // 2)
            if atual:
                partes.append(atual)
                atual = ""
            partes.append(par[:corte + 1].strip())
            par = par[corte + 1:].strip()
        if atual and len(atual) + len(par) > MAX_CHARS:
            partes.append(atual)
            atual = par
        else:
            atual = f"{atual}\n\n{par}" if atual else par
    if atual:
        partes.append(atual)
    return partes


def paginas_pdf(f):
    """Texto de cada página. Usa pdftotext (poppler) ou, se faltar, o pacote pypdf."""
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True)
        if r.returncode != 0:
            raise OSError(r.stderr.decode(errors="replace").strip() or "pdftotext falhou")
        return r.stdout.decode("utf-8", errors="replace").split("\f")
    try:
        from pypdf import PdfReader
    except ImportError:
        raise OSError("para PDF instale poppler (pdftotext) ou rode: pip install pypdf")
    return [pg.extract_text() or "" for pg in PdfReader(str(f)).pages]


def texto_pdf(f):
    """Junta as páginas marcando cada trecho com [p. N]; devolve lista de trechos."""
    trechos = []
    for i, pg in enumerate(paginas_pdf(f), 1):
        trechos += [f"[p. {i}] {t}" for t in dividir(pg)]
    if not trechos:
        raise OSError("sem texto extraível (PDF escaneado? faça OCR antes, ex.: ocrmypdf)")
    return trechos


def indexar(con, nome, texto, tag):
    remover(con, nome, silencioso=True)
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    fid = con.execute("INSERT INTO fontes (nome, tag, indexada_em) VALUES (?,?,?)", (nome, tag, agora)).lastrowid
    trechos = texto if isinstance(texto, list) else dividir(texto)
    con.executemany("INSERT INTO trechos (texto, fonte_id, n) VALUES (?,?,?)",
                    [(t, fid, i) for i, t in enumerate(trechos, 1)])
    con.commit()
    print(f"{nome}: {len(trechos)} trechos indexados.")


def remover(con, nome, silencioso=False):
    row = con.execute("SELECT id FROM fontes WHERE nome=?", (nome,)).fetchone()
    if not row:
        if not silencioso:
            print(f"Fonte não encontrada: {nome}")
        return
    con.execute("DELETE FROM trechos WHERE fonte_id=?", (row[0],))
    con.execute("DELETE FROM fontes WHERE id=?", (row[0],))
    con.commit()
    if not silencioso:
        print(f"Removida: {nome}")


def arquivos(caminho):
    p = Path(caminho)
    if p.is_dir():
        return sorted(f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in EXT and not any(x.startswith(".") for x in f.parts))
    return [p]


def consulta_fts(termos):
    """Cada palavra vira termo (aspas); termos terminando em * viram prefixo."""
    out = []
    for w in re.findall(r"[\w*]+", termos):
        pref = w.endswith("*")
        w = w.strip("*")
        if w:
            out.append(f'"{w}"*' if pref else f'"{w}"')
    return " OR ".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("caminhos", nargs="+"); a.add_argument("--tag")
    t = sub.add_parser("add-texto"); t.add_argument("titulo"); t.add_argument("texto"); t.add_argument("--tag")
    s = sub.add_parser("search"); s.add_argument("termos"); s.add_argument("--tag"); s.add_argument("--limit", type=int, default=5)
    sub.add_parser("list")
    r = sub.add_parser("remove"); r.add_argument("nome")
    args = p.parse_args()
    con = conectar()

    if args.cmd == "add":
        for c in args.caminhos:
            if not Path(c).exists():
                print(f"Não existe: {c}", file=sys.stderr); continue
            for f in arquivos(c):
                try:
                    conteudo = texto_pdf(f) if f.suffix.lower() == ".pdf" else f.read_text(encoding="utf-8")
                    indexar(con, str(f), conteudo, args.tag)
                except (UnicodeDecodeError, OSError) as e:
                    print(f"Ignorado {f}: {e}", file=sys.stderr)
    elif args.cmd == "add-texto":
        indexar(con, args.titulo, args.texto, args.tag)
    elif args.cmd == "list":
        rows = con.execute("SELECT f.nome, f.tag, f.indexada_em, COUNT(t.rowid) FROM fontes f "
                           "LEFT JOIN trechos t ON t.fonte_id=f.id GROUP BY f.id ORDER BY f.nome").fetchall()
        if not rows: print("Base vazia.")
        for nome, tag, dt, n in rows:
            print(f"{nome}{f' ({tag})' if tag else ''} — {n} trechos, indexada em {dt}")
    elif args.cmd == "remove":
        remover(con, args.nome)
    else:
        q = consulta_fts(args.termos)
        if not q:
            print("Busca vazia."); return
        sql = ("SELECT f.nome, t.n, snippet(trechos, 0, '«', '»', '…', 40) FROM trechos t "
               "JOIN fontes f ON f.id=t.fonte_id WHERE trechos MATCH ?")
        params = [q]
        if args.tag:
            sql += " AND f.tag=?"; params.append(args.tag)
        sql += " ORDER BY bm25(trechos) LIMIT ?"; params.append(args.limit)
        rows = con.execute(sql, params).fetchall()
        if not rows: print("Nada encontrado.")
        for nome, n, trecho in rows:
            print(f"[{nome}#{n}] {trecho}\n")


if __name__ == "__main__":
    main()
