from semantico.tabela_simbolos import TabelaSimbolos
from semantico.tipos import tipos_compativeis, BOOL
from semantico.ast import (
    Program, Block,
    VarDecl, Assignment,
    Num, Bool, Var,
    BinOp, UnaryOp,
    If, While, For,
    Input, Output
)

class SemanticVisitor:
    def __init__(self):
        self.tabela = TabelaSimbolos()
    def visit(self, node):
        print("VISITANDO:", node, type(node))
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        if isinstance(node, str):
            return 'string'
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"Sem visitador para {node.__class__.__name__}")
    def visit_Program(self, node):
        self.tabela.push_scope()

        for instr in node.instructions:
            self.visit(instr)

        self.tabela.pop_scope()
    def visit_VarDecl(self, node):
        self.tabela.declare(node.name, node.var_type)

        if node.init_expr:
            expr_type = self.visit(node.init_expr)
            if expr_type != node.var_type:
                raise Exception(
                    f"Tipo incompatível na inicialização de '{node.name}'"
                )
    def visit_Var(self, node):
        simbolo = self.tabela.lookup(node.name)
        if not simbolo:
            raise Exception(f"Variável '{node.name}' não declarada")

        node.type = simbolo.type
        return node.type
    def visit_Assignment(self, node):
            simbolo = self.tabela.lookup(node.name)
            if not simbolo:
                raise Exception(f"Variável '{node.name}' não declarada")

            self.visit(node.expr)
            tipos_compativeis(simbolo.type, node.expr.type)
    def visit_BinOp(self, node):
            
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)

        tipos_compativeis(left_type, right_type)

        # operadores relacionais
        if node.op in ['X', ']', '<', '>', '==', '!=', '>=', '<=']:
            node.type = BOOL
        else:
            node.type = left_type  # operadores aritméticos

        return node.type
    def visit_UnaryOp(self, node):
            operand_type = self.visit(node.expr)
            node.type = node.expr.type
            if node.op == '~':
                if operand_type != 'bool':
                    raise Exception("Erro semântico: operador '~' exige bool")
                return 'bool'

            raise Exception(f"Operador unário desconhecido: {node.op}")
    def visit_If(self, node):
            cond_type = self.visit(node.condition)
            print("TIPO DA CONDIÇÃO:", cond_type)
            if node.condition.type != BOOL:
                raise Exception("Condição do if deve ser booleana")

            self.tabela.push_scope()
            for instr in node.then_block.instructions:
                self.visit(instr)
            self.tabela.pop_scope()

            if node.else_block:
                self.tabela.push_scope()
                for instr in node.else_block.instructions:
                    self.visit(instr)
                self.tabela.pop_scope()
    def visit_Num(self, node):
        # Num já tem tipo definido no parser
        return node.type
    def visit_Bool(self, node):
        return node.type
    def visit_Output(self, node):
        for param in node.params:
            if param is None or isinstance(param, str):
                continue
            self.visit(param)
    def visit_While(self, node):
        # condição
        print(vars(node))
        cond_type = self.visit(node.condition)
      
    

        # novo escopo (opcional, mas recomendado)
        self.tabela.push_scope()

        for instr in node.block.instructions:
            self.visit(instr)

        self.tabela.pop_scope()