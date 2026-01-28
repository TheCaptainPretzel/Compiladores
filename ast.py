from semantico.tabela_simbolos import TabelaSimbolos
from semantico.tipos import *
class ASTNode:
    def __init__(self):
        self.type = None
class Program(ASTNode):
    def __init__(self, instructions):
        super().__init__()
        self.instructions = instructions

class Num(ASTNode):
    def __init__(self, value, type_):
        super().__init__()
        self.value = value
        self.type = type_

class Var(ASTNode):
    def __init__(self, name, simbolo):
        super().__init__()
        self.name = name
        self.type = simbolo.type

class BinOp(ASTNode):
    def __init__(self, op, left, right,type):
        super().__init__()
        self.op = op
        self.left = left
        self.right = right
        self.type = type or left.type

    def infer_type(self):
        # usa sua função tipos_compativeis
        return tipos_compativeis(self.left.type, self.right.type)
class Block(ASTNode):
    def __init__(self, instructions):
        super().__init__()
        self.instructions = instructions
class Assignment(ASTNode):
    def __init__(self, name, expr):
        super().__init__()
        self.name = name
        self.expr = expr
        self.type = expr.type
class If(ASTNode):
    def __init__(self, condition, then_block, else_block=None):
        super().__init__()
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block
        self.type = None
class While(ASTNode):
    def __init__(self, condition, block):
        super().__init__()
        self.condition = condition
        self.block = block
class For(ASTNode):
    def __init__(self, init, condition, increment, block):
        super().__init__()
        self.init = init
        self.condition = condition
        self.increment = increment
        self.block = block
class UnaryOp(ASTNode):
    def __init__(self, op, expr):
        super().__init__()
        self.op = op
        self.expr = expr
        self.type = BOOL
class Bool(ASTNode):
    def __init__(self, value=True):
        super().__init__()
        self.value = value
        self.type = BOOL
class VarDecl(ASTNode):
    def __init__(self, name, var_type, init_expr=None):
        super().__init__()
        self.name = name
        self.var_type = var_type
        self.init_expr = init_expr
        self.type = var_type
class Input(ASTNode):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.type = None
class Output(ASTNode):
    def __init__(self, params):
        super().__init__()
        self.params = params  # lista de ASTNode
class IntLiteral(ASTNode):
    def __init__(self, value: int):
        super().__init__()
        self.value = value
        self.type = INT
class FloatLiteral(ASTNode):
    def __init__(self, value: float):
        super().__init__()
        self.value = value
        self.type = FLOAT
class BoolLiteral(ASTNode):
    def __init__(self, value: bool):
        super().__init__()
        self.value = value
        self.type = BOOL
class StringLiteral(ASTNode):
    def __init__(self, value: str):
        super().__init__()
        self.value = value
        self.type = None  # não participa do sistema de tipos