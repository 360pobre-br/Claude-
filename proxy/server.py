#!/usr/bin/env python3
"""Proxy local: o Xbox 360 fala HTTP simples aqui; este programa fala HTTPS com a API do Claude.

  export ANTHROPIC_API_KEY=...      (chave da API; nunca coloque no Xbox nem no GitHub)
  export XBOX_TOKEN=uma-senha       (a mesma do config.txt)
  python3 server.py                 (ou: python3 server.py --demo, sem chave)

Use somente na sua rede de casa. Nao exponha a porta na internet.
"""
import hmac, json, os, sys, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEMO = "--demo" in sys.argv
KEY = os.environ.get("ANTHROPIC_API_KEY", "")
TOKEN = os.environ.get("XBOX_TOKEN", "")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
PORT = int(os.environ.get("PORT", "8360"))
SYSTEM = ("Voce e o Claude, respondendo numa TV por um cliente nao oficial de Xbox 360. "
          "Responda em portugues (ou no idioma do usuario), de forma curta, em texto puro, "
          "sem markdown e sem emojis.")
SUBS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                      "–": "-", "—": "-", "…": "...", "•": "-"})


def parse(body):
    msgs, i = [], 0
    while i < len(body):
        nl = body.index(b"\n", i)
        role, size = body[i:nl].split()
        size = int(size)
        if role not in (b"U", b"A") or size < 0 or nl + 1 + size > len(body):
            raise ValueError("formato")
        msgs.append({"role": "user" if role == b"U" else "assistant",
                     "content": body[nl + 1:nl + 1 + size].decode("latin-1")})
        i = nl + 2 + size
    if not msgs:
        raise ValueError("vazio")
    return msgs


def ask(msgs):
    if DEMO:
        return "Modo demo. Você disse: " + msgs[-1]["content"]
    data = json.dumps({"model": MODEL, "max_tokens": 1024, "system": SYSTEM, "messages": msgs}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=data, headers={
        "x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=75) as r:
        res = json.load(r)
    text = "".join(b.get("text", "") for b in res.get("content", []) if b.get("type") == "text")
    return text or "O Claude nao enviou texto para esta mensagem."


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def reply(self, code, text):
        data = text.translate(SUBS).encode("latin-1", "ignore")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=iso-8859-1")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/chat":
            return self.reply(404, "Rota inexistente.")
        if not hmac.compare_digest(self.headers.get("X-Token", "").encode(), TOKEN.encode()):
            return self.reply(401, "Token errado. Confira o config.txt.")
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 200000:
                raise ValueError("tamanho")
            msgs = parse(self.rfile.read(n))
        except ValueError:
            return self.reply(400, "Pedido invalido.")
        try:
            self.reply(200, ask(msgs))
        except urllib.error.HTTPError as e:
            print("API:", e.code, e.read()[:500])
            self.reply(502, "A API recusou o pedido (erro %d). Veja o proxy." % e.code)
        except OSError as e:
            print("Rede:", e)
            self.reply(502, "O proxy nao conseguiu falar com a API.")


if __name__ == "__main__":
    if not TOKEN:
        sys.exit("Defina XBOX_TOKEN (uma senha sua).")
    if not DEMO and not KEY:
        sys.exit("Defina ANTHROPIC_API_KEY ou use --demo.")
    print("Proxy na porta %d%s" % (PORT, " (demo)" if DEMO else ""))
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
