class Symbol:
    def __init__(self, name, type_):
        self.name = name
        self.type = type_
    def __repr__(self):
        return f"<Symbol name={self.name} type={self.type}>"

class TabelaSimbolos:
    def __init__(self):
        self.scopes = []

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        if not self.scopes:
            raise Exception("Erro semântico: tentativa de remover escopo inexistente")
        self.scopes.pop()

    def declare(self, name, type_):
        if not self.scopes:
            raise Exception("Erro semântico: nenhum escopo ativo")

        if name in self.scopes[-1]:
            raise Exception(f"Erro semântico: '{name}' já declarado neste escopo")

        simbolo = Symbol(name, type_)
        self.scopes[-1][name] = simbolo
        return simbolo

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None