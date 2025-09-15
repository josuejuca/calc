  import tkinter as tk
from tkinter import ttk
import ast
import operator as op

# Avaliador seguro: permite apenas números, + - * / . e parênteses
_ALLOWED_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}

def safe_eval(expr: str) -> float:
    """
    Avalia expressões matemáticas simples com segurança.
    Suporta: +, -, *, /, números, ponto decimal e parênteses.
    """
    def _eval(node):
        if isinstance(node, ast.Num):     # números literais (Python <=3.7)
            return node.n
        if isinstance(node, ast.Constant):  # números literais (3.8+)
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Constante não numérica.")
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPS:
            return _ALLOWED_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPS:
            return _ALLOWED_OPS[type(node.op)](_eval(node.operand))
        if isinstance(node, ast.Expr):
            return _eval(node.value)
        if isinstance(node, ast.Tuple):
            raise ValueError("Expressão inválida.")
        if isinstance(node, ast.Call):
            raise ValueError("Chamadas não permitidas.")
        if isinstance(node, ast.Name):
            raise ValueError("Variáveis não permitidas.")
        if isinstance(node, ast.Subscript):
            raise ValueError("Expressão inválida.")
        if isinstance(node, ast.List) or isinstance(node, ast.Dict) or isinstance(node, ast.Set):
            raise ValueError("Estruturas não permitidas.")
        if isinstance(node, ast.Paren) or isinstance(node, ast.Attribute):
            raise ValueError("Expressão inválida.")
        # Parênteses são tratados pela árvore naturalmente
        raise ValueError("Expressão não suportada.")
    tree = ast.parse(expr, mode="eval")
    return _eval(tree.body)

class CalcApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=12)
        master.title("Calculadora Tk")
        master.minsize(280, 360)
        master.bind("<Escape>", lambda e: master.destroy())

        # Estilos
        style = ttk.Style()
        # Tenta usar um tema nativo agradável
        for candidate in ("clam", "alt", "default", "vista"):
            if candidate in style.theme_names():
                style.theme_use(candidate)
                break

        self.expr_var = tk.StringVar(value="")
        self.display = ttk.Entry(self, textvariable=self.expr_var, justify="right", font=("Consolas", 16))
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew", ipady=8, pady=(0, 8))

        # Layout responsivo
        for i in range(4):
            self.columnconfigure(i, weight=1, uniform="col")
        for r in range(6):
            self.rowconfigure(r, weight=1)

        # Mapa de botões
        buttons = [
            ("C",  1, 0, self.clear),
            ("(",  1, 1, lambda: self.add("(")),
            (")",  1, 2, lambda: self.add(")")),
            ("⌫",  1, 3, self.backspace),

            ("7",  2, 0, lambda: self.add("7")),
            ("8",  2, 1, lambda: self.add("8")),
            ("9",  2, 2, lambda: self.add("9")),
            ("/",  2, 3, lambda: self.add("/")),

            ("4",  3, 0, lambda: self.add("4")),
            ("5",  3, 1, lambda: self.add("5")),
            ("6",  3, 2, lambda: self.add("6")),
            ("*",  3, 3, lambda: self.add("*")),

            ("1",  4, 0, lambda: self.add("1")),
            ("2",  4, 1, lambda: self.add("2")),
            ("3",  4, 2, lambda: self.add("3")),
            ("-",  4, 3, lambda: self.add("-")),

            ("0",  5, 0, lambda: self.add("0")),
            (".",  5, 1, lambda: self.add(".")),
            ("=",  5, 2, self.equals),
            ("+",  5, 3, lambda: self.add("+")),
        ]

        for text, r, c, cmd in buttons:
            b = ttk.Button(self, text=text, command=cmd)
            b.grid(row=r, column=c, sticky="nsew", padx=4, pady=4, ipady=8)

        self.grid(sticky="nsew")
        master.columnconfigure(0, weight=1)
        master.rowconfigure(0, weight=1)

        # Bind de teclado
        master.bind("<Return>", lambda e: self.equals())
        master.bind("<KP_Enter>", lambda e: self.equals())
        master.bind("<BackSpace>", lambda e: self.backspace())
        master.bind("<Delete>", lambda e: self.clear())

        for ch in "0123456789.+-*/()":
            master.bind(ch, self._typed)

        # Foco no display
        self.display.focus_set()

    # Ações
    def add(self, s: str):
        self.expr_var.set(self.expr_var.get() + s)

    def clear(self):
        self.expr_var.set("")

    def backspace(self):
        self.expr_var.set(self.expr_var.get()[:-1])

    def equals(self):
        expr = self.expr_var.get().strip()
        if not expr:
            return
        try:
            result = safe_eval(expr)
            # Remove .0 desnecessário
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.expr_var.set(str(result))
        except Exception:
            self.expr_var.set("Erro")

    # Digitação direta
    def _typed(self, event):
        self.add(event.char)

def main():
    root = tk.Tk()
    CalcApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
