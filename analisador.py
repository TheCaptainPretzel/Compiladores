from semantico.tabela_simbolos import TabelaSimbolos
from semantico.tipos import *
from semantico.ast import (
    Program, Block,
    Assignment, VarDecl,
    BinOp, UnaryOp,
    Num, Bool, Var,
    If, While, For,Input,Output,ASTNode, StringLiteral
    
)

class AnalisadorSemantico:
    def __init__(self):
        self.tabela = TabelaSimbolos()
        self.tabela.push_scope()

    def executar(self, lhs, rhs, valores):
        print(f"[SEMÂNTICO] {lhs} <- {valores}")

        # =====================
        # PROGRAMA / BLOCO
        # =====================
        if lhs == 'PROGRAMA':

            return Program(valores[1])
       
        if lhs == 'LISTA_NAO_VAZIA':
            if len(valores) == 1:
                return [valores[0]]
            return valores[0] + [valores[1]]

        if lhs == 'LISTA_INSTRUCOES':
            return valores[0]

        # =====================
        # DECLARAÇÃO
        # =====================
        elif lhs == 'DECLARACAO':

    # Caso 1: TIPO id   → NÃO declara ainda
            if lhs == 'DECLARACAO':
                tipo = valores[0]
                nome = valores[1]

                # 👇 proteção contra dupla execução
                if self.tabela.lookup(nome) is None:
                    self.tabela.declare(nome, tipo)

                if len(valores) >= 4:
                    expr = valores[3]
                    tipos_compativeis(tipo, expr.type)
                    return VarDecl(nome, tipo, expr)

                return VarDecl(nome, tipo, None)
            '''if lhs == 'DECLARACAO':
            var_type = valores[0]
            name = valores[1]

            simbolo = self.tabela.declare(name, var_type)

            if len(valores) == 4:
                init_expr = valores[3]
                tipos_compativeis(var_type, init_expr.type)
                return VarDecl(name, var_type, init_expr)

            return VarDecl(name, var_type)'''

        # =====================
        # ATRIBUIÇÃO
        # =====================
        if lhs == 'ATRIBUICAO':
            name = valores[0]
            expr = valores[2]

            simbolo = self.tabela.lookup(name)
            if not simbolo:
                raise Exception(f"Variável '{name}' não declarada")

            tipos_compativeis(simbolo.type, expr.type)
            return Assignment(name, expr)

        # =====================
        # TIPO
        # =====================
        if lhs == 'TIPO':
            tipo = valores[0]
            return tipo
        # =====================
        # EXPRESSÕES
        # =====================
        if lhs == 'EXPRESSAO' and len(valores) == 3:
            left = valores[0]
            right = valores[2]
            op = valores[1]

            tipos_compativeis(left.type, right.type)

            return BinOp(op, left, right, left.type)

       # if lhs == 'EXPRESSAO':
            #return valores[0]
        if lhs == 'TERMO':
    # ( EXPRESSAO )
            if len(valores) == 3:
                return valores[1]
            
            val = valores[0]

            # id
            if isinstance(val, str):
                simbolo = self.tabela.lookup(val)
                print("DEBUG LOOKUP:", val, type(simbolo), simbolo)
                if not simbolo:
                    raise Exception(f"Variável '{val}' não declarada")
                return Var(val, simbolo)

            # Se já é AST, retorna
            if isinstance(val, ASTNode):
                return val

            raise Exception(f"TERMO inválido: {val}")
        if lhs == 'FATOR':
            if len(valores) == 3:
                left, op, right = valores

                if left is None or right is None:
                    raise Exception("Erro interno: operando nulo em expressão")

                if left.type == FLOAT or right.type == FLOAT:
                    result_type = FLOAT
                else:
                    result_type = INT

                return BinOp(op, left, right, result_type)

            # FATOR -> TERMO
            termo = valores[0]

            if not hasattr(termo, "type"):
                raise Exception(f"Erro interno: TERMO inválido em FATOR: {termo}")

            return termo
            
        # =====================
        # NÚMEROS / BOOLEANOS
        # =====================
        if lhs == 'NUMERO':
            val = valores[0]

            # Caso já seja AST (redução repetida)
            if isinstance(val, Num):
                return val

            # Caso seja string vinda do lexer
            if isinstance(val, str):
                if '.' in val:
                    return Num(float(val), FLOAT)
                else:
                    return Num(int(val), INT)

            raise Exception(f"NUMERO inválido: {val}")

        if lhs == 'BOOLEANO':
            val = valores[0]
            if isinstance(val, Bool):
                return val
            return Bool(val == '_true')
        # CONDIÇÕES
        # =====================
        if lhs == 'CONDICAO':
    # ~ EXPRESSAO
           
    # ~ EXPRESSAO
            if len(valores) == 2:
                expr = valores[1]

                if expr.type != BOOL:
                    raise Exception("Operador '~' exige expressão booleana")

                return UnaryOp('~', expr)

            # EXPRESSAO op EXPRESSAO
            if len(valores) == 3:
                left = valores[0]
                op = rhs[1]
                right = valores[2]

                tipos_compativeis(left.type, right.type)

                return BinOp(op, left, right,BOOL)

            # BOOLEANO puro
            if len(valores) == 1:
                if valores[0].type != BOOL:
                    raise Exception("Condição inválida")
                return valores[0]

        # =====================
        # CONTROLE DE FLUXO
        # =====================
        if lhs == 'ESTRUTURA_DECISAO':
                vals = [v for v in valores if v is not None]

                cond = vals[0]
                then_list = vals[1]
                else_list = vals[2] if len(vals) == 3 else None
                print(cond.type)
                if cond.type != BOOL:
                    raise Exception("Condição deve ser booleana")

                self.tabela.push_scope()
                then_block = Block(then_list)
                self.tabela.pop_scope()

                if else_list:
                    self.tabela.push_scope()
                    else_block = Block(else_list)
                    self.tabela.pop_scope()
                    return If(cond, then_block, else_block)

                return If(cond, then_block)

        if lhs == 'ESTRUTURA_REPETICAO':
            vals = [v for v in valores if v is not None]

            # vals = [condicao, lista]

            cond = vals[0]
            if cond.type != BOOL:
                raise Exception("Condição deve ser booleana")

            self.tabela.push_scope()
            block = Block(vals[1])
            self.tabela.pop_scope()

            return While(cond, block)
        if lhs == 'PARAMETRO':
            val = valores[0]

            if isinstance(val, str):
                return StringLiteral(val)

            return val
        # =====================
        # ENTRADA / SAÍDA
        # =====================
        if lhs == 'ENTRADA_SAIDA':
            vals = [v for v in valores if v is not None]

            if rhs[0] == '_catch':
                return Input(vals[0])

            return Output(vals[0] if vals else [])

        if lhs == 'LISTA_PARAMETROS':
            if len(valores) == 1:
                return [valores[0]]
            return [valores[0]] + valores[2]

        # =====================
        # FALLBACK
        # =====================
        return valores[0] if valores else None
    