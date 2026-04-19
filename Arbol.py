import tkinter as tk


class Nodo:
    def __init__(self, valor, izquierdo=None, derecho=None):
        self.valor = valor
        self.izquierdo = izquierdo
        self.derecho = derecho
        self.x = 0
        self.y = 0


def tokenizar(expresion):
    tokens = []
    i = 0

    while i < len(expresion):
        c = expresion[i]

        if c.isspace():
            i += 1
            continue

        if c.isdigit() or c == '.':
            numero = []
            while i < len(expresion) and (expresion[i].isdigit() or expresion[i] == '.'):
                numero.append(expresion[i])
                i += 1
            tokens.append(''.join(numero))
            continue

        if c in "+-*/()":
            tokens.append(c)
            i += 1
            continue

        raise ValueError(f"Carácter no permitido: {c}")

    return tokens


class Parser:
    def __init__(self, expresion):
        self.tokens = tokenizar(expresion)
        self.pos = 0

    def parse(self):
        if not self.tokens:
            raise ValueError("La expresión está vacía.")

        nodo = self.parse_expression()

        if self.pos != len(self.tokens):
            raise ValueError(f"Expresión no válida. Token inesperado: {self.tokens[self.pos]}")

        return nodo

    def parse_expression(self):
        izquierdo = self.parse_term()

        while self.pos < len(self.tokens) and self.tokens[self.pos] in ('+', '-'):
            op = self.tokens[self.pos]
            self.pos += 1
            derecho = self.parse_term()
            izquierdo = Nodo(op, izquierdo, derecho)

        return izquierdo

    def parse_term(self):
        izquierdo = self.parse_factor()

        while self.pos < len(self.tokens) and self.tokens[self.pos] in ('*', '/'):
            op = self.tokens[self.pos]
            self.pos += 1
            derecho = self.parse_factor()
            izquierdo = Nodo(op, izquierdo, derecho)

        return izquierdo

    def parse_factor(self):
        if self.pos >= len(self.tokens):
            raise ValueError("Expresión incompleta.")

        token = self.tokens[self.pos]

        if token == '(':
            self.pos += 1
            nodo = self.parse_expression()

            if self.pos >= len(self.tokens) or self.tokens[self.pos] != ')':
                raise ValueError("Paréntesis desbalanceados.")

            self.pos += 1
            return nodo

        if token == '-':
            self.pos += 1
            factor = self.parse_factor()
            return Nodo('-', Nodo('0'), factor)

        try:
            float(token)
            self.pos += 1
            return Nodo(token)
        except ValueError:
            raise ValueError(f"Token no válido: {token}")


def evaluar(nodo):
    if nodo is None:
        raise ValueError("Nodo nulo.")

    if nodo.izquierdo is None and nodo.derecho is None:
        return float(nodo.valor)

    izq = evaluar(nodo.izquierdo)
    der = evaluar(nodo.derecho)

    if nodo.valor == '+':
        return izq + der
    if nodo.valor == '-':
        return izq - der
    if nodo.valor == '*':
        return izq * der
    if nodo.valor == '/':
        return izq / der

    raise ValueError(f"Operador no válido: {nodo.valor}")


def contar_hojas(nodo):
    if nodo is None:
        return 0
    if nodo.izquierdo is None and nodo.derecho is None:
        return 1
    return contar_hojas(nodo.izquierdo) + contar_hojas(nodo.derecho)


def altura(nodo):
    if nodo is None:
        return 0
    return 1 + max(altura(nodo.izquierdo), altura(nodo.derecho))


def asignar_posiciones(nodo, nivel, estado, separacion_hojas, separacion_vertical):
    if nodo is None:
        return

    if nodo.izquierdo is None and nodo.derecho is None:
        nodo.x = estado["hoja"] * separacion_hojas
        nodo.y = nivel * separacion_vertical
        estado["hoja"] += 1
        return

    asignar_posiciones(nodo.izquierdo, nivel + 1, estado, separacion_hojas, separacion_vertical)
    asignar_posiciones(nodo.derecho, nivel + 1, estado, separacion_hojas, separacion_vertical)

    nodo.y = nivel * separacion_vertical

    if nodo.izquierdo and nodo.derecho:
        nodo.x = (nodo.izquierdo.x + nodo.derecho.x) / 2
    elif nodo.izquierdo:
        nodo.x = nodo.izquierdo.x
    elif nodo.derecho:
        nodo.x = nodo.derecho.x


def obtener_min_x(nodo):
    if nodo is None:
        return float('inf')
    return min(nodo.x, obtener_min_x(nodo.izquierdo), obtener_min_x(nodo.derecho))


def obtener_max_x(nodo):
    if nodo is None:
        return float('-inf')
    return max(nodo.x, obtener_max_x(nodo.izquierdo), obtener_max_x(nodo.derecho))


def obtener_max_y(nodo):
    if nodo is None:
        return float('-inf')
    return max(nodo.y, obtener_max_y(nodo.izquierdo), obtener_max_y(nodo.derecho))


def desplazar(nodo, dx, dy):
    if nodo is None:
        return
    nodo.x += dx
    nodo.y += dy
    desplazar(nodo.izquierdo, dx, dy)
    desplazar(nodo.derecho, dx, dy)


def dibujar_arbol(canvas, nodo, radio=28):
    if nodo is None:
        return

    if nodo.izquierdo is not None:
        canvas.create_line(nodo.x, nodo.y, nodo.izquierdo.x, nodo.izquierdo.y, width=2, fill="gray40")
        dibujar_arbol(canvas, nodo.izquierdo, radio)

    if nodo.derecho is not None:
        canvas.create_line(nodo.x, nodo.y, nodo.derecho.x, nodo.derecho.y, width=2, fill="gray40")
        dibujar_arbol(canvas, nodo.derecho, radio)

    canvas.create_oval(
        nodo.x - radio, nodo.y - radio,
        nodo.x + radio, nodo.y + radio,
        outline="gray40", width=2, fill="white"
    )

    canvas.create_text(
        nodo.x, nodo.y,
        text=nodo.valor,
        font=("Arial", 16, "bold"),
        fill="black"
    )


def mostrar_arbol(expresion):
    parser = Parser(expresion)
    raiz = parser.parse()
    resultado = evaluar(raiz)

    hojas = contar_hojas(raiz)
    h = altura(raiz)

    separacion_hojas = 110
    separacion_vertical = 120
    margen_x = 80
    margen_y = 100

    estado = {"hoja": 0}
    asignar_posiciones(raiz, 0, estado, separacion_hojas, separacion_vertical)

    min_x = obtener_min_x(raiz)
    max_x = obtener_max_x(raiz)
    max_y = obtener_max_y(raiz)

    desplazar(raiz, margen_x - min_x + 40, margen_y)

    max_x = obtener_max_x(raiz)
    max_y = obtener_max_y(raiz)

    ancho = max(700, int(max_x + margen_x + 50))
    alto = max(500, int(max_y + margen_y + 80))

    ventana = tk.Tk()
    ventana.title("Árbol de Expresión")

    titulo = tk.Label(
        ventana,
        text=f"Expresión: {expresion}    Resultado: {resultado:g}",
        font=("Arial", 14, "bold"),
        pady=10
    )
    titulo.pack()

    canvas = tk.Canvas(ventana, width=ancho, height=alto, bg="white")
    canvas.pack()

    dibujar_arbol(canvas, raiz)

    ventana.mainloop()


if __name__ == "__main__":
    expresion = input("Ingrese una expresión aritmética: ")
    mostrar_arbol(expresion)